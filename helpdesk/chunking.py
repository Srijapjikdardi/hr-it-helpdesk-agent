"""Split policy markdown files into one chunk per '## ' section."""
from dataclasses import dataclass
from pathlib import Path

MAX_CHARS = 1200  # long sections are split on paragraphs


@dataclass
class Chunk:
    source: str   # file name
    section: str  # section heading
    content: str  # text that gets embedded and shown to the LLM


def chunk_markdown(text: str, source: str) -> list[Chunk]:
    title = source
    sections: list[tuple[str, list[str]]] = []
    current = ("Overview", [])
    for line in text.splitlines():
        if line.startswith("# "):
            title = line[2:].strip()
        elif line.startswith("## "):
            if any(l.strip() for l in current[1]):
                sections.append(current)
            current = (line[3:].strip(), [])
        else:
            current[1].append(line)
    if any(l.strip() for l in current[1]):
        sections.append(current)

    chunks: list[Chunk] = []
    for section, lines in sections:
        body = "\n".join(lines).strip()
        for part in _split_long(body):
            # Title + section in the text helps retrieval ("Leave Policy - Sick Leave")
            chunks.append(Chunk(source, section, f"{title} - {section}\n{part}"))
    return chunks


def _split_long(body: str) -> list[str]:
    if len(body) <= MAX_CHARS:
        return [body]
    parts, buf = [], ""
    for para in body.split("\n\n"):
        if buf and len(buf) + len(para) > MAX_CHARS:
            parts.append(buf.strip())
            buf = ""
        buf += para + "\n\n"
    if buf.strip():
        parts.append(buf.strip())
    return parts


def load_policy_chunks(policy_dir: Path) -> list[Chunk]:
    chunks: list[Chunk] = []
    for path in sorted(policy_dir.glob("*.md")):
        chunks.extend(chunk_markdown(path.read_text(encoding="utf-8"), path.name))
    return chunks
