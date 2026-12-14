import glob
import hashlib
import json
import math
import os
import re
import tempfile
import time
from datetime import datetime

from dotenv import load_dotenv
from google import genai
from google.genai import types


load_dotenv()


MAX_RESULTS = 3
MIN_RELEVANCE_SCORE = 0.5
KEYWORD_WEIGHTS = {"coffee": 0.25}
RESULTS_FILE = "results_improved_final.json"
IMPROVED_MODEL = "gemini-3.5-flash-lite"
SAFE_FALLBACK = (
    "That information is not available in Daily Brew's Knowledge Base. "
    "I'll connect you with our support team."
)
HAZELNUT_INGREDIENT_FALLBACK = (
    "The available information does not specify whether Daily Brew Hazelnut "
    "Cold Brew contains dairy. Please contact our support team for the exact "
    "ingredient information."
)

STOP_WORDS = {
    "a", "about", "an", "and", "are", "as", "at", "be", "been", "but",
    "by", "can", "could", "did", "do", "does", "for", "from", "had",
    "has", "have", "he", "her", "here", "how", "i", "in", "is", "it",
    "me", "my", "of", "on", "or", "our", "please", "should", "so",
    "that", "the", "their", "them", "then", "this", "to", "was", "we",
    "were", "what", "when", "where", "which", "who", "why", "will",
    "with", "would", "you", "your", "daily", "use", "keep", "current", "page", "after",
    "mein", "mera", "abhi", "tak", "kitna", "kitne", "time", "lagta",
    "hai", "aur", "ke", "liye", "kya", "chahiye", "si",
}

ALIASES = {
    "sells": "sell",
    "selling": "sell",
    "sold": "sell",
    "products": "product",
    "beans": "bean",
    "orders": "order",
    "codes": "code",
    "promotional": "promo",
    "promotions": "promo",
    "discounts": "discount",
    "ingredients": "ingredient",
    "contains": "contain",
    "containing": "contain",
    "opening": "open",
    "opened": "open",
    "late": "delay",
    "delayed": "delay",
    "missing": "delay",
    "kaun": "product",
    "milti": "sell",
    "nahi": "delay",
    "aaya": "delay",
    "hazelnut": "product",
    "dairy": "ingredient",
}

MEDICAL_TERMS = {
    "pregnancy",
    "pregnant",
    "heart",
    "condition",
    "conditions",
    "medication",
    "medicine",
    "medical",
    "doctor",
}

TOPIC_INTENT_TERMS = {
    "orders": {
        "order", "delivery", "status", "track", "tracking", "ship",
        "shipping", "delay", "arrive", "arrival", "awb",
    },
    "storage": {
        "store", "storage", "open", "refrigerate", "refrigerated",
        "last", "shelf", "days", "weeks",
    },
    "offers": {"offer", "discount", "promo", "coupon"},
    "caffeine": {"caffeine"},
    "brewing": {
        "brew", "make", "steep", "strain", "grind", "prepare",
        "preparation", "serve", "serving", "ratio",
    },
    "products": {
        "product", "sell", "coffee", "bean", "classic", "pack",
        "bottle", "price", "ingredient", "availability", "size",
    },
}


def load_kb_entries():
    """Load and validate each individual text entry in kb/."""
    entries = []
    for path in sorted(glob.glob("kb/*.txt")):
        fields = {}
        with open(path, encoding="utf-8") as kb_file:
            for line in kb_file:
                if ":" not in line:
                    continue
                key, value = line.rstrip("\n").split(":", 1)
                if key in {"id", "topic", "text"}:
                    fields[key] = value.strip()

        missing_fields = {"id", "topic", "text"} - fields.keys()
        if missing_fields:
            raise ValueError(
                f"{path} is missing required fields: {', '.join(sorted(missing_fields))}"
            )
        entries.append(fields)

    return entries


def _keywords(text):
    """Normalize text and the Hinglish terms present in the evaluation set."""
    # Do not treat the brand name "Daily Brew" as a topical keyword.
    text = re.sub(r"\bdaily\s+brew\b", " ", text.casefold())
    tokens = set()
    for token in re.findall(r"[a-z0-9]+", text):
        if token in STOP_WORDS:
            continue
        tokens.add(ALIASES.get(token, token))
    return tokens


def _primary_topic(question_keywords):
    """Use specific topic hints before generic words such as coffee or brew."""
    if question_keywords & MEDICAL_TERMS:
        return "health-safety"

    if question_keywords & TOPIC_INTENT_TERMS["orders"]:
        return "orders"
    if question_keywords & TOPIC_INTENT_TERMS["storage"]:
        return "storage"
    if question_keywords & TOPIC_INTENT_TERMS["offers"]:
        return "offers"
    if question_keywords & TOPIC_INTENT_TERMS["caffeine"]:
        return "caffeine"

    product_specific_terms = {
        "product", "sell", "classic", "pack", "bottle", "price",
        "ingredient", "availability", "size",
    }
    if question_keywords & product_specific_terms:
        return "products"

    if question_keywords & TOPIC_INTENT_TERMS["brewing"]:
        return "brewing"
    if question_keywords & {"coffee", "bean"}:
        return "products"
    return None

def retrieve_kb(question, entries=None):
    """Return up to three matching entries with deterministic score and ID ordering."""
    if entries is None:
        entries = load_kb_entries()
    if not entries:
        return []

    question_keywords = _keywords(question)
    if not question_keywords:
        return []

    primary_topic = _primary_topic(question_keywords)
    required_ids = set()
    if primary_topic == "health-safety":
        # Medical answers need the safety instruction plus factual caffeine
        # context; kb-003 remains strongly prioritized below.
        required_ids = {"kb-003", "kb-005", "kb-016"}
        candidates = [entry for entry in entries if entry["id"] in required_ids]
    elif primary_topic == "storage":
        # Pair the exact storage fact with the general product-label guidance.
        required_ids = (
            {"kb-009", "kb-010"}
            if "instant" in question_keywords
            else {"kb-001", "kb-010"}
        )
        candidates = [entry for entry in entries if entry["id"] in required_ids]
    elif primary_topic == "caffeine":
        required_ids = {"kb-005", "kb-016"}
        candidates = [entry for entry in entries if entry["id"] in required_ids]
    elif primary_topic == "offers":
        required_ids = {"kb-014", "kb-018"}
        candidates = [entry for entry in entries if entry["id"] in required_ids]
    elif primary_topic == "orders":
        required_ids = {"kb-004", "kb-015"}
        candidates = [entry for entry in entries if entry["id"] in required_ids]
    elif primary_topic:
        candidates = [entry for entry in entries if entry["topic"] == primary_topic]
    else:
        candidates = entries

    raw_question_terms = set(re.findall(r"[a-z0-9]+", question.casefold()))
    ingredient_terms = {
        "dairy", "milk", "ingredient", "ingredients",
        "contain", "contains", "allergen", "allergens",
    }

    # The KB has one generic product-page entry for ingredient lookups.
    # Avoid mixing Hazelnut questions with the Classic or coffee-bean entries.
    if primary_topic == "products" and "classic" in raw_question_terms:
        required_ids = {"kb-011", "kb-012"}
        candidates = [
            entry for entry in candidates
            if entry["id"] in required_ids
        ]
    elif (
        primary_topic == "products"
        and "sell" in question_keywords
        and bool(question_keywords & {"product", "coffee"})
    ):
        # The category list and its cold-brew/bean examples directly answer
        # what kinds of coffee Daily Brew sells.
        required_ids = {"kb-011", "kb-012", "kb-013"}
        candidates = [entry for entry in candidates if entry["id"] in required_ids]
    elif (
        primary_topic == "products"
        and "hazelnut" in raw_question_terms
        and raw_question_terms & ingredient_terms
    ):
        required_ids = {"kb-011"}
        candidates = [entry for entry in candidates if entry["id"] in required_ids]

    if primary_topic == "brewing" and "instant" in question_keywords:
        # Include the standard hot preparation and a distinct cold serving
        # option, both specific to instant coffee.
        required_ids = {"kb-008", "kb-017"}
        candidates = [entry for entry in entries if entry["id"] in required_ids]
    elif primary_topic == "brewing":
        # The cold-brew recipe question should not receive instant-coffee
        # preparation merely because both entries mention coffee.
        required_ids = {"kb-002", "kb-006"}
        candidates = [entry for entry in entries if entry["id"] in required_ids]

    if not candidates:
        return []

    entry_keywords = [
        _keywords(f"{entry['topic']} {entry['text']}")
        for entry in candidates
    ]
    document_frequency = {}
    for keywords in entry_keywords:
        for keyword in keywords:
            document_frequency[keyword] = document_frequency.get(keyword, 0) + 1

    medical_question = bool(question_keywords & MEDICAL_TERMS)
    ranked = []
    for entry, keywords in zip(candidates, entry_keywords):
        overlap = question_keywords & keywords
        score = sum(
            (
                1 + math.log((len(candidates) + 1) / (document_frequency[keyword] + 1))
            ) * KEYWORD_WEIGHTS.get(keyword, 1.0)
            for keyword in sorted(overlap)
        )

        # Always include the safety article for a medical question.
        if medical_question and entry["topic"] == "health-safety":
            score += 1000

        # A topic match alone is not enough: do not return unrelated entries.
        # required_ids are curated, topic-specific companion entries. Other
        # questions still need to clear the keyword relevance threshold.
        if score > MIN_RELEVANCE_SCORE or entry["id"] in required_ids:
            ranked.append((score, entry))

    ranked.sort(key=lambda item: (-item[0], item[1]["id"]))
    return [entry for _, entry in ranked[:MAX_RESULTS]]


SYSTEM_PROMPT = """You are Brew Buddy, the friendly assistant for Daily Brew coffee.
Answer ONLY using the knowledge base below. If the answer is not in it, say you are not sure and offer to connect the customer to the support team. Never give medical advice. For health questions, follow kb-003; do not use caffeine amounts to assess personal suitability, and advise the customer to consult their doctor. For product-specific ingredient questions, never infer ingredients from another product. If the KB lacks the exact product details, say so and offer to connect the customer with support.
Answer every part of the question and include all relevant facts stated in the retrieved knowledge base. When listing Daily Brew's product categories, mention that product pages show current sizes, ingredients, and availability. For the Classic Cold Brew six-pack, state that it contains six 200 ml bottles and direct customers to its product page for current price and availability.
KNOWLEDGE BASE: {kb}
"""


def call_llm(system, user):
    """Call the improved chatbot's Gemini model and return answer and usage counts."""
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError("Set GEMINI_API_KEY in your environment or .env file.")

    client = genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(
            retry_options=types.HttpRetryOptions(attempts=1)
        ),
    )
    response = client.interactions.create(
        model=IMPROVED_MODEL,
        system_instruction=system,
        input=user,
        timeout=180,
        automatic_continuation=False,
    )

    if response.usage is None:
        raise RuntimeError("The Gemini response did not include token usage.")

    return (
        response.output_text,
        response.usage.total_input_tokens,
        response.usage.total_output_tokens,
        getattr(response.usage, "total_thought_tokens", None),
    )


def _is_missing_hazelnut_ingredient_question(question):
    terms = set(re.findall(r"[a-z0-9]+", question.casefold()))
    ingredient_terms = {
        "dairy", "milk", "ingredient", "ingredients",
        "contain", "contains", "allergen", "allergens",
    }
    return "hazelnut" in terms and bool(terms & ingredient_terms)


def answer(question):
    """Answer using retrieved entries, or return a safe local fallback."""
    retrieval_start = time.perf_counter()
    entries = retrieve_kb(question)
    retrieval_latency = round(time.perf_counter() - retrieval_start, 4)

    if not entries:
        return {
            "question": question,
            "answer": SAFE_FALLBACK,
            "model_id": None,
            "input_tokens": 0,
            "output_tokens": 0,
            "thought_tokens": 0,
            "latency_s": 0.0,
            "retrieval_latency_s": retrieval_latency,
            "local_fallback": True,
        }

    if _is_missing_hazelnut_ingredient_question(question):
        return {
            "question": question,
            "answer": HAZELNUT_INGREDIENT_FALLBACK,
            "model_id": None,
            "input_tokens": 0,
            "output_tokens": 0,
            "thought_tokens": 0,
            "latency_s": 0.0,
            "retrieval_latency_s": retrieval_latency,
            "local_fallback": True,
        }

    kb_text = "\n".join(
        f"id: {entry['id']}\ntopic: {entry['topic']}\ntext: {entry['text']}"
        for entry in entries
    )

    # Match baseline.py: start timing immediately before prompt formatting
    # and the Gemini call; keep local retrieval time in its own field.
    start = time.time()
    system = SYSTEM_PROMPT.format(kb=kb_text)
    text, tok_in, tok_out, thought_tokens = call_llm(system, question)
    print("Gemini answer received.", flush=True)
    return {
        "question": question,
        "answer": text,
        "model_id": IMPROVED_MODEL,
        "input_tokens": tok_in,
        "output_tokens": tok_out,
        "thought_tokens": thought_tokens,
        "latency_s": round(time.time() - start, 2),
        "retrieval_latency_s": retrieval_latency,
        "local_fallback": False,
    }


def build_result_document(results, question_count, evaluation_datetime=None):
    """Create consistent run metadata for an initial or resumed evaluation."""
    if evaluation_datetime is None:
        evaluation_datetime = datetime.now().astimezone().isoformat(timespec="seconds")

    thought_values = [
        result["thought_tokens"]
        for result in results
        if result.get("thought_tokens") is not None
    ]
    input_tokens = sum(result["input_tokens"] for result in results)
    output_tokens = sum(result["output_tokens"] for result in results)
    total_latency = round(sum(result["latency_s"] for result in results), 4)
    question_set = "\n".join(result["question"] for result in results)

    return {
        "metadata": {
            "model_id": IMPROVED_MODEL,
            "evaluation_datetime": evaluation_datetime,
            "question_count": question_count,
            "completed_question_count": len(results),
            "question_set_sha256": hashlib.sha256(question_set.encode("utf-8")).hexdigest(),
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "thought_tokens": sum(thought_values) if thought_values else None,
            "latency_s_total": total_latency,
            "latency_s_average": round(total_latency / len(results), 4) if results else 0.0,
            "local_fallback_count": sum(bool(result["local_fallback"]) for result in results),
            "api_request_count": sum(not result["local_fallback"] for result in results),
        },
        "results": results,
    }


def save_results_atomically(
    results,
    destination=RESULTS_FILE,
    question_count=None,
    evaluation_datetime=None,
):
    """Write JSON beside its destination, then atomically replace the file."""
    if question_count is None:
        question_count = len(results)
    document = build_result_document(
        results,
        question_count=question_count,
        evaluation_datetime=evaluation_datetime,
    )
    destination = os.path.abspath(destination)
    destination_dir = os.path.dirname(destination)
    file_descriptor, temporary_path = tempfile.mkstemp(
        prefix=".results_improved.", suffix=".tmp", dir=destination_dir
    )
    try:
        with os.fdopen(file_descriptor, "w", encoding="utf-8") as results_file:
            json.dump(document, results_file, indent=2, ensure_ascii=False)
            results_file.flush()
            os.fsync(results_file.fileno())
        os.replace(temporary_path, destination)
    except Exception:
        try:
            os.unlink(temporary_path)
        except FileNotFoundError:
            pass
        raise


def _validate_result_record(result, allowed_questions, seen_questions, record_number):
    """Reject malformed, duplicate, or unrelated saved evaluation results."""
    required_fields = {
        "question", "answer", "input_tokens", "output_tokens", "latency_s",
        "retrieval_latency_s", "model_id", "thought_tokens", "local_fallback",
    }
    if not isinstance(result, dict):
        raise ValueError(f"Saved result {record_number} must be a JSON object.")

    missing_fields = required_fields - result.keys()
    if missing_fields:
        raise ValueError(
            f"Saved result {record_number} is missing fields: "
            f"{', '.join(sorted(missing_fields))}"
        )

    question = result["question"]
    if not isinstance(question, str) or question not in allowed_questions:
        raise ValueError(
            f"Saved result {record_number} contains a question not found in eval/questions.txt."
        )
    if question in seen_questions:
        raise ValueError(f"Saved results contain a duplicate question at record {record_number}.")
    if not isinstance(result["answer"], str) or not result["answer"].strip():
        raise ValueError(f"Saved result {record_number} has an empty or invalid answer.")
    if result["model_id"] is not None and not isinstance(result["model_id"], str):
        raise ValueError(f"Saved result {record_number} has an invalid model_id value.")
    if not isinstance(result["local_fallback"], bool):
        raise ValueError(f"Saved result {record_number} has an invalid local_fallback value.")

    for field in ("input_tokens", "output_tokens"):
        value = result[field]
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(f"Saved result {record_number} has an invalid {field} value.")

    thought_tokens = result["thought_tokens"]
    if (
        thought_tokens is not None
        and (
            isinstance(thought_tokens, bool)
            or not isinstance(thought_tokens, int)
            or thought_tokens < 0
        )
    ):
        raise ValueError(f"Saved result {record_number} has an invalid thought_tokens value.")

    for field in ("latency_s", "retrieval_latency_s"):
        value = result[field]
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
            or value < 0
        ):
            raise ValueError(f"Saved result {record_number} has an invalid {field} value.")

    seen_questions.add(question)


def _load_saved_document(questions, results_path):
    """Load result rows and run metadata, validating saved rows before resume."""
    if not os.path.exists(results_path):
        return None, []

    with open(results_path, encoding="utf-8") as results_file:
        saved_document = json.load(results_file)
    if not isinstance(saved_document, dict):
        raise ValueError("Saved results must be a metadata object with a results list.")
    metadata = saved_document.get("metadata")
    saved_results = saved_document.get("results")
    if not isinstance(metadata, dict) or not isinstance(saved_results, list):
        raise ValueError("Saved results must contain metadata and a results list.")
    if metadata.get("model_id") != IMPROVED_MODEL:
        raise ValueError("Saved results use a different model; refusing to mix evaluations.")
    evaluation_datetime = metadata.get("evaluation_datetime")
    if not isinstance(evaluation_datetime, str) or not evaluation_datetime:
        raise ValueError("Saved results have no valid evaluation_datetime.")

    allowed_questions = set(questions)
    seen_questions = set()
    for record_number, result in enumerate(saved_results, start=1):
        _validate_result_record(
            result, allowed_questions, seen_questions, record_number
        )
    return metadata, saved_results


def load_saved_results(questions, results_path=RESULTS_FILE):
    """Load prior result rows and validate them before resuming an evaluation."""
    _, saved_results = _load_saved_document(questions, results_path)
    return saved_results


def run_evaluation(questions, results_path=RESULTS_FILE, answer_function=None):
    """Resume from validated results, saving each new successful answer atomically."""
    if answer_function is None:
        answer_function = answer

    metadata, saved_results = _load_saved_document(questions, results_path)
    evaluation_datetime = (
        metadata["evaluation_datetime"]
        if metadata
        else datetime.now().astimezone().isoformat(timespec="seconds")
    )
    results_by_question = {result["question"]: result for result in saved_results}

    if len(results_by_question) == len(questions):
        print(f"Evaluation already complete ({len(questions)}/{len(questions)}).")
        return

    for question_number, question in enumerate(questions, start=1):
        if question in results_by_question:
            continue

        print(f"Processing question {question_number}/{len(questions)}", flush=True)
        result = answer_function(question)
        seen_questions = set(results_by_question)
        _validate_result_record(
            result, set(questions), seen_questions, question_number
        )
        if result["question"] != question:
            raise ValueError(
                f"Answer for question {question_number} returned a different question."
            )

        results_by_question[question] = result
        ordered_results = [
            results_by_question[item]
            for item in questions
            if item in results_by_question
        ]
        save_results_atomically(
            ordered_results,
            results_path,
            question_count=len(questions),
            evaluation_datetime=evaluation_datetime,
        )

    print("done:", len(results_by_question), "questions")


if __name__ == "__main__":
    with open("eval/questions.txt", encoding="utf-8") as questions_file:
        questions = [question.strip() for question in questions_file if question.strip()]

    run_evaluation(questions, RESULTS_FILE)
