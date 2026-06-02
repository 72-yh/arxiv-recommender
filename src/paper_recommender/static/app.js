const form = document.querySelector("#recommend-form");
const indexStatusNode = document.querySelector("#index-status");
const statusNode = document.querySelector("#status");
const resultsNode = document.querySelector("#results");
const template = document.querySelector("#result-template");
const submitButton = form.querySelector('button[type="submit"]');
const categorySearch = document.querySelector("#category-search");
const categoryOptions = document.querySelector("#category-options");
const selectedCategoriesNode = document.querySelector("#selected-categories");
const selectedCategories = new Set();
const categoryTitles = new Map();
let availableCategories = [];

function setStatus(message) {
  statusNode.textContent = message;
}

async function parseJsonOrNull(response) {
  try {
    return await response.json();
  } catch {
    return null;
  }
}

function normalizeErrorDetail(detail) {
  if (typeof detail === "string" && detail.trim()) {
    return detail;
  }

  if (Array.isArray(detail)) {
    const itemWithMessage = detail.find((item) => item && typeof item.msg === "string");
    if (itemWithMessage) {
      return itemWithMessage.msg;
    }
  }

  return "Invalid request";
}

function errorStatusText(body) {
  if (body && body.detail !== undefined) {
    return normalizeErrorDetail(body.detail);
  }

  return "Request failed";
}

function formatCount(value) {
  return Number(value || 0).toLocaleString("en-US");
}

function formatIndexStatus(status) {
  const papers = formatCount(status.indexed_papers);
  const datestamp = status.last_oai_datestamp || "unknown";
  return `Updated through ${formatDate(datestamp)} · ${papers} papers indexed`;
}

function formatCategoryCode(category) {
  return `${category.category} (${formatCount(category.count)})`;
}

function formatResultCategory(category) {
  const title = categoryTitles.get(category);
  return title ? `${title} (${category})` : category;
}

function formatDate(value) {
  const date = new Date(`${value}T00:00:00Z`);
  if (Number.isNaN(date.getTime())) {
    return value;
  }
  return new Intl.DateTimeFormat("en-US", {
    year: "numeric",
    month: "long",
    day: "numeric",
    timeZone: "UTC",
  }).format(date);
}

function visibleCategories() {
  const query = categorySearch.value.trim().toLowerCase();
  if (!query) {
    return availableCategories;
  }
  return availableCategories.filter((category) => {
    return (
      category.category.toLowerCase().includes(query) ||
      category.title.toLowerCase().includes(query)
    );
  });
}

function renderSelectedCategories() {
  selectedCategoriesNode.replaceChildren();
  for (const category of selectedCategories) {
    const chip = document.createElement("button");
    chip.type = "button";
    chip.className = "category-chip";
    chip.textContent = `${category} x`;
    chip.addEventListener("click", () => {
      selectedCategories.delete(category);
      renderSelectedCategories();
      renderCategoryOptions();
    });
    selectedCategoriesNode.appendChild(chip);
  }
}

function renderCategoryOptions() {
  categoryOptions.replaceChildren();
  for (const category of visibleCategories()) {
    const option = document.createElement("label");
    option.className = "category-option";

    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.value = category.category;
    checkbox.checked = selectedCategories.has(category.category);
    checkbox.addEventListener("change", () => {
      if (checkbox.checked) {
        selectedCategories.add(category.category);
      } else {
        selectedCategories.delete(category.category);
      }
      renderSelectedCategories();
    });

    const text = document.createElement("span");
    text.className = "category-option-text";

    const code = document.createElement("span");
    code.className = "category-option-code";
    code.textContent = formatCategoryCode(category);

    const title = document.createElement("span");
    title.className = "category-option-title";
    title.textContent = category.title;

    text.append(code, title);
    option.append(checkbox, text);
    categoryOptions.appendChild(option);
  }
}

async function loadCategories() {
  try {
    const response = await fetch("/api/categories");
    const body = await parseJsonOrNull(response);
    if (!response.ok || !Array.isArray(body)) {
      return;
    }
    availableCategories = body;
    categoryTitles.clear();
    for (const category of availableCategories) {
      categoryTitles.set(category.category, category.title);
    }
    renderCategoryOptions();
  } catch {
    availableCategories = [];
  }
}

async function loadIndexStatus() {
  try {
    const response = await fetch("/api/status");
    const body = await parseJsonOrNull(response);
    if (!response.ok || !body) {
      return;
    }
    indexStatusNode.textContent = formatIndexStatus(body);
  } catch {
    indexStatusNode.textContent = "Index status unavailable";
  }
}

function renderResults(results) {
  resultsNode.replaceChildren();

  if (results.length === 0) {
    setStatus("No results");
    return;
  }

  setStatus("");
  for (const result of results) {
    const item = template.content.cloneNode(true);
    const publishedDate = result.published_date || "Unknown date";
    const score = Number(result.similarity_score);

    item.querySelector(".paper-id").textContent = result.arxiv_id;
    item.querySelector(".score").textContent = Number.isFinite(score)
      ? `Similarity ${score.toFixed(3)}`
      : "";
    item.querySelector(".meta").textContent =
      `${formatResultCategory(result.primary_category)} · ${publishedDate}`;
    item.querySelector(".arxiv-link").href = result.url;
    resultsNode.appendChild(item);
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (submitButton.disabled) {
    return;
  }

  submitButton.disabled = true;
  setStatus("Searching...");
  resultsNode.replaceChildren();

  const formData = new FormData(form);
  const payload = {
    url: formData.get("url"),
    categories: Array.from(selectedCategories),
    date_from: formData.get("date_from") || null,
    date_to: formData.get("date_to") || null,
    top_k: 10,
  };

  try {
    const response = await fetch("/api/recommend", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const body = await parseJsonOrNull(response);

    if (!response.ok) {
      setStatus(errorStatusText(body));
      return;
    }

    renderResults((body && body.results) || []);
  } catch (error) {
    setStatus("Request failed");
  } finally {
    submitButton.disabled = false;
  }
});

categorySearch.addEventListener("input", renderCategoryOptions);

loadIndexStatus();
loadCategories();
