"""Kiểm liên kết tương đối trong mọi README đã có trong Git index."""

import json
import re
import subprocess
from collections import Counter
from functools import lru_cache
from pathlib import Path
from urllib.parse import unquote, urlsplit

from markdown_it import MarkdownIt


MARKDOWN = MarkdownIt("gfm-like", {"linkify": False})


def tracked_paths(root):
    listed = subprocess.check_output(["git", "ls-files", "-z"], cwd=root)
    return {Path(name) for name in listed.decode("utf-8").split("\0") if name}


def relative_links(tokens):
    for token in tokens:
        for child in token.children or ():
            if child.type in {"link_open", "image"}:
                href = child.attrGet("href" if child.type == "link_open" else "src")
                if href:
                    url = urlsplit(href)
                    if not url.scheme and not url.netloc:
                        yield token.map[0] + 1, href, url


@lru_cache(maxsize=None)
def markdown_anchors(path):
    tokens = MARKDOWN.parse(path.read_text(encoding="utf-8-sig"))
    used = set()
    suffixes = Counter()
    for opening, heading in zip(tokens, tokens[1:]):
        if opening.type != "heading_open":
            continue
        title = "".join(child.content for child in heading.children or ())
        slug = re.sub(r"[^\w -]", "", title.strip().lower()).replace(" ", "-")
        anchor = slug
        while anchor in used:
            suffixes[slug] += 1
            anchor = f"{slug}-{suffixes[slug]}"
        used.add(anchor)
    return used


def main():
    root = Path(__file__).resolve().parents[2]
    files = tracked_paths(root)
    targets = files | {parent for path in files for parent in path.parents}
    readmes = sorted(path for path in files if path.name == "README.md")
    checked = 0
    failures = []
    for readme in readmes:
        source = root / readme
        if not source.is_file():
            failures.append(f"{readme.as_posix()}: thiếu README")
            continue
        tokens = MARKDOWN.parse(source.read_text(encoding="utf-8-sig"))
        for line, href, url in relative_links(tokens):
            checked += 1
            destination = unquote(url.path)
            target = (source.parent / destination).resolve() if destination else source
            fragment = unquote(url.fragment)
            if not target.is_relative_to(root):
                reason = "đích nằm ngoài worktree"
            elif target.relative_to(root) not in targets or not target.exists():
                reason = "đích thiếu hoặc chỉ có ở local"
            elif fragment and target.is_file() and target.suffix.lower() == ".md":
                reason = "" if fragment in markdown_anchors(target) else "thiếu heading đích"
            else:
                reason = ""
            if reason:
                failures.append(f"{readme.as_posix()}:{line} {href} ({reason})")

    print(json.dumps(
        {"readmes": len(readmes), "relative_links": checked, "failures": failures},
        ensure_ascii=False,
        indent=2,
    ))
    return bool(failures) or not readmes


if __name__ == "__main__":
    raise SystemExit(main())
