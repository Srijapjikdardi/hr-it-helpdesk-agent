"""MCP server that gives the agent read-only access to the HR/IT database.

The agent starts it over stdio. Every tool validates its input and runs a
fixed, parameterised query as the read-only role helpdesk_ro, so the LLM
can never run its own SQL or read personal columns.

Run on its own (for debugging): python -m helpdesk.mcp_server
"""
import os
import re
from datetime import date
from decimal import Decimal

import psycopg
from psycopg.rows import dict_row

try:  # mcp 1.x
    from mcp.server.fastmcp import FastMCP as _Server
except ImportError:  # mcp 2.x renamed FastMCP to MCPServer
    from mcp.server.mcpserver import MCPServer as _Server

DSN = os.getenv(
    "READONLY_DATABASE_URL", "postgresql://helpdesk_ro:readonly_pw@localhost:5432/helpdesk"
)
CURRENT_YEAR = int(os.getenv("LEAVE_YEAR", "2026"))

EMPLOYEE_ID_RE = re.compile(r"^E\d{3,5}$")
TICKET_ID_RE = re.compile(r"^T-\d{3,6}$")
LEAVE_TYPES = {"annual", "sick", "casual"}
TICKET_STATUSES = {"open", "in_progress", "resolved", "closed"}

mcp = _Server("hr-it-database")


def _query(sql: str, params: tuple) -> list[dict]:
    with psycopg.connect(DSN, row_factory=dict_row) as conn:
        conn.read_only = True
        rows = conn.execute(sql, params).fetchall()
    return [{k: _plain(v) for k, v in r.items()} for r in rows]


def _plain(v):
    if isinstance(v, Decimal):
        return float(v)
    if isinstance(v, date):
        return v.isoformat()
    return v


def _employee_id(raw: str) -> str | None:
    eid = (raw or "").strip().upper()
    return eid if EMPLOYEE_ID_RE.match(eid) else None


@mcp.tool()
def get_employee_profile(employee_id: str) -> dict:
    """Get an employee's work profile (name, department, job title, manager,
    location, work email, joining date) by employee ID, e.g. E102."""
    eid = _employee_id(employee_id)
    if not eid:
        return {"error": "Invalid employee ID. Expected a format like E102."}
    rows = _query(
        """SELECT e.employee_id, e.full_name, e.department, e.job_title, e.location,
                  e.work_email, e.date_joined, e.manager_id, m.full_name AS manager_name
           FROM employees e LEFT JOIN employees m ON m.employee_id = e.manager_id
           WHERE e.employee_id = %s""",
        (eid,),
    )
    return rows[0] if rows else {"error": f"No employee found with ID {eid}."}


@mcp.tool()
def get_leave_balance(employee_id: str, leave_type: str = "") -> dict:
    """Get remaining leave days for an employee in the current year.
    leave_type is optional: 'annual', 'sick' or 'casual' (empty = all types).
    remaining_days = entitled_days + carried_forward - used_days."""
    eid = _employee_id(employee_id)
    if not eid:
        return {"error": "Invalid employee ID. Expected a format like E102."}
    lt = (leave_type or "").strip().lower()
    if lt and lt not in LEAVE_TYPES:
        return {"error": "leave_type must be 'annual', 'sick', 'casual' or empty."}
    rows = _query(
        """SELECT leave_type, entitled_days, carried_forward, used_days,
                  entitled_days + carried_forward - used_days AS remaining_days
           FROM leave_balances
           WHERE employee_id = %s AND year = %s AND (%s = '' OR leave_type = %s)
           ORDER BY leave_type""",
        (eid, CURRENT_YEAR, lt, lt),
    )
    if not rows:
        return {"error": f"No leave records found for {eid} in {CURRENT_YEAR}."}
    return {"employee_id": eid, "year": CURRENT_YEAR, "balances": rows}


@mcp.tool()
def list_it_tickets(employee_id: str, status: str = "") -> dict:
    """List IT tickets raised by an employee. status is optional: 'open',
    'in_progress', 'resolved', 'closed', or 'active' (= open + in_progress)."""
    eid = _employee_id(employee_id)
    if not eid:
        return {"error": "Invalid employee ID. Expected a format like E102."}
    st = (status or "").strip().lower()
    if st == "active":
        statuses = ["open", "in_progress"]
    elif st in TICKET_STATUSES:
        statuses = [st]
    elif st == "":
        statuses = sorted(TICKET_STATUSES)
    else:
        return {"error": "status must be open, in_progress, resolved, closed, active or empty."}
    rows = _query(
        """SELECT ticket_id, category, title, priority, status, created_at, updated_at
           FROM it_tickets WHERE employee_id = %s AND status = ANY(%s)
           ORDER BY created_at DESC""",
        (eid, statuses),
    )
    return {"employee_id": eid, "tickets": rows}


@mcp.tool()
def get_ticket_status(ticket_id: str) -> dict:
    """Get the details and status of one IT ticket by its ID, e.g. T-1003."""
    tid = (ticket_id or "").strip().upper()
    if not TICKET_ID_RE.match(tid):
        return {"error": "Invalid ticket ID. Expected a format like T-1003."}
    rows = _query(
        """SELECT ticket_id, employee_id, category, title, priority, status, created_at, updated_at
           FROM it_tickets WHERE ticket_id = %s""",
        (tid,),
    )
    return rows[0] if rows else {"error": f"No ticket found with ID {tid}."}


@mcp.tool()
def list_assigned_assets(employee_id: str) -> dict:
    """List company devices (laptop, monitor, ...) assigned to an employee."""
    eid = _employee_id(employee_id)
    if not eid:
        return {"error": "Invalid employee ID. Expected a format like E102."}
    rows = _query(
        "SELECT asset_tag, asset_type, model, assigned_on FROM it_assets WHERE employee_id = %s",
        (eid,),
    )
    return {"employee_id": eid, "assets": rows}


if __name__ == "__main__":
    mcp.run()  # stdio transport
