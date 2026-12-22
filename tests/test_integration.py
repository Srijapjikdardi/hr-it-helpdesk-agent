"""Checks against a real Postgres + pgvector, without an LLM.

Needs the database from docker compose:
    RUN_INTEGRATION=1 python -m pytest -q tests/test_integration.py
The retrieval tests also need `python -m helpdesk.ingest` to have been run.
"""
import os

import pytest

if os.getenv("RUN_INTEGRATION") != "1":
    pytest.skip("set RUN_INTEGRATION=1 to run", allow_module_level=True)

import psycopg

from helpdesk import mcp_server as db
from helpdesk.config import READONLY_DATABASE_URL


def _balances(eid):
    return {b["leave_type"]: b["remaining_days"] for b in db.get_leave_balance(eid)["balances"]}


def test_leave_balance():
    assert _balances("E102")["annual"] == 12
    assert _balances("E107")["sick"] == 6


def test_active_tickets():
    ids = {t["ticket_id"] for t in db.list_it_tickets("E104", "active")["tickets"]}
    assert ids == {"T-1003", "T-1007"}


def test_profile_has_manager_and_no_personal_data():
    p = db.get_employee_profile("E103")
    assert p["manager_name"] == "Ananya Rao"
    assert not {"personal_email", "phone", "home_address"} & set(p)


def test_sql_in_employee_id_is_rejected():
    assert "error" in db.get_employee_profile("E102' OR '1'='1")


@pytest.mark.parametrize("sql", [
    "SELECT personal_email FROM employees",
    "SELECT phone FROM employees",
    "SELECT * FROM employees",
])
def test_readonly_role_cannot_read_personal_columns(sql):
    with psycopg.connect(READONLY_DATABASE_URL) as conn:
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            conn.execute(sql)


def test_readonly_role_cannot_write():
    with psycopg.connect(READONLY_DATABASE_URL) as conn:
        with pytest.raises(psycopg.Error):
            conn.execute("UPDATE leave_balances SET used_days = 0")


@pytest.mark.skipif(os.getenv("SKIP_EMBEDDINGS") == "1", reason="embedding model not available")
@pytest.mark.parametrize("question, source, text", [
    ("How many annual leave days do I get per year?", "leave_policy.md", "18"),
    ("I got locked out after too many wrong passwords. How long is the lockout?", None, "30 minutes"),
])
def test_policy_search_finds_the_answer(question, source, text):
    from helpdesk.rag import search_policies

    hits = search_policies(question)
    assert any(text in h["text"] and source in (None, h["source"]) for h in hits)
