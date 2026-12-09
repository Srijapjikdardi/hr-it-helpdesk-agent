from helpdesk.chunking import chunk_markdown, load_policy_chunks
from helpdesk.config import POLICY_DIR


def test_one_chunk_per_section():
    md = "# Leave Policy\nIntro line.\n\n## Annual Leave\n18 days.\n\n## Sick Leave\n10 days.\n"
    chunks = chunk_markdown(md, "leave_policy.md")
    assert [c.section for c in chunks] == ["Overview", "Annual Leave", "Sick Leave"]
    assert chunks[1].content.startswith("Leave Policy - Annual Leave")
    assert all(c.source == "leave_policy.md" for c in chunks)


def test_long_section_is_split():
    md = "# T\n## Big\n" + "\n\n".join(["word " * 100] * 5)
    chunks = chunk_markdown(md, "t.md")
    assert len(chunks) > 1
    assert all(len(c.content) < 1400 for c in chunks)


def test_real_policies_load():
    chunks = load_policy_chunks(POLICY_DIR)
    sources = {c.source for c in chunks}
    assert {"leave_policy.md", "it_security_policy.md", "it_support_policy.md", "remote_work_policy.md"} <= sources
    assert any(c.section == "Carry Forward and Encashment" for c in chunks)
