
const input = document.getElementById("requestInput");
const analyzeBtn = document.getElementById("analyzeBtn");
const loading = document.getElementById("loading");
const results = document.getElementById("results");
const errorMessage = document.getElementById("errorMessage");

input.addEventListener("input", () => {
    document.getElementById("charCount").textContent =
        `${input.value.length} / 12000`;
});

function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, c => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    }[c]));
}

function renderRequirements(items, status) {
    return items.filter(i => i.status === status)
        .map(i => `
            <div class="requirement">
                <strong>${escapeHTML(i.title)}</strong>
                <p>${escapeHTML(i.description)}</p>
                ${i.source_quote ? `
                    <blockquote class="source">
                    "${escapeHTML(i.source_quote)}"
                    </blockquote>` : ""}
                <small>${escapeHTML(i.reason)}</small>
            </div>
        `).join("") || "<p>No items identified.</p>";
}

function renderBrief(brief) {
    return Object.entries(brief).map(([key, value]) => `
        <p><strong>${escapeHTML(key.replaceAll("_", " "))}</strong></p>
        <p>${escapeHTML(value)}</p>
    `).join("");
}

function renderChecklist(items) {
    return items.map(item => `
        <div class="form-check mb-2">
            <input class="form-check-input" type="checkbox">
            <label class="form-check-label">${escapeHTML(item)}</label>
        </div>
    `).join("");
}

function renderQuestions(items) {
    return items.map((item, index) => `
        <div class="requirement">
            <strong>${index + 1}. ${escapeHTML(item.question)}</strong>
            <span class="badge bg-secondary">${escapeHTML(item.priority)}</span>
            <p>${escapeHTML(item.reason)}</p>
        </div>
    `).join("");
}

function renderVague(items) {
    return items.map(item => `
        <div class="requirement">
            <strong>${escapeHTML(item.term)}</strong>
            <blockquote class="source">
            "${escapeHTML(item.source_quote)}"
            </blockquote>
            <p>${escapeHTML(item.explanation)}</p>
            <p><strong>Ask:</strong> ${escapeHTML(item.clarification)}</p>
        </div>
    `).join("") || "<p>No vague terms identified.</p>";
}

async function analyze() {
    const text = input.value.trim();

    errorMessage.classList.add("d-none");

    if (!text) {
        errorMessage.textContent =
            "Please paste a project request first.";
        errorMessage.classList.remove("d-none");
        return;
    }

    loading.classList.remove("d-none");
    results.classList.add("d-none");
    analyzeBtn.disabled = true;

    try {
        const response = await fetch("/api/analyze", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                request: text
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Analysis failed.");
        }

        document.getElementById("originalRequest").textContent =
            data.original_request;

        document.getElementById("confirmedItems").innerHTML =
            renderRequirements(data.requirements, "Confirmed");

        document.getElementById("unclearItems").innerHTML =
            renderRequirements(data.requirements, "Unclear");

        document.getElementById("missingItems").innerHTML =
            renderRequirements(data.requirements, "Missing");

        document.getElementById("brief").innerHTML =
            renderBrief(data.brief);

        document.getElementById("checklist").innerHTML =
            renderChecklist(data.checklist);

        document.getElementById("questions").innerHTML =
            renderQuestions(data.questions);

        document.getElementById("vagueTerms").innerHTML =
            renderVague(data.vague_terms);

        document.getElementById("scopeRisks").innerHTML =
            data.scope_risks.map(r =>
                `<p>${escapeHTML(r)}</p>`
            ).join("");

        results.classList.remove("d-none");

    } catch (error) {
        errorMessage.textContent = error.message;
        errorMessage.classList.remove("d-none");
    } finally {
        loading.classList.add("d-none");
        analyzeBtn.disabled = false;
    }
}

analyzeBtn.addEventListener("click", analyze);

async function copyElement(id) {
    const element = document.getElementById(id);
    const text = element.innerText;

    await navigator.clipboard.writeText(text);
    alert("Copied successfully!");
}

document.querySelectorAll(".copyBtn").forEach(btn => {
    btn.addEventListener("click", () => {
        copyElement(btn.dataset.target);
    });
});

document.getElementById("copyAll").addEventListener("click", async () => {
    await navigator.clipboard.writeText(results.innerText);
    alert("Complete review copied!");
});