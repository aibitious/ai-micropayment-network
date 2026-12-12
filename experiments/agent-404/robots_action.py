"""Offline GitHub Action. Read Git blobs only, never execute repository files."""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

# Isolated invocation (-I) excludes the working tree from module lookup.
sys.path.insert(0, str(Path(__file__).resolve().parent / 'agent404'))
from robots_diff import evaluate


def read_blob(commit, name):
    if not re.fullmatch('[a-f0-9]{40}|[a-f0-9]{64}', commit):
        raise ValueError('Specify full base and head commit SHAs')
    if not re.fullmatch(r'[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*', name) or '..' in name.split('/'):
        raise ValueError('Expected a repository-relative robots file path')
    obj = commit + ':' + name
    size = int(subprocess.check_output(['git', 'cat-file', '-s', obj]))
    if size > 56000:
        raise ValueError('robots.txt exceeds the supported size')
    return subprocess.check_output(['git', 'cat-file', 'blob', obj]).decode('utf-8-sig')


def main():
    before, after = [read_blob(os.environ[key], os.environ['ROBOTS_FILE'])
                     for key in ('ROBOTS_BASE', 'ROBOTS_HEAD')]
    paths = [line.strip() for line in os.environ['ROBOTS_PATHS'].splitlines() if line.strip()]
    result = evaluate(after, paths, os.environ['ROBOTS_AGENT'], before)
    counts = {k: result[k] for k in ('checked', 'newly_blocked', 'newly_allowed')}
    print(json.dumps(counts))
    for row in result['results']:
        if row['change'] != 'unchanged':
            print(json.dumps(row, ensure_ascii=True))
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='utf-8') as out:
            for k, v in counts.items():
                print(f'{k}={v}', file=out)
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as out:
            print('### Robots Check\n\n| Checked | Newly blocked | Reopened |\n|---:|---:|---:|', file=out)
            print('| {} | {} | {} |'.format(*counts.values()), file=out)
    return int(bool(result['newly_blocked']) and os.getenv('ROBOTS_FAIL', 'false').lower() == 'true')


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, KeyError, subprocess.CalledProcessError, OSError):
        sys.exit('Cannot compare. Check both file revisions, fetch depth, UTF-8 and input limits.')
