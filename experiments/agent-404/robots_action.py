"""Offline GitHub Action. Read Git blobs only, never execute repository files."""
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

# Isolated invocation (-I) excludes the working tree from module lookup.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from robots_review import review_blobs
from robots_diff import evaluate


def read_blob(commit, name, limit=56000):
    if not re.fullmatch('[a-f0-9]{40}|[a-f0-9]{64}', commit):
        raise ValueError('Specify full base and head commit SHAs')
    if not re.fullmatch(r'[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*', name) or '..' in name.split('/'):
        raise ValueError('Expected a repository-relative robots file path')
    obj = commit + ':' + name
    size = int(subprocess.check_output(['git', 'cat-file', '-s', obj], stderr=subprocess.DEVNULL))
    if size > limit:
        raise ValueError('File exceeds the supported size')
    return subprocess.check_output(['git', 'cat-file', 'blob', obj], stderr=subprocess.DEVNULL)


def main():
    paths = [line.strip() for line in os.getenv('ROBOTS_PATHS', '').splitlines() if line.strip()]
    sitemap = os.getenv('ROBOTS_SITEMAP', '').strip()
    fail = os.getenv('ROBOTS_FAIL', 'false').lower()
    if bool(paths) == bool(sitemap) or fail not in ('true', 'false'):
        raise ValueError('Select one input mode and a boolean failure policy')
    base, head = os.environ['ROBOTS_BASE'], os.environ['ROBOTS_HEAD']
    before, after = [read_blob(sha, os.environ['ROBOTS_FILE']) for sha in (base, head)]
    agent = os.environ['ROBOTS_AGENT']
    if sitemap:
        report = review_blobs({'before.txt': before, 'after.txt': after,
                               'sitemap.xml': read_blob(head, sitemap, 524288)}, agent)
        counts = dict(checked=report['checked'], newly_blocked=report['newly_blocked'],
                      newly_allowed=report['reopened'])
    else:
        result = evaluate(after.decode('utf-8-sig'), paths, agent, before.decode('utf-8-sig'))
        counts = {k: result[k] for k in ('checked', 'newly_blocked', 'newly_allowed')}
    outputs = dict(counts, decision='REVIEW_BLOCKS' if counts['newly_blocked'] else 'NO_NEW_BLOCKS')
    if sitemap:
        outputs['receipt_sha256'] = report['receipt_sha256']
    print(json.dumps(outputs))
    if not sitemap:
        for row in result['results']:
            if row['change'] != 'unchanged':
                print(json.dumps(row, ensure_ascii=True))
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='utf-8') as out:
            for k, v in outputs.items():
                print(f'{k}={v}', file=out)
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as out:
            print('### Robots Check\n\n| Checked | Newly blocked | Reopened |\n|---:|---:|---:|', file=out)
            print('| {} | {} | {} |'.format(*counts.values()), file=out)
            if sitemap:
                print(f'\n**{report["decision"]}** · {agent} · {report["blocked_after"]} blocked after change', file=out)
                print(f'\nBase `{base}` · Head `{head}`', file=out)
                print(f'\nReview SHA-256 `{report["receipt_sha256"]}`', file=out)
                print('\nOnly paths in the proposed sitemap were compared. '
                      '[Reproduce this check locally with Silent Door]'
                      '(https://github.com/aibitious/ai-micropayment-network/blob/2939ebd20ed1cbd9a0fcd5049f0add93fad39e31/experiments/agent-404/VERIFIED-REVIEW.md)', file=out)
    return int(bool(counts['newly_blocked']) and fail == 'true')


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, ET.ParseError, KeyError, subprocess.CalledProcessError, OSError):
        sys.exit('Cannot compare. Check revisions, fetch depth, limits and UTF-8. Choose either paths or one valid sitemap.')
