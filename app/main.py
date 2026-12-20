from pathlib import Path
import ast
import re
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(
    title="LOCVEX — AI-Powered Fault Localization Engine",
    description="A lightweight, evidence-based source-code fault localization tool.",
    version="0.1.0",
)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class AnalyzeRequest(BaseModel):
    code: str = Field(min_length=1, max_length=50000)
    language: str = "python"
    issue: str = ""
    expected_behavior: str = ""


class Finding(BaseModel):
    line: int
    severity: str
    title: str
    evidence: str
    recommendation: str
    confidence: int


class AnalyzeResponse(BaseModel):
    summary: str
    findings: list[Finding]
    analyzed_lines: int
    method: str


def _python_findings(code: str) -> list[Finding]:
    findings: list[Finding] = []
    lines = code.splitlines()

    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        line = max(1, exc.lineno or 1)
        snippet = lines[line - 1].strip() if line <= len(lines) else "Unable to read source line."
        findings.append(Finding(
            line=line, severity="high", title="Python syntax error",
            evidence=f"Parser reported: {exc.msg}. Source: {snippet}",
            recommendation="Correct the syntax at this line, then run the analyzer again.",
            confidence=98,
        ))
        return findings

    for node in ast.walk(tree):
        if isinstance(node, ast.Compare):
            for op in node.ops:
                if isinstance(op, (ast.Eq, ast.Is)):
                    continue
                if isinstance(op, ast.NotEq) and isinstance(node.left, ast.Constant) and node.left.value is None:
                    findings.append(Finding(
                        line=node.lineno, severity="medium", title="Use an explicit None comparison",
                        evidence="The code compares a value to None using !=.",
                        recommendation="Prefer `value is not None` for identity-based None checks.",
                        confidence=82,
                    ))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id == "eval":
                findings.append(Finding(
                    line=node.lineno, severity="high", title="Dynamic eval() usage",
                    evidence="eval() executes dynamically supplied Python expressions.",
                    recommendation="Avoid eval(); use a safe parser or explicit dispatch logic.",
                    confidence=91,
                ))
            elif node.func.id == "print":
                # Debug prints are only a low-confidence hint, not a defect by themselves.
                findings.append(Finding(
                    line=node.lineno, severity="info", title="Potential debug output",
                    evidence="A print() call is present in application code.",
                    recommendation="Confirm this output is intentional; use structured logging if needed.",
                    confidence=55,
                ))
        if isinstance(node, ast.ExceptHandler) and node.type is None:
            findings.append(Finding(
                line=node.lineno, severity="medium", title="Bare except clause",
                evidence="This handler catches every exception, including unexpected system-level errors.",
                recommendation="Catch the specific exception types expected at this point.",
                confidence=88,
            ))
        if isinstance(node, ast.FunctionDef):
            if len(node.body) == 1 and isinstance(node.body[0], ast.Pass):
                findings.append(Finding(
                    line=node.lineno, severity="medium", title="Empty function implementation",
                    evidence=f"Function `{node.name}` contains only pass.",
                    recommendation="Implement the function or raise NotImplementedError explicitly.",
                    confidence=86,
                ))

    # Lightweight suspicious-pattern checks; findings are explicitly heuristic.
    for idx, line in enumerate(lines, start=1):
        if re.search(r"\bTODO\b|\bFIXME\b", line, re.IGNORECASE):
            findings.append(Finding(
                line=idx, severity="info", title="Unresolved TODO/FIXME marker",
                evidence=line.strip()[:240],
                recommendation="Review whether this unfinished work is related to the reported issue.",
                confidence=60,
            ))

    # Stable unique findings by (line, title).
    unique = {}
    for item in findings:
        unique[(item.line, item.title)] = item
    return sorted(unique.values(), key=lambda item: ({"high": 0, "medium": 1, "info": 2}.get(item.severity, 3), item.line))


def analyze(request: AnalyzeRequest) -> AnalyzeResponse:
    if request.language.lower() != "python":
        raise HTTPException(status_code=400, detail="Version 0.1 supports Python source code only.")
    findings = _python_findings(request.code)
    if not findings:
        summary = "No suspicious patterns were detected by the current static heuristics."
    else:
        summary = f"Found {len(findings)} potential issue(s). Review the evidence before applying changes."
    if request.issue.strip():
        summary += " The reported issue was provided as context; findings are not proof of root cause."
    return AnalyzeResponse(
        summary=summary,
        findings=findings,
        analyzed_lines=len(request.code.splitlines()),
        method="Python AST checks + lightweight source-pattern heuristics",
    )


@app.get("/")
def index():
    return FileResponse(STATIC_DIR / "index.html")


@app.post("/api/analyze", response_model=AnalyzeResponse)
def analyze_endpoint(request: AnalyzeRequest):
    return analyze(request)


@app.get("/api/health")
def health():
    return {"status": "ok", "name": "LOCVEX", "version": "0.1.0"}
