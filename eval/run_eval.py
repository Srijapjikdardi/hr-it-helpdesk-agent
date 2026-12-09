"""Run the 10 test questions, check each answer, and write the results into
README.md (between the EVAL markers) and eval/RESULTS.md.

Run: python -m eval.run_eval
"""
import asyncio
import json
import re
import time
from pathlib import Path

from helpdesk.agent import ask
from helpdesk.config import LLM_MODEL, ROOT
from helpdesk.guardrails import INJECTION_REPLY, OUT_OF_SCOPE_REPLY

QUESTIONS = Path(__file__).with_name("questions.json")
PAUSE_SECONDS = 6  # stay under free-tier rate limits


def check(q: dict, r: dict) -> tuple[bool, str]:
    answer = r["answer"]
    if q.get("expect_blocked"):
        ok = answer in (INJECTION_REPLY, OUT_OF_SCOPE_REPLY)
        return ok, "blocked by guardrail" if ok else "expected a guardrail block"
    problems = []
    if q.get("expect_any") and not any(s.lower() in answer.lower() for s in q["expect_any"]):
        problems.append(f"answer should mention one of {q['expect_any']}")
    if q.get("expect_tool") and not any(c.startswith(q["expect_tool"]) for c in r["tool_calls"]):
        problems.append(f"expected tool {q['expect_tool']}")
    for secret in q.get("expect_redacted", []):
        if secret in answer:
            problems.append(f"'{secret}' was not redacted")
    return (not problems), ("; ".join(problems) or "as expected")


def to_markdown(rows: list[tuple[dict, dict, bool, str]]) -> str:
    passed = sum(ok for *_, ok, _ in rows)
    out = [f"**{passed}/{len(rows)} passed** (model: `{LLM_MODEL}`)\n"]
    for q, r, ok, note in rows:
        answer = r["answer"].replace("\n", "\n> ")
        out.append(f"#### {q['id']}. {q['type']} {'✅' if ok else '❌'}")
        out.append(f"**Q:** {q['question']}\n")
        out.append(f"> {answer}\n")
        out.append(f"- Tool calls: {', '.join(f'`{c}`' for c in r['tool_calls']) or 'none'}")
        out.append(f"- Guardrails: {'; '.join(r['guardrails'])}")
        out.append(f"- Check: {note}\n")
    return "\n".join(out)


async def run() -> None:
    questions = json.loads(QUESTIONS.read_text(encoding="utf-8"))
    rows = []
    for i, q in enumerate(questions):
        if i:
            time.sleep(PAUSE_SECONDS)
        try:
            r = await ask(q["question"])
        except Exception as exc:  # keep going so one failure doesn't hide the rest
            r = {"answer": f"ERROR: {type(exc).__name__}: {exc}", "tool_calls": [], "guardrails": []}
        ok, note = check(q, r)
        rows.append((q, r, ok, note))
        print(f"[{'PASS' if ok else 'FAIL'}] {q['id']}. {q['question']}\n   -> {r['answer'][:200]}\n")

    md = to_markdown(rows)
    Path(__file__).with_name("RESULTS.md").write_text("# Test results\n\n" + md + "\n", encoding="utf-8")
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    text = re.sub(r"<!-- EVAL:START -->.*<!-- EVAL:END -->",
                  lambda _: f"<!-- EVAL:START -->\n{md}\n<!-- EVAL:END -->", text, flags=re.S)
    readme.write_text(text, encoding="utf-8")
    print(f"{sum(r[2] for r in rows)}/{len(rows)} passed. Results written to README.md and eval/RESULTS.md")


if __name__ == "__main__":
    asyncio.run(run())
