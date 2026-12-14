'use strict';

const productFiles = {
  'classic-cold-brew': 'products/classic-cold-brew.json',
  'hazelnut-cold-brew': 'products/hazelnut-cold-brew.json'
};

const productSelector = document.getElementById('product-selector');
const offerBanner = document.getElementById('offer-banner');
const productSection = document.getElementById('product-section');
const productName = document.getElementById('product-name');
const packSize = document.getElementById('product-pack-size');
const price = document.getElementById('product-price');
const mrp = document.getElementById('product-mrp');
const benefitsList = document.getElementById('product-benefits');
const ingredientsList = document.getElementById('product-ingredients');
const servingInstructions = document.getElementById('product-serving-instructions');
const faqsContainer = document.getElementById('product-faqs');
const reviewsContainer = document.getElementById('product-reviews');

async function fetchJson(path) {
  const response = await fetch(path);
  if (!response.ok) {
    throw new Error(`Request failed with status ${response.status}`);
  }
  return response.json();
}

function addTextItems(list, items) {
  list.replaceChildren();
  for (const item of items) {
    const li = document.createElement('li');
    li.textContent = item;
    list.append(li);
  }
}

function validateProduct(product) {
  if (!product || typeof product !== 'object') {
    throw new Error('Product data is not an object.');
  }
  if (typeof product.product_name !== 'string' ||
      typeof product.pack_size !== 'string' ||
      typeof product.serving_instructions !== 'string') {
    throw new Error('Required product text is missing.');
  }
  if (!Number.isFinite(product.price_inr) || !Number.isFinite(product.mrp_inr)) {
    throw new Error('Product price information is invalid.');
  }
  if (!Array.isArray(product.benefits) || product.benefits.length !== 3 ||
      !product.benefits.every((item) => typeof item === 'string')) {
    throw new Error('Product data must contain exactly three benefits.');
  }
  if (!Array.isArray(product.ingredients) ||
      !product.ingredients.every((item) => typeof item === 'string') ||
      typeof product.ingredients_note !== 'string') {
    throw new Error('Product ingredient information is invalid.');
  }
  if (!Array.isArray(product.faqs) || product.faqs.length !== 4 ||
      !product.faqs.every((faq) => faq &&
        typeof faq.question === 'string' && typeof faq.answer === 'string')) {
    throw new Error('Product data must contain four valid FAQs.');
  }
  if (!product.reviews || typeof product.reviews.label !== 'string' ||
      !Array.isArray(product.reviews.items) ||
      !product.reviews.items.every((review) => review &&
        typeof review.text === 'string')) {
    throw new Error('Product review information is invalid.');
  }
}

function renderProduct(product) {
  validateProduct(product);

  productName.textContent = product.product_name;
  packSize.textContent = product.pack_size;
  const currency = new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 0
  });
  price.textContent = currency.format(product.price_inr);
  mrp.textContent = currency.format(product.mrp_inr);

  addTextItems(benefitsList, product.benefits);
  addTextItems(ingredientsList, product.ingredients);

  const ingredientsSection = ingredientsList.closest('section');
  ingredientsSection.querySelectorAll('[data-rendered-ingredient-note]').forEach((node) => node.remove());
  const ingredientsNote = document.createElement('p');
  ingredientsNote.dataset.renderedIngredientNote = 'true';
  ingredientsNote.textContent = product.ingredients_note;
  ingredientsSection.append(ingredientsNote);

  servingInstructions.textContent = product.serving_instructions;

  faqsContainer.replaceChildren();
  for (const faq of product.faqs) {
    const article = document.createElement('article');
    const question = document.createElement('h3');
    const answer = document.createElement('p');
    question.textContent = faq.question;
    answer.textContent = faq.answer;
    article.append(question, answer);
    faqsContainer.append(article);
  }

  reviewsContainer.replaceChildren();
  const reviewLabel = document.createElement('p');
  reviewLabel.textContent = product.reviews.label;
  reviewsContainer.append(reviewLabel);
  for (const review of product.reviews.items) {
    const article = document.createElement('article');
    const reviewText = document.createElement('p');
    reviewText.textContent = review.text;
    article.append(reviewText);
    if (Number.isFinite(review.rating)) {
      const rating = document.createElement('p');
      rating.textContent = `Rating: ${review.rating} out of 5`;
      article.append(rating);
    }
    reviewsContainer.append(article);
  }

  productSection.querySelectorAll('[data-product-error]').forEach((node) => node.remove());
}

function showProductError() {
  productName.textContent = 'Product information is unavailable.';
  packSize.textContent = '';
  price.textContent = '';
  mrp.textContent = '';
  servingInstructions.textContent = '';
  benefitsList.replaceChildren();
  ingredientsList.replaceChildren();
  faqsContainer.replaceChildren();
  reviewsContainer.replaceChildren();
  productSection.querySelectorAll('[data-rendered-ingredient-note]').forEach((node) => node.remove());
  productSection.querySelectorAll('[data-product-error]').forEach((node) => node.remove());

  const message = document.createElement('p');
  message.dataset.productError = 'true';
  message.setAttribute('role', 'alert');
  message.textContent = 'We could not load this product. Please try again later.';
  productSection.append(message);
}

async function loadProduct(productKey) {
  const path = productFiles[productKey];
  if (!path) {
    showProductError();
    return;
  }

  try {
    const product = await fetchJson(path);
    renderProduct(product);
  } catch (error) {
    showProductError();
    console.error('Unable to load product data.', error);
  }
}

function localDateInTimezone(timezone) {
  const parts = new Intl.DateTimeFormat('en-CA', {
    timeZone: timezone,
    year: 'numeric',
    month: '2-digit',
    day: '2-digit'
  }).formatToParts(new Date());
  const values = Object.fromEntries(parts.map((part) => [part.type, part.value]));
  return `${values.year}-${values.month}-${values.day}`;
}

function isIsoCalendarDate(value) {
  if (typeof value !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(value)) {
    return false;
  }
  const parsed = new Date(`${value}T00:00:00.000Z`);
  return !Number.isNaN(parsed.getTime()) && parsed.toISOString().slice(0, 10) === value;
}

function hideOffer() {
  offerBanner.hidden = true;
  offerBanner.textContent = '';
}

async function loadOffer() {
  try {
    const offer = await fetchJson('config/offer.json');
    if (!offer || typeof offer !== 'object' || typeof offer.enabled !== 'boolean') {
      throw new Error('Offer configuration is invalid.');
    }
    if (!offer.enabled) {
      hideOffer();
      return;
    }
    if (typeof offer.message !== 'string' || typeof offer.code !== 'string' ||
        typeof offer.timezone !== 'string' ||
        !isIsoCalendarDate(offer.startDate) || !isIsoCalendarDate(offer.endDate) ||
        offer.startDate > offer.endDate) {
      throw new Error('Offer configuration is missing valid dates or text.');
    }

    const today = localDateInTimezone(offer.timezone);
    const active = today >= offer.startDate && today <= offer.endDate;
    if (!active) {
      hideOffer();
      return;
    }

    offerBanner.textContent = offer.message;
    offerBanner.hidden = false;
  } catch (error) {
    offerBanner.textContent = 'Offer information is currently unavailable.';
    offerBanner.hidden = false;
    console.error('Unable to load offer configuration.', error);
  }
}

productSelector.addEventListener('change', () => {
  loadProduct(productSelector.value);
});

loadProduct(productSelector.value);
loadOffer();