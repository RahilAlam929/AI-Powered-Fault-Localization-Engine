from app.main import AnalyzeRequest, analyze


def test_flags_eval_usage():
    result = analyze(AnalyzeRequest(code="def run(x):\n    return eval(x)"))
    assert any(item.title == "Dynamic eval() usage" for item in result.findings)


def test_flags_bare_except():
    result = analyze(AnalyzeRequest(code="try:\n    work()\nexcept:\n    pass"))
    assert any(item.title == "Bare except clause" for item in result.findings)


def test_syntax_error_is_reported():
    result = analyze(AnalyzeRequest(code="def broken(:\n    pass"))
    assert result.findings[0].title == "Python syntax error"


def test_clean_code_returns_no_findings():
    result = analyze(AnalyzeRequest(code="def add(a, b):\n    return a + b"))
    assert result.findings == []
