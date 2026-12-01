"""Language hints for text-only reviews; unknown source can be labelled explicitly."""
from __future__ import annotations

import re
from pathlib import Path

EXTENSIONS = {
    ".py": "Python", ".js": "JavaScript", ".jsx": "JavaScript",
    ".mjs": "JavaScript", ".cjs": "JavaScript",
    ".ts": "TypeScript", ".tsx": "TypeScript",
    ".java": "Java", ".kt": "Kotlin", ".kts": "Kotlin",
    ".go": "Go", ".php": "PHP", ".cs": "C#",
    ".rb": "Ruby", ".rs": "Rust", ".swift": "Swift",
    ".dart": "Dart", ".ex": "Elixir", ".exs": "Elixir",
    ".c": "C", ".h": "C/C++", ".cpp": "C++", ".cc": "C++",
    ".hpp": "C++", ".scala": "Scala", ".fs": "F#",
}
LANGUAGE_HINT = re.compile(r"[A-Za-z][A-Za-z0-9+#. /-]{0,39}\Z")


def detect_language(file_name: str, explicit: str | None = None) -> str:
    if explicit is not None and explicit.strip():
        hint = explicit.strip()
        if not LANGUAGE_HINT.fullmatch(hint):
            raise ValueError("invalid_language")
        return hint
    return EXTENSIONS.get(Path(file_name).suffix.lower(), "Không xác định")
