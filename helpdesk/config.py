"""Settings, read from environment variables (or a .env file)."""
import os
from pathlib import Path

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # dotenv is optional (e.g. in CI unit tests)
    pass

ROOT = Path(__file__).resolve().parent.parent
POLICY_DIR = ROOT / "data" / "policies"

# LLM in "provider:model" form, e.g.
#   google_genai:gemini-2.5-flash  (free tier, needs GOOGLE_API_KEY)
#   anthropic:claude-sonnet-4-5    (needs ANTHROPIC_API_KEY)
#   openai:gpt-4o-mini             (needs OPENAI_API_KEY)
LLM_MODEL = os.getenv("LLM_MODEL", "google_genai:gemini-2.5-flash")

# Admin connection: only used to load policy embeddings (ingest).
DATABASE_URL = os.getenv(
    "DATABASE_URL", "postgresql://helpdesk_admin:admin_pw@localhost:5432/helpdesk"
)
# Read-only connection: used by the agent (RAG search + MCP server).
READONLY_DATABASE_URL = os.getenv(
    "READONLY_DATABASE_URL", "postgresql://helpdesk_ro:readonly_pw@localhost:5432/helpdesk"
)

EMBED_MODEL = os.getenv("EMBED_MODEL", "BAAI/bge-small-en-v1.5")  # 384 dims, runs locally
TOP_K = int(os.getenv("RAG_TOP_K", "4"))
COMPANY_EMAIL_DOMAIN = "acmecorp.example"
