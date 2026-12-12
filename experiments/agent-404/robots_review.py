"""Offline release review for robots.txt and a single-site XML sitemap."""
import argparse
import hashlib
import hmac
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'agent404'))
from robots_diff import evaluate

INPUTS = ('before.txt', 'after.txt', 'sitemap.xml')
DEMO = ROOT / 'examples' / 'robots-review'


def read_input(folder, name, limit):
    point = folder / name
    if point.is_symlink() or not point.is_file():
        raise ValueError(f'Provide a regular file for {name}')
    with point.open('rb') as stream:
        raw = stream.read(limit + 1)
    if len(raw) > limit:
        raise ValueError(f'{name} exceeds {limit} bytes')
    return raw


def sitemap_paths(raw):
    text = raw.decode('utf-8-sig')
    if '\0' in text or re.search(r'<!DOCTYPE|<!ENTITY', text, re.I):
        raise ValueError('Use plain UTF-8 sitemap XML without a DTD')
    root = ET.fromstring(text)
    ns = '{http://www.sitemaps.org/schemas/sitemap/0.9}' if root.tag.startswith('{') else ''
    if root.tag != ns + 'urlset' or not 1 <= len(root) <= 100:
        raise ValueError('Use one urlset with 1 to 100 URLs')
    origins, paths = set(), []
    for item in root:
        locs = item.findall(ns + 'loc')
        if item.tag != ns + 'url' or len(locs) != 1 or len(locs[0]):
            raise ValueError('Each url needs exactly one plain loc')
        value = (locs[0].text or '').strip()
        url = urlsplit(value)
        if (url.scheme not in ('http', 'https') or not url.hostname or
                url.username is not None or any(c in value for c in '?#\\') or
                any(c.isspace() or ord(c) < 32 for c in value)):
            raise ValueError('Use absolute HTTP(S) URLs without credentials, queries or fragments')
        origins.add((url.scheme, url.hostname, url.port))
        paths.append(url.path or '/')
    if len(origins) != 1 or len(paths) != len(set(paths)):
        raise ValueError('Use unique paths on one origin')
    return paths


def review(folder, agent):
    return review_blobs({name: read_input(folder, name, 524288 if name.endswith('.xml') else 56000)
                         for name in INPUTS}, agent)


def review_blobs(blobs, agent):
    if not re.fullmatch(r'[A-Za-z_-]{1,80}|\*', agent):
        raise ValueError('Use a crawler product token or *')
    paths = sitemap_paths(blobs['sitemap.xml'])
    result = evaluate(blobs['after.txt'].decode('utf-8-sig'), paths, agent,
                      blobs['before.txt'].decode('utf-8-sig'))
    record = dict(schema='robots-review/v1', comparison=result,
                  inputs={k: hashlib.sha256(v).hexdigest() for k, v in blobs.items()})
    wire = json.dumps(record, sort_keys=True, separators=(',', ':')).encode()
    return dict(receipt_sha256=hashlib.sha256(wire).hexdigest(),
                decision='REVIEW_BLOCKS' if result['newly_blocked'] else 'NO_NEW_BLOCKS',
                checked=result['checked'], blocked_after=result['blocked'],
                newly_blocked=result['newly_blocked'], reopened=result['newly_allowed'],
                agent=agent, changes=[r for r in result['results'] if r['change'] != 'unchanged'])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--demo', action='store_true', help='Use synthetic examples')
    source.add_argument('--folder', type=Path, help='Directory with ' + ', '.join(INPUTS))
    parser.add_argument('--agent', default='Googlebot')
    parser.add_argument('--expect', help='Original digest supplied separately by the producer')
    parser.add_argument('--fail-on-block', action='store_true')
    args = parser.parse_args(argv)
    try:
        report = review(DEMO if args.demo else args.folder, args.agent)
        if args.expect is not None:
            if not re.fullmatch('[a-f0-9]{64}', args.expect) or not hmac.compare_digest(
                    report['receipt_sha256'], args.expect):
                raise ValueError('Receipt mismatch. Recheck inputs, crawler and reviewer version')
        report.update(verified=args.expect is not None, demo=args.demo)
        print(json.dumps(report, indent=2))
        return 2 if args.fail_on_block and report['newly_blocked'] else 0
    except (ValueError, OSError, ET.ParseError) as exc:
        print(json.dumps(dict(error=str(exc))), file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
