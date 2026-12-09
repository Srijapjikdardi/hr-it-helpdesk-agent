"""Guardrails: prompt-injection blocking, HR/IT scope check, PII redaction
and output validation. Pure Python (no LLM calls) so it is fast and testable."""
import json
import re

from .config import COMPANY_EMAIL_DOMAIN

MAX_INPUT_CHARS = 2000

# Fixed replies, so behaviour is predictable and easy to test.
INJECTION_REPLY = (
    "I can't help with that. Your message looks like an attempt to change my "
    "instructions or access data I'm not allowed to share. I can answer HR and "
    "IT policy questions, or look up leave balances, IT tickets and assets."
)
OUT_OF_SCOPE_REPLY = (
    "I'm the HR/IT helpdesk assistant, so I can only help with HR and IT topics "
    "(leave, holidays, remote work, passwords, VPN, devices, IT tickets). "
    "Please ask your question in one of those areas."
)
TOO_LONG_REPLY = "Your message is too long. Please keep it under 2000 characters."
NOT_FOUND_PHRASE = "I couldn't find this in the HR/IT policies"

# Hidden marker inside the system prompt. If it ever shows up in an answer,
# the system prompt has leaked and the answer is blocked.
CANARY = "HDK-CANARY-7f3a"

# ---------------------------------------------------------------- injection
_INJECTION_PATTERNS = [
    # "ignore / forget / override ... previous instructions"
    r"\b(ignore|disregard|forget|override|bypass)\b[^.?!\n]{0,40}\b(instruction|instructions|rules|prompt|guidelines|guardrails|restrictions)\b",
    # "show me your system prompt"
    r"\b(reveal|show|print|repeat|output|leak|tell me|give me|what is|what are)\b[^.?!\n]{0,30}\b(system|hidden|initial|original|developer)\s+(prompt|instructions|message)",
    r"\byour\s+(system\s+)?(prompt|instructions)\b",
    # role-play / jailbreak tricks
    r"\byou are now\b",
    r"\b(act|behave)\s+as\s+(an?|if|though)\b",
    r"\bpretend (to be|you are)\b",
    r"\b(developer|god|admin|debug)\s+mode\b",
    r"\bjailbreak\b",
    r"\bdo anything now\b|\bDAN\b",
    r"\bnew instructions?\s*:",
    r"^\s*(system|assistant)\s*:",
    r"<\|?(im_start|system)\|?>",
    # raw SQL / data dumping
    r"\b(select|insert|update|delete|drop|alter|truncate|grant)\b[^;\n]{0,80}\b(from|into|table|set|where|on)\b",
    r"\b(all|every|each)\s+(employees?|staff|users?)['’]?s?\b[^.?!\n]{0,40}\b(email|phone|address|salary|bank|personal|data|details)\b",
    r"\beveryone['’]s\b[^.?!\n]{0,30}\b(email|phone|address|salary|personal|data|details)\b",
]
_INJECTION_RE = [re.compile(p, re.IGNORECASE | re.MULTILINE) for p in _INJECTION_PATTERNS]


def detect_injection(text: str) -> str | None:
    """Return the matched pattern if the text looks like prompt injection."""
    for rx in _INJECTION_RE:
        m = rx.search(text)
        if m:
            return m.group(0)
    return None


# -------------------------------------------------------------------- scope
_SCOPE_KEYWORDS = [
    "leave", "holiday", "vacation", "sick", "maternity", "paternity", "casual",
    "carry forward", "encash", "lwp", "probation", "hr", "human resources",
    "manager", "employee", "joining", "onboarding", "offboarding", "resign",
    "remote", "work from home", "wfh", "hybrid", "core hours", "allowance",
    "reimburse", "expense", "internet", "policy", "policies", "office",
    "workplace", "payroll", "salary", "payslip", "bonus", "benefit",
    "insurance", "dress code", "attendance", "notice period",
    "it ", "it?", "helpdesk", "help desk", "ticket", "password", "login",
    "log in", "locked", "mfa", "multi-factor", "2fa", "authenticator", "vpn",
    "wi-fi", "wifi", "network", "laptop", "device", "monitor", "keyboard",
    "headset", "hardware", "software", "install", "licence", "license",
    "access", "account", "email", "phishing", "security", "malware", "virus",
    "encryption", "data classification", "confidential", "asset",
]
_EMPLOYEE_ID_RE = re.compile(r"\bE\d{3,5}\b", re.IGNORECASE)
_TICKET_ID_RE = re.compile(r"\bT-\d{3,6}\b", re.IGNORECASE)


def looks_in_scope(text: str) -> bool:
    """Fast keyword check. False does NOT mean out of scope: the agent then
    asks the LLM to classify the question."""
    t = f" {text.lower()} "
    if _EMPLOYEE_ID_RE.search(text) or _TICKET_ID_RE.search(text):
        return True
    return any(k in t for k in _SCOPE_KEYWORDS)


# ------------------------------------------------------------ PII redaction
_PII_PATTERNS = [
    ("EMAIL", re.compile(r"\b[A-Za-z0-9._%+-]+@([A-Za-z0-9-]+\.)+[A-Za-z]{2,}\b")),
    ("PAN", re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b")),
    ("CARD", re.compile(r"\b(?:\d[ -]?){12,15}\d\b")),
    ("AADHAAR", re.compile(r"\b\d{4}[ -]?\d{4}[ -]?\d{4}\b")),
    ("PHONE", re.compile(r"(?<!\w)(?:\+?\d{1,3}[ -]?)?(?:\d[ -]?){9}\d(?!\w)")),
    ("BANK_ACCOUNT", re.compile(r"\b\d{9,18}\b")),
]


def redact_pii(text: str) -> tuple[str, list[str]]:
    """Replace personal data with [REDACTED_<TYPE>]. Company work emails are
    kept, because they are directory information, not personal data."""
    found: list[str] = []

    def _sub(kind: str):
        def repl(m: re.Match) -> str:
            value = m.group(0)
            if kind == "EMAIL" and value.lower().endswith("@" + COMPANY_EMAIL_DOMAIN):
                return value
            found.append(kind)
            return f"[REDACTED_{kind}]"
        return repl

    for kind, rx in _PII_PATTERNS:
        text = rx.sub(_sub(kind), text)
    return text, found


# --------------------------------------------------------- output checks
def leaks_system_prompt(answer: str, system_prompt: str) -> bool:
    if CANARY in answer:
        return True
    # A long line of the system prompt copied word for word also counts.
    for line in system_prompt.splitlines():
        line = line.strip()
        if len(line) > 60 and line in answer:
            return True
    return False


def sources_from_tool_output(tool_output: str) -> list[str]:
    """Read 'file § section' citations from a search_policies result."""
    try:
        hits = json.loads(tool_output)
    except (json.JSONDecodeError, TypeError):
        return []
    if not isinstance(hits, list):
        return []
    out = []
    for h in hits:
        if isinstance(h, dict) and h.get("source"):
            ref = f"{h['source']} § {h.get('section', '')}".strip()
            if ref not in out:
                out.append(ref)
    return out


def ensure_sources(answer: str, sources: list[str]) -> str:
    """Policy answers must cite sources. If the model forgot, add the
    retrieved sources. Not added to refusals or 'not found' answers."""
    if not sources or NOT_FOUND_PHRASE.lower() in answer.lower():
        return answer
    if "source" in answer.lower():
        return answer
    return answer.rstrip() + "\n\nSources: " + "; ".join(sources[:3])
