import glob
import hashlib
import json
import os
import ssl
import time
from datetime import datetime

import certifi
from dotenv import load_dotenv
from google import genai
from google.genai import types


load_dotenv()

RESULTS_FILE = "results_baseline_final.json"
REQUEST_TIMEOUT_SECONDS = 180


def load_kb():
    text = ""
    for path in sorted(glob.glob("kb/*")):
        with open(path, encoding="utf-8") as kb_file:
            text += kb_file.read() + "\n"
    return text


SYSTEM_PROMPT = """You are Brew Buddy, the friendly assistant for Daily Brew coffee.
Answer ONLY using the knowledge base below. If the answer is not in it, say you are not sure and offer to connect the customer to the support team. Never give medical advice.
KNOWLEDGE BASE: {kb}
"""


def call_llm(system, user):
    """Call Gemini once, with a bounded timeout, and return usage information."""
    api_key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("GEMINI_MODEL")

    if not api_key:
        raise RuntimeError("Set GEMINI_API_KEY in your environment or .env file.")
    if not model:
        raise RuntimeError("Set GEMINI_MODEL in your environment or .env file.")

    ssl_context = ssl.create_default_context(cafile=certifi.where())
    client = genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(
            client_args={"verify": ssl_context},
            retry_options=types.HttpRetryOptions(attempts=1)
        ),
    )
    response = client.interactions.create(
        model=model,
        system_instruction=system,
        input=user,
        timeout=REQUEST_TIMEOUT_SECONDS,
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


def answer(question):
    kb = load_kb()
    model_id = os.getenv("GEMINI_MODEL")
    start = time.time()
    text, tok_in, tok_out, thought_tokens = call_llm(
        SYSTEM_PROMPT.format(kb=kb), question
    )
    return {
        "question": question,
        "answer": text,
        "model_id": model_id,
        "input_tokens": tok_in,
        "output_tokens": tok_out,
        "thought_tokens": thought_tokens,
        "latency_s": round(time.time() - start, 2),
        "local_fallback": False,
    }


def build_result_document(results, evaluation_datetime=None):
    """Wrap answer rows in reproducibility metadata and aggregate measurements."""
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
    model_ids = sorted({result["model_id"] for result in results if result.get("model_id")})
    question_set = "\n".join(result["question"] for result in results)

    return {
        "metadata": {
            "model_id": model_ids[0] if len(model_ids) == 1 else model_ids,
            "evaluation_datetime": evaluation_datetime,
            "question_count": len(results),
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


if __name__ == "__main__":
    with open("eval/questions.txt", encoding="utf-8") as questions_file:
        questions = [q.strip() for q in questions_file if q.strip()]

    if os.path.exists(RESULTS_FILE):
        raise FileExistsError(
            f"Refusing to overwrite {RESULTS_FILE}; choose a new output path first."
        )

    evaluation_datetime = datetime.now().astimezone().isoformat(timespec="seconds")
    results = []
    for question_number, question in enumerate(questions, start=1):
        print(f"Processing question {question_number}/{len(questions)}", flush=True)
        results.append(answer(question))

    document = build_result_document(results, evaluation_datetime=evaluation_datetime)
    with open(RESULTS_FILE, "x", encoding="utf-8") as results_file:
        json.dump(document, results_file, indent=2, ensure_ascii=False)
    print("done:", len(results), "questions")
