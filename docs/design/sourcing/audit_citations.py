"""Kiểm kê trích dẫn V2 từ một commit Git và ghi bằng chứng vào run mới."""

import argparse
import ast
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import datetime, timezone
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import platform
import re
import subprocess
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import unquote, urldefrag, urlsplit
from urllib.request import Request, urlopen

import pymupdf


WORKTREE = Path(__file__).resolve().parents[3]
FT801_SPECS = 'mechanical/references/ft801_verified_specs.md'
SCOPE = (
    'docs/v2', 'hardware/handoff', 'hardware/HANDOFF_V1.md', 'hardware/HANDOFF.md',
    'hardware/REVIEW_CHECKLIST.md', 'hardware/breadboard', 'hardware/schematic',
    'mechanical', 'reports/handoff', 'reports/review', 'decisions/DECISIONS.md',
)
REFERENCE_DIRS = ('datasheets', 'papers', 'samples', 'upstream', 'vendor_models', 'notes', 'digitized')
TEXT_TYPES = {
    '.md', '.json', '.csv', '.py', '.txt', '.yaml', '.yml', '.rst', '.html',
    '.kicad_sch', '.kicad_sym', '.kicad_mod', '.net', '.rpt',
}
URL = re.compile(r'''https?://[^\s<>"'`\[\]|\\]+''', re.I)
MARKDOWN_TARGET = re.compile(r'\]\(\s*(?:<([^>]+)>|([^\s)]+))|^\s*\[[^]]+\]:\s*(?:<([^>]+)>|(\S+))')
FILE_EXT = r'(?:pdf|txt|md|json|csv|tsv|log|py|m|ps1|c|h|wav|flac|zip|png|svg|kicad_(?:sch|pro|net|sym|mod)|net|rpt|step|stl|fcstd|cir|raw|lib|asc|yml|yaml|bin)'
PATH = re.compile(
    rf'(?<![\w.%/\\-])(?:[A-Za-z]:[/\\])?(?:[\w.*%+-]+[/\\])*'
    rf'[\w*%+-][\w.*%+-]*\.{FILE_EXT}(?![\w/])(?:#[-\w=.]+)?', re.I,
)
LOCATOR = re.compile(
    r'(?<!\w)(?:trang(?:\s+PDF)?|tr\.|pp?\.|pages?|bảng|b\.|tables?|'
    r'hình|h\.|fig(?:ure)?\.?|§)\s*\d+(?:[.-]\d+)*(?:\s*[-–—,/]\s*\d+(?:[.-]\d+)*)*'
    r'|#(?:page=\d+|L\d+(?:-L\d+)?)', re.I,
)
OLD_PATTERNS = {
    'vbat_divider': r'\b(?:120\s*k(?:\s*(?:Ω|ohm))?|47\s*k\s*(?:Ω|ohm)|(?:VIN\s*\*)?47\s*/\s*167|120\s*/\s*47\s*k)(?!\w)|\b(?:120000|47000)\b',
    'vbat_stop': r'(?<!\d)3[,.]9(?:0)?\s*(?:V\b|[–—-]\s*4[,.]0)|\b3900\b',
    'vbat_wait': r'(?<!\d)20\s*(?:ms\b|e[−+-]?3\b)|\bCAPTURE_VBAT_SETTLE_MS\b',
    'reset': r'MAX809T|TL431',
    'mclk': r'\bGPIO[ _-]*7\b|\b(?:MCLK|SCKI)\w*\s*[=:]\s*7\b',
    'pcm186x_package': r'(?<!\d)28\s*[-–]?\s*(?:pins?\b|chân)|\bTSSOP[ -]?28\b',
    'discard': r'(?<!\d)1[,.]12(?:0)?\s*(?:s\b|giây)|\b(?:1120|17920|17[.,]920)\b',
    'fixture': r'dây\s+chuyển|khác\s+J_CART',
    'straps': r'nối\s+cứng|hard[ -]?strap',
    'f1_100ma': r'(?<!\d)100\s*mA\b|MF-NSMF010\w*',
    'j_cart_refdes': r'\bJ_CART\b',
    'xh2_suffix': r'\bB2B-XH-A(?![\w]|\s*\(LF\)\(SN\))',
    'missing_series_r': r'chưa\s+(?:có|thêm|đặt|chừa)\s+(?:R\b|điện\s+trở)|(?:MCLK|DIN|DOUT).{0,100}(?:no|without)\s+(?:series\s+)?resistor',
}
HEX = re.compile(r'^[a-f0-9]{64}$', re.I)


def git(*args):
    return subprocess.check_output(['git', '-C', str(WORKTREE), *args])


def digest(path):
    with path.open('rb') as stream:
        checksum = sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            checksum.update(block)
    return checksum.hexdigest()


def cleaned_url(value):
    value = unescape(value.rstrip('.,;:!?。·'))
    while value.endswith(')') and value.count(')') > value.count('('):
        value = value[:-1].rstrip('.,;:!?。·')
    return value


def scan(file, site, line):
    fields = next(csv.reader([line])) if file.endswith('.csv') else [line]
    urls = [cleaned_url(match.group()) for field in fields for match in URL.finditer(field)]
    paths = set()
    for target in MARKDOWN_TARGET.finditer(line) if file.endswith('.md') else ():
        value = next(group for group in target.groups() if group is not None).strip()
        if (value and not urlsplit(value).scheme) or re.match(r'^[A-Za-z]:[/\\]', value):
            paths.add(value)
    without_links = URL.sub(' ', MARKDOWN_TARGET.sub(' ', line) if file.endswith('.md') else ' | '.join(fields))
    for code in re.findall(r'`([^`]+)`', without_links):
        path_in_code = re.fullmatch(
            rf'(?:[A-Za-z]:[/\\])?(?:(?:[\w.*%+-]+[/\\])+|[\w .*/%+\\-]+\.{FILE_EXT}(?::\d+)?)',
            code, re.I,
        )
        if path_in_code and not code.startswith(('py ', 'python ')):
            paths.add(code)
            without_links = without_links.replace(f'`{code}`', ' ', 1)
    paths.update(match.group() for match in PATH.finditer(without_links))
    locators = list(dict.fromkeys(match.group() for match in LOCATOR.finditer(line)))
    if not (urls or paths or locators):
        return None
    return dict(file=file, site=site, urls=list(dict.fromkeys(urls)), paths=sorted(paths),
                locators=locators, context=line.strip())


def citation_lines(file, data):
    suffix = Path(file).suffix.lower()
    if suffix == '.pdf':
        with pymupdf.open(stream=data, filetype='pdf') as pdf:
            for index, page in enumerate(pdf, 1):
                for line_no, line in enumerate(page.get_text().splitlines(), 1):
                    yield f'p{index}:{line_no}', line
                for link in page.get_links():
                    if link.get('uri'):
                        yield f'p{index}:link', link['uri']
    elif suffix in TEXT_TYPES:
        source = data.decode('utf-8-sig')
        decision_section = False
        for number, line in enumerate(source.splitlines(), 1):
            if file == 'decisions/DECISIONS.md':
                if line.startswith('## '):
                    decision_section = line.startswith('## V2')
                if not (decision_section and (not line.startswith('| D') or line.startswith('| D-V2-'))):
                    continue
            yield str(number), line
        if suffix == '.py':
            tree = ast.parse(source)
            prefixes = {
                node.targets[0].id: node.value.value
                for node in tree.body if isinstance(node, ast.Assign) and len(node.targets) == 1
                and isinstance(node.targets[0], ast.Name) and isinstance(node.value, ast.Constant)
                and isinstance(node.value.value, str) and URL.fullmatch(node.value.value)
            }
            for node in ast.walk(tree):
                if (isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add)
                        and isinstance(node.left, ast.Name) and node.left.id in prefixes
                        and isinstance(node.right, ast.Constant) and isinstance(node.right.value, str)):
                    yield f'{node.lineno}:url', prefixes[node.left.id] + node.right.value


def old_values(revision):
    # Giữ hit thô để người review phân loại HISTORY và khớp giả.
    hits = []
    for key, pattern in OLD_PATTERNS.items():
        result = subprocess.run(
            ['git', '-C', str(WORKTREE), 'grep', '-I', '-n', '-z', '-P', '-i', pattern,
             revision, '--', ':!reports/**', ':!docs/design/sourcing/audit_citations.py',
             ':!docs/design/sourcing/citation_audit.md'],
            capture_output=True, check=False,
        )
        if result.returncode not in {0, 1}:
            result.check_returncode()
        rows = result.stdout.decode('utf-8', errors='replace').split('\n')
        for row in filter(None, rows):
            path, line, context = row.split('\0', 2)
            hits.append(dict(file=path.split(':', 1)[1], site=int(line), pattern=key, context=context.strip()))
    return sorted(hits, key=lambda row: (row['file'], row['site'], row['pattern']))


def records(node):
    if isinstance(node, list):
        for item in node:
            yield from records(item)
    elif isinstance(node, dict):
        name = node.get('absolute_path') or node.get('local_path') or node.get('path') or node.get('file')
        for filename, checksum in ((name, node.get('sha256')), (node.get('pdf_path'), node.get('pdf_sha256'))):
            if isinstance(filename, str) and isinstance(checksum, str) and HEX.fullmatch(checksum):
                yield filename, checksum.lower()
        if isinstance(node.get('run'), str) and isinstance(node.get('run_manifest_sha256'), str):
            if HEX.fullmatch(node['run_manifest_sha256']):
                yield str(Path(node['run']) / 'manifest.json'), node['run_manifest_sha256'].lower()
        for key, value in node.items():
            if isinstance(value, str) and HEX.fullmatch(value) and re.search(rf'\.{FILE_EXT}$', key, re.I):
                yield key, value.lower()
            yield from records(value)


def resolve(file, value, main):
    value = unquote(urldefrag(value)[0]).replace('\\', '/')
    value = re.sub(r':\d+(?::\d+)?$', '', value)
    path = Path(value)
    if not value:
        return [WORKTREE / file]
    if path.is_absolute():
        return [path]
    first = value.split('/', 1)[0]
    if first in REFERENCE_DIRS:
        return [main / 'references' / path]
    if first in {'references', 'runs'}:
        return [main / path]
    relative = (WORKTREE / Path(file).parent / path).resolve()
    if relative.is_relative_to(WORKTREE / 'references'):
        return [main / relative.relative_to(WORKTREE), relative]
    return [relative, WORKTREE / path]


def path_key(path):
    return path.resolve()


def checksum_index(main, citations, tracked_metadata, extra_metadata):
    refs = main / 'references'
    metadata = {refs / 'downloads.json', refs / 'papers_download_log.json', *extra_metadata}
    for subdir in REFERENCE_DIRS:
        metadata.update(refs.joinpath(subdir).glob('*.json'))
    for citation in citations:
        for value in citation['paths']:
            for path in resolve(citation['file'], value, main):
                if path.suffix == '.json' and path.is_relative_to(main) and path.is_file():
                    metadata.add(path)
                if path.is_relative_to(main / 'runs') and path.is_dir() and (path / 'manifest.json').is_file():
                    metadata.add(path / 'manifest.json')
    documents = dict(tracked_metadata)
    documents.update({path: path.read_bytes() for path in metadata if path.is_file()})
    index = defaultdict(set)
    consumed, errors = {}, {}
    for path, data in sorted(documents.items()):
        consumed[str(path)] = sha256(data).hexdigest()
        try:
            source = data.decode('utf-8-sig')
            if path.suffix == '.md':
                entries = re.findall(
                    r'`((?:references/)?(?:datasheets|vendor_models|papers)/[\w./-]+)`[^\n]*?\b([a-fA-F0-9]{64})\b',
                    source,
                )
            else:
                entries = records(json.loads(source))
        except (ValueError, UnicodeError) as error:
            errors[str(path)] = str(error)
            continue
        for name, checksum in entries:
            candidate = Path(name)
            if not candidate.parts:
                continue
            if candidate.is_absolute():
                candidates = [candidate]
            elif candidate.parts[0] in REFERENCE_DIRS:
                candidates = [refs / candidate]
            elif candidate.parts[0] in {'references', 'runs'}:
                candidates = [main / candidate]
            else:
                candidates = [path.parent / candidate]
            for target in candidates:
                index[path_key(target)].add((str(path), checksum))
    return index, consumed, errors


def audit_path(file, value, main, index, cache, basenames):
    paths = resolve(file, value, main)
    found = next((path for path in paths if path.exists()), None)
    shorthand = False
    if found is None:
        # Tên tệp rời có thể là shorthand. Chỉ gợi ý khi tên đó duy nhất.
        options = basenames.get(value.casefold(), ())
        if len(options) == 1:
            found = next(iter(options))
            shorthand = True
    if found is None:
        if '*' in value and any(list(path.parent.glob(path.name)) for path in paths if path.parent.is_dir()):
            return dict(status='PATTERN_MATCH', candidates=[str(p) for p in paths])
        return dict(status='MISSING', candidates=[str(p) for p in paths])
    if found.is_dir():
        return dict(status='DIRECTORY', path=str(found.resolve()))
    key = path_key(found)
    if key not in cache:
        checksum = digest(found)
        expected = sorted(index.get(key, ()))
        status = 'UNPINNED'
        if expected:
            status = 'MATCH' if all(checksum == sha for _, sha in expected) else 'MISMATCH'
        if found.suffix.lower() == '.pdf':
            with found.open('rb') as stream:
                if stream.read(4) != b'%PDF':
                    status = 'INVALID_PDF'
        cache[key] = dict(status=status, path=str(found.resolve()), sha256=checksum, expected=expected)
    return dict(cache[key], resolution='BASENAME_CANDIDATE' if shorthand else 'EXPLICIT')


def probe(url, timeout):
    result = dict(url=url)
    try:
        with urlopen(Request(url, headers={'User-Agent': 'Mozilla/5.0 (compatible; V2-Citation-Audit/1.0)',
                                           'Range': 'bytes=0-4095'}), timeout=timeout) as response:
            content_type = response.headers.get_content_type()
            prefix = response.read(4)
            pdf = prefix == b'%PDF'
            expects_pdf = urlsplit(url).path.lower().endswith('.pdf')
            status = 'UNVERIFIED' if expects_pdf and not pdf else 'HTTP_OK'
            return dict(result, status=status, code=response.status, final_url=response.url,
                        content_type=content_type, pdf_signature=pdf)
    except HTTPError as error:
        with error:
            status = 'HTTP_NOT_FOUND' if error.code in {404, 410} else 'UNVERIFIED'
            return dict(result, status=status, code=error.code, final_url=error.url, detail=str(error.reason))
    except (URLError, TimeoutError, OSError, ValueError) as error:
        return dict(result, status='UNVERIFIED', detail=str(error))


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo-main', type=Path, default=Path('E:/PROJECTS/ong_nghe_dien_tu'))
    parser.add_argument('--revision', default='HEAD')
    parser.add_argument('--provenance', type=Path, action='append', default=[])
    parser.add_argument('--timeout', type=float, default=8)
    parser.add_argument('--workers', type=int, default=12)
    args = parser.parse_args()
    if args.timeout <= 0 or args.workers <= 0:
        parser.error('--timeout và --workers phải lớn hơn 0')
    root = args.repo_main.resolve()
    if not (root / 'references').is_dir():
        parser.error('Không tìm thấy references/ trong --repo-main')
    started = datetime.now(timezone.utc)
    revision = git('rev-parse', '--verify', f'{args.revision}^{{commit}}').decode().strip()
    files = git('ls-tree', '-r', '-z', '--name-only', revision, '--', *SCOPE).decode('utf-8').split('\0')
    files = [file for file in files if file and (
        file == FT801_SPECS or
        not file.startswith(('mechanical/', 'reports/handoff/')) or
        (file.startswith('mechanical/') and file.count('/') == 1 and file.endswith('.md')) or
        (file.startswith('reports/handoff/v2_') and file.endswith('.md')))]
    citations, inputs, metadata = [], {}, {}
    skipped = []
    for file in files:
        data = git('show', f'{revision}:{file}')
        inputs[file] = sha256(data).hexdigest()
        suffix = Path(file).suffix.lower()
        if suffix not in TEXT_TYPES | {'.pdf'}:
            skipped.append(file)
        if suffix == '.json' or file in {'docs/design/sourcing/source_audit.md', 'hardware/HANDOFF_V1.md'}:
            metadata[WORKTREE / file] = data
        for site, line in citation_lines(file, data):
            citation = scan(file, site, line)
            if citation:
                citations.append(citation)
    old_hits = old_values(revision)
    missing_metadata = [str(path) for path in args.provenance if not path.is_file()]
    if missing_metadata:
        parser.error(f'Manifest bổ sung không tồn tại: {", ".join(missing_metadata)}')
    index, metadata_hashes, metadata_errors = checksum_index(root, citations, metadata, args.provenance)
    basenames = defaultdict(set)
    for path in (root / 'references').rglob('*'):
        if path.is_file():
            basenames[path.name.casefold()].add(path)
    cache = {}
    local = [dict(file=row['file'], site=row['site'], target=value,
                  **audit_path(row['file'], value, root, index, cache, basenames))
             for row in citations for value in row['paths']]
    pinned_refs = [dict(target=str(path), sources=sorted(index[path]),
                        **audit_path('', str(path), root, index, cache, basenames))
                   for path in sorted(index) if path.is_relative_to(root / 'references')]
    pinned_runs = [dict(target=str(path), sources=sorted(index[path]),
                        **audit_path('', str(path), root, index, cache, basenames))
                   for path in sorted(index) if path.is_relative_to(root / 'runs') and path.name == 'manifest.json']
    url_targets = sorted({urldefrag(url)[0] for row in citations for url in row['urls']})
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        online = list(pool.map(lambda url: probe(url, args.timeout), url_targets))
    summary = dict(files=len(files), citations=len(citations), old_hits=len(old_hits),
                   local=dict(Counter(row['status'] for row in local)),
                   pinned_refs=dict(Counter(row['status'] for row in pinned_refs)),
                   pinned_runs=dict(Counter(row['status'] for row in pinned_runs)),
                   urls=dict(Counter(row['status'] for row in online)))
    outputs = {'citations.json': citations, 'local.json': local, 'http.json': online,
               'old_values.json': old_hits, 'pinned_refs.json': pinned_refs,
               'pinned_runs.json': pinned_runs, 'summary.json': summary}
    run = root / 'runs' / f'{started:%Y%m%dT%H%M%SZ}_V2-W5A_citations'
    run.mkdir(parents=True)
    for name, data in outputs.items():
        write_json(run / name, data)
    write_json(run / 'manifest.json', dict(
        run_id=run.name, test_id='V2-W5A', started_utc=started.isoformat(), revision=revision,
        command=[sys.executable, *sys.argv], evidence_level='TOOL_CHECK',
        tool=dict(python=platform.python_version(), pymupdf=pymupdf.VersionBind,
                  git=git('--version').decode().strip()),
        source_sha256=digest(Path(__file__)), inputs=inputs, provenance_inputs=metadata_hashes,
        provenance_errors=metadata_errors, skipped_binary=skipped,
        parameters=vars(args) | {'repo_main': str(root), 'provenance': list(map(str, args.provenance))},
        outcome='CONDITIONAL', limitations=['HTTP thay đổi theo thời điểm', 'Không OCR ảnh',
            'Vị trí trang/bảng/hình cùng dòng cần đối chiếu nội dung thủ công'],
        outputs={name: digest(run / name) for name in outputs},
    ))
    print(run)
    print(json.dumps(summary, ensure_ascii=False, sort_keys=True))


if __name__ == '__main__':
    main()
