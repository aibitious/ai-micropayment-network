"""Bounded robots.txt comparison shared by the offline action, REST and MCP.

Simulation for a specified product token, not a crawler or an indexing forecast.
"""
import re
from urllib.parse import quote

_UNRESERVED = frozenset('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-._~')


def _normalize(value):
    def decode(match):
        c = chr(int(match[1], 16))
        return c if c in _UNRESERVED else match[0].upper()

    return re.sub(r'%([0-9a-fA-F]{2})', decode,
                  quote(value, safe="/%?&=:@!$'()*+,;~-._"))


def _rules(text, agent):
    if not isinstance(text, str) or len(text) > 14000 or len(text.splitlines()) > 500:
        raise ValueError('Each robots.txt must be text within 14000 characters and 500 lines')
    groups = []
    names, rules = [], []
    started = False
    for line_no, raw in enumerate(text.lstrip('\ufeff').splitlines(), 1):
        field, sep, value = raw.split('#', 1)[0].partition(':')
        if not sep:
            continue
        key = field.strip().lower()
        value = value.strip()
        if key == 'user-agent' and value:
            if started:
                groups.append((names, rules))
                names, rules, started = [], [], False
            names.append(value.lower())
        elif names and key in ('allow', 'disallow'):
            started = True
            if not value.startswith('/'):
                continue
            pattern = _normalize(value)
            anchored = pattern.endswith('$')
            stem = pattern[:-1] if anchored else pattern.rstrip('*')
            # Literal segments avoid regex backtracking on untrusted patterns.
            parts = re.split(r'\*+', stem)
            priority = len(stem) + int(anchored)
            rules.append((priority, key == 'allow', parts, anchored, line_no, value))
    groups.append((names, rules))
    token = agent.strip().split('/')[0].lower()
    selected = token if any(token in group for group, _ in groups) else '*'
    return sorted((rule for group, rules in groups if selected in group for rule in rules),
                  key=lambda r: (r[0], r[1]), reverse=True)


def _matches(path, parts, anchored):
    if not path.startswith(parts[0]):
        return False
    if len(parts) == 1:
        return not anchored or path == parts[0]
    pos = len(parts[0])
    stop = len(path)
    if anchored:
        if not path.endswith(parts[-1]):
            return False
        stop -= len(parts[-1])
        if stop < pos:
            return False
    for i in range(1, len(parts) - int(anchored)):
        found = path.find(parts[i], pos, stop)
        if found < 0:
            return False
        pos = found + len(parts[i])
    return True


def _decision(rules, path):
    if path == '/robots.txt':
        return True, 'robots.txt', None
    for _, allowed, parts, anchored, line, value in rules:
        if _matches(path, parts, anchored):
            label = 'Allow' if allowed else 'Disallow'
            return allowed, label + ': ' + value[:160], line
    return True, 'Default allow', None


def evaluate(robots_txt, paths, agent='*', previous=None):
    if not isinstance(agent, str) or not agent.strip() or len(agent) > 120:
        raise ValueError('Use one crawler product token, for example Googlebot')
    if not isinstance(paths, list) or not 1 <= len(paths) <= 100:
        raise ValueError('Supply 1 to 100 paths')
    if any(not isinstance(p, str) or not p.startswith('/') or len(p) > 2000
           or any(ord(c) < 32 for c in p) for p in paths):
        raise ValueError('Each path must start with / and be at most 2000 characters')
    new = _rules(robots_txt, agent)
    old = _rules(previous, agent) if previous is not None else None
    rows = []
    for path in paths:
        target = _normalize(path.split('#', 1)[0])
        allowed, rule, line = _decision(new, target)
        row = dict(path=path, allowed=allowed, rule=rule, line=line)
        if old is not None:
            was, prior, prior_line = _decision(old, target)
            change = 'unchanged' if was == allowed else ('opened' if allowed else 'blocked')
            row.update(previously_allowed=was, previous_rule=prior,
                       previous_line=prior_line, change=change)
        rows.append(row)
    result = dict(agent=agent, results=rows, checked=len(rows),
                  blocked=sum(not r['allowed'] for r in rows))
    if old is not None:
        result.update(newly_blocked=sum(r['change'] == 'blocked' for r in rows),
                      newly_allowed=sum(r['change'] == 'opened' for r in rows))
    return result
