"""Kiểm đích của liên kết Markdown nội bộ trong các README Wave 3."""

import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit


README_DIRS = (
    ".", "configs", "decisions", "docs", "dsp", "experiments", "firmware",
    "flow", "hardware", "mechanical", "reports", "requirements", "scripts",
    "simulation", "simulation/python", "simulation/matlab", "Instruction", "app",
)
LINK = re.compile(r"\[[^\]\n]+\]\((<[^>\n]+>|[^\s)]+)\)")
FENCE = re.compile(r"^ {0,3}(?:`{3,}|~{3,})")


def main(root):
    checked = 0
    failures = []
    for folder in README_DIRS:
        readme = root / folder / "README.md"
        if not readme.is_file():
            failures.append(f"{readme.relative_to(root)}: missing README")
            continue

        fenced = False
        for number, line in enumerate(readme.read_text(encoding="utf-8-sig").splitlines(), 1):
            if FENCE.match(line):
                fenced = not fenced
                continue
            if fenced:
                continue
            for match in LINK.finditer(line):
                href = urlsplit(match[1].strip("<>"))
                if href.scheme or href.netloc or not href.path:
                    continue
                target = (readme.parent / unquote(href.path)).resolve()
                checked += 1
                if not target.is_relative_to(root) or not target.exists():
                    failures.append(f"{readme.relative_to(root)}:{number}: {match[1]}")

    for failure in failures:
        print(f"FAIL {failure}")
    print(f"{len(README_DIRS)} README, {checked} relative links, {len(failures)} errors")
    return bool(failures)


if __name__ == "__main__":
    default_root = Path(__file__).resolve().parents[2]
    sys.exit(main(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else default_root))
