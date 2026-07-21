import difflib


class DiffEngine:
    def compare(self, old_text: str, new_text: str) -> dict:
        old_lines = self._lines(old_text)
        new_lines = self._lines(new_text)
        diff = difflib.ndiff(old_lines, new_lines)

        added: list[str] = []
        removed: list[str] = []
        for line in diff:
            if line.startswith("+ "):
                added.append(line[2:])
            elif line.startswith("- "):
                removed.append(line[2:])

        return {
            "added_text": "\n".join(added),
            "removed_text": "\n".join(removed),
            "changed_summary": self._summary(added, removed),
        }

    def _lines(self, text: str) -> list[str]:
        return [line.strip() for line in (text or "").splitlines() if line.strip()]

    def _summary(self, added: list[str], removed: list[str]) -> str:
        parts = []
        if added:
            parts.append(f"{len(added)} added line{'s' if len(added) != 1 else ''}")
        if removed:
            parts.append(f"{len(removed)} removed line{'s' if len(removed) != 1 else ''}")
        return ", ".join(parts) if parts else "No textual changes"
