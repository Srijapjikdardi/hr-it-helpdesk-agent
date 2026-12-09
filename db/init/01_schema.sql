-- Runs automatically on first start of the Postgres container.

CREATE EXTENSION IF NOT EXISTS vector;

-- Policy chunks for RAG (filled by: python -m helpdesk.ingest)
CREATE TABLE policy_chunks (
    id        SERIAL PRIMARY KEY,
    source    TEXT NOT NULL,          -- file name, e.g. leave_policy.md
    section   TEXT NOT NULL,          -- heading, e.g. Annual Leave
    content   TEXT NOT NULL,
    embedding vector(384) NOT NULL    -- BAAI/bge-small-en-v1.5
);

-- HR data
CREATE TABLE employees (
    employee_id    TEXT PRIMARY KEY,
    full_name      TEXT NOT NULL,
    department     TEXT NOT NULL,
    job_title      TEXT NOT NULL,
    manager_id     TEXT REFERENCES employees(employee_id),
    location       TEXT NOT NULL,
    work_email     TEXT NOT NULL,
    date_joined    DATE NOT NULL,
    -- personal data: never granted to the agent's read-only role
    personal_email TEXT,
    phone          TEXT,
    home_address   TEXT
);

CREATE TABLE leave_balances (
    employee_id      TEXT REFERENCES employees(employee_id),
    year             INT  NOT NULL,
    leave_type       TEXT NOT NULL CHECK (leave_type IN ('annual','sick','casual')),
    entitled_days    NUMERIC(4,1) NOT NULL,
    carried_forward  NUMERIC(4,1) NOT NULL DEFAULT 0,
    used_days        NUMERIC(4,1) NOT NULL DEFAULT 0,
    PRIMARY KEY (employee_id, year, leave_type)
);

-- IT data
CREATE TABLE it_tickets (
    ticket_id   TEXT PRIMARY KEY,
    employee_id TEXT REFERENCES employees(employee_id),
    category    TEXT NOT NULL,
    title       TEXT NOT NULL,
    priority    TEXT NOT NULL CHECK (priority IN ('P1','P2','P3','P4')),
    status      TEXT NOT NULL CHECK (status IN ('open','in_progress','resolved','closed')),
    created_at  DATE NOT NULL,
    updated_at  DATE NOT NULL
);

CREATE TABLE it_assets (
    asset_tag   TEXT PRIMARY KEY,
    employee_id TEXT REFERENCES employees(employee_id),
    asset_type  TEXT NOT NULL,
    model       TEXT NOT NULL,
    assigned_on DATE NOT NULL
);
