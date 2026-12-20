const codeBox = document.getElementById("code");
const lineCount = document.getElementById("lineCount");
const analyzeButton = document.getElementById("analyze");

function updateLines() {
  const count = codeBox.value ? codeBox.value.split("\n").length : 0;
  lineCount.textContent = `${count} ${count === 1 ? "line" : "lines"}`;
}
codeBox.addEventListener("input", updateLines);

document.getElementById("loadExample").addEventListener("click", () => {
  codeBox.value = `def average(numbers):\n    total = 0\n    for number in numbers:\n        total += number\n    return total / len(numbers)\n\n\ndef parse_user_expression(expression):\n    return eval(expression)\n\n\ndef unfinished_handler():\n    pass`;
  document.getElementById("issue").value = "The average function fails when the input list is empty.";
  document.getElementById("expected").value = "Return a safe result or a clear validation error for empty input.";
  updateLines();
});

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, ch => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch]));
}

function renderFindings(findings) {
  const target = document.getElementById("findings");
  if (!findings.length) {
    target.innerHTML = `<div class="finding"><h3>No potential faults detected</h3><p>The current checks did not find suspicious patterns. This does not guarantee the code is bug-free.</p></div>`;
    return;
  }
  target.innerHTML = findings.map(item => `
    <article class="finding">
      <div class="finding-top">
        <h3>${escapeHtml(item.title)}</h3>
        <span class="severity ${escapeHtml(item.severity)}">${escapeHtml(item.severity)}</span>
      </div>
      <p class="line">Line ${item.line} · Confidence ${item.confidence}%</p>
      <p><strong>Evidence:</strong> ${escapeHtml(item.evidence)}</p>
      <p class="recommendation"><strong>Recommendation:</strong> ${escapeHtml(item.recommendation)}</p>
    </article>`).join("");
}

analyzeButton.addEventListener("click", async () => {
  const code = codeBox.value.trim();
  if (!code) {
    codeBox.focus();
    document.getElementById("resultState").textContent = "SOURCE REQUIRED";
    return;
  }
  analyzeButton.disabled = true;
  analyzeButton.querySelector("span").textContent = "Analyzing...";
  document.getElementById("resultState").textContent = "ANALYZING";
  try {
    const response = await fetch("/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        code,
        language: document.getElementById("language").value,
        issue: document.getElementById("issue").value,
        expected_behavior: document.getElementById("expected").value
      })
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Analysis failed.");
    document.getElementById("emptyState").classList.add("hidden");
    document.getElementById("resultContent").classList.remove("hidden");
    document.getElementById("summary").textContent = data.summary;
    document.getElementById("resultMeta").textContent = `${data.analyzed_lines} lines analyzed · ${data.method}`;
    renderFindings(data.findings);
    document.getElementById("resultState").textContent = `${data.findings.length} FINDING(S)`;
  } catch (error) {
    document.getElementById("resultState").textContent = "ERROR";
    alert(error.message);
  } finally {
    analyzeButton.disabled = false;
    analyzeButton.querySelector("span").textContent = "Analyze source";
  }
});
updateLines();
