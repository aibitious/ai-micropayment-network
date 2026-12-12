"""Public and synthetic data only. Sends input to the hosted AIBITIOUS 404 API."""
import json
import re
from urllib.request import Request, urlopen

def check(tool, data, *, group='lab'):
    if group not in ('lab','wave2') or not re.fullmatch('[a-z][a-z0-9_]{0,60}',tool):
        raise ValueError('Invalid tool or group')
    req=Request(f'https://aibitious.com/404/v1/{group}/{tool}?src=python',
                data=json.dumps(data,allow_nan=False).encode(),
                headers={'Content-Type':'application/json'})
    with urlopen(req,timeout=15) as result:
        return json.load(result)

def robots(rules, paths, agent='*'):
    return check('robots_check',dict(robots_txt=rules, paths=paths, agent=agent))
