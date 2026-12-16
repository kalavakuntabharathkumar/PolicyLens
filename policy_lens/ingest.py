from pathlib import Path
import re

def split_sections(text, source):
    sections = []
    current_title = "General"
    buffer = []
    for line in text.splitlines():
        if line.strip().startswith("#"):
            if buffer:
                sections.append({"source": source, "section": current_title,
                                 "text": "\n".join(buffer).strip()})
            current_title = line.lstrip("# ").strip() or "General"
            buffer = []
        else:
            buffer.append(line)
    if buffer:
        sections.append({"source": source, "section": current_title,
                         "text": "\n".join(buffer).strip()})
    return [s for s in sections if s["text"]]

def load_documents(folder):
    docs = []
    for path in sorted(Path(folder).glob("*.md")) + sorted(Path(folder).glob("*.txt")):
        docs.extend(split_sections(path.read_text(encoding="utf-8"), path.name))
    return docs
