"""Kiểm đích nội bộ của link Markdown trong các tệp được truyền vào."""

import argparse
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit


DESTINATION = r"(?:<([^>\n]+)>|([^\s)]+))"
INLINE = re.compile(r"\[[^\]\n]*\]\(" + DESTINATION)
REFERENCE = re.compile(r"^ {0,3}\[[^\]\n]+\]:\s*" + DESTINATION)
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")


def destinations(path):
    fence = None
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        marker = FENCE.match(line)
        if fence:
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence):
                if not line[marker.end():].strip():
                    fence = None
            continue
        if marker:
            fence = marker[1]
            continue
        line = re.sub(r"(`+)(.*?)\1", "", line)
        matches = list(INLINE.finditer(line))
        reference = REFERENCE.match(line)
        if reference:
            matches.append(reference)
        for match in matches:
            destination = match[1] or match[2]
            url = urlsplit(destination)
            if not url.scheme and not url.netloc and not url.path.startswith("/"):
                yield number, destination, path.parent / unquote(url.path) if url.path else path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path, nargs="+")
    args = parser.parse_args()
    checked = 0
    errors = 0
    for path in args.files:
        for number, destination, target in destinations(path):
            checked += 1
            if not target.exists():
                print(f"{path}:{number}: thiếu đích {destination}")
                errors += 1
    print(f"{'FAIL' if errors else 'PASS'}: {checked} liên kết, "
          f"{len(args.files)} tệp Markdown, {errors} đích thiếu")
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
