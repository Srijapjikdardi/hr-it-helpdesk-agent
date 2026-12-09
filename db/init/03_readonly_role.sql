-- The agent (MCP server + RAG search) connects with this read-only role.
-- Personal columns (personal_email, phone, home_address) are NOT granted,
-- so even a manipulated tool call cannot read them.

CREATE ROLE helpdesk_ro LOGIN PASSWORD 'readonly_pw';
ALTER ROLE helpdesk_ro SET default_transaction_read_only = on;

GRANT CONNECT ON DATABASE helpdesk TO helpdesk_ro;
GRANT USAGE ON SCHEMA public TO helpdesk_ro;

GRANT SELECT (employee_id, full_name, department, job_title, manager_id, location, work_email, date_joined)
    ON employees TO helpdesk_ro;
GRANT SELECT ON leave_balances, it_tickets, it_assets, policy_chunks TO helpdesk_ro;
