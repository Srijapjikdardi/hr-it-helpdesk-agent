"""The evaluation must never publish a run that did not reach the LLM."""
import asyncio
import json

from eval import run_eval


def test_missing_key_is_reported():
    assert run_eval.missing_api_key("google_genai:gemini-2.5-flash", {}) == "GOOGLE_API_KEY"
    assert run_eval.missing_api_key("google_genai:gemini-2.5-flash", {"GOOGLE_API_KEY": " "}) == "GOOGLE_API_KEY"
    assert run_eval.missing_api_key("anthropic:claude-sonnet-4-5", {"GOOGLE_API_KEY": "x"}) == "ANTHROPIC_API_KEY"


def test_present_key_is_accepted():
    assert run_eval.missing_api_key("google_genai:gemini-2.5-flash", {"GEMINI_API_KEY": "x"}) is None


def test_run_without_key_writes_nothing(monkeypatch):
    for names in run_eval.API_KEYS.values():
        for n in names:
            monkeypatch.delenv(n, raising=False)
    files = [run_eval.ROOT / "README.md", run_eval.ROOT / "eval" / "RESULTS.md"]
    before = [f.read_text(encoding="utf-8") for f in files]
    assert asyncio.run(run_eval.run()) == 2
    assert [f.read_text(encoding="utf-8") for f in files] == before


def test_check_flags_wrong_answer_and_missing_tool():
    q = {"expect_any": ["12"], "expect_tool": "get_leave_balance"}
    assert run_eval.check(q, {"answer": "12 days", "tool_calls": ["get_leave_balance(employee_id='E102')"]})[0]
    assert not run_eval.check(q, {"answer": "7 days", "tool_calls": []})[0]


def test_questions_file_has_ten_questions():
    assert len(json.loads(run_eval.QUESTIONS.read_text(encoding="utf-8"))) == 10
