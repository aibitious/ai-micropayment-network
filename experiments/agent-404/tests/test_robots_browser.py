"""Cross-check the actual offline page with the Python checker, no network."""
import json
from pathlib import Path
import shutil
import subprocess
import unittest

from agent404.robots_diff import evaluate

PAGE = Path(__file__).resolve().parents[1] / 'agent404' / 'robots.html'


class BrowserRules(unittest.TestCase):
    def test_self_contained(self):
        html = PAGE.read_text(encoding="utf-8")
        self.assertIn("default-src 'none'", html)
        self.assertNotIn("fetch(", html)
        self.assertNotIn(".innerHTML", html)
        self.assertIn("mode=api", html)

    @unittest.skipUnless(shutil.which("node"), "Node required for JS parity test")
    def test_policy_matrix(self):
        html = PAGE.read_text(encoding="utf-8")
        engine = html.split('<script id="engine">')[1].split('</script>')[0]
        agents = ['Googlebot', 'Bingbot', 'GPTBot', 'OAI-SearchBot', '*']
        rules = [
            '', 'User-agent: *\nDisallow: /',
            'User-agent: *\nDisallow: /pl/\nAllow: /pl/public/',
            'User-agent: *\nDisallow: /*.pdf$\nDisallow: /s?x=*\nAllow: /admin\nDisallow: /admin',
            'User-agent: *\nDisallow: /pl/\nUser-agent: gptbot\nDisallow: /\nUser-agent: GPTBot\nAllow: /pl/',
            '\ufeffUser-agent: Googlebot\r\nUser-agent: Bingbot\r\nDisallow: /x*y*z$\r\nAllow: /xxyyzz$\r\nDisallow: /%7e',
            'User-agent: *\nDisallow: /żółw\nDisallow: /x%2Fy\nDisallow: \nDisallow: /*a*b*c* # comment',
        ]
        paths = ['/', '/robots.txt', '/pl/', '/pl/public/a', '/xyz', '/xxyyzz',
                 '/x/y', '/x%2fy', '/admin', '/admin/a', '/s?x=2', '/s?X=2', '/a.pdf',
                 '/a.pdf?x', '/~bob', '/żółw', '/%C5%BC%C3%B3%C5%82w/a', '/aabcc', '/pl#frag']
        js = engine + r"""
const assert = require('node:assert/strict');
const t=x=>x;
const [agents,rules,paths]=JSON.parse(require('node:fs').readFileSync(0,'utf8'));
const list=targets(paths.join('\n'),t);
assert.equal(targets('/a\n/a#f\nhttps://example.org/a',t).paths.size,1);
assert.throws(()=>targets('https://one.test/a\nhttps://two.test/b',t));
assert.throws(()=>targets('https://user:pass@example.org/a',t));
assert.throws(()=>targets('<!DOCTYPE xml><urlset/>',t),/DTD/);
assert.throws(()=>targets(Array.from({length:1001},(_,i)=>'/'+i).join('\n'),t));
assert.equal(targets(Array.from({length:1000},(_,i)=>'/'+i).join('\n'),t).paths.size,1000);
assert.throws(()=>parseRules('<html>',t));
assert.deepEqual(parseRules('User-agent: *\nDisallow: private',t).warnings,[2]);
const output=[];
for(const before of rules)for(const after of rules){
  const rows=check(parseRules(before,t),parseRules(after,t),list,agents,t);
  for(const name of agents)for(const row of rows){
    const c=row.cells.find(x=>x.agent===name);
    output.push([c.before.allow,c.before.line,c.after.allow,c.after.line,
      ['blocked','opened'].includes(c.status)?c.status:'unchanged']);
  }
}
process.stdout.write(JSON.stringify(output));
"""
        proc = subprocess.run(['node', '-e', js], text=True, capture_output=True,
                              input=json.dumps([agents, rules, paths]), timeout=15)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        expected = []
        for before in rules:
            for after in rules:
                for agent in agents:
                    for row in evaluate(after, paths, agent, before)['results']:
                        expected.append([row['previously_allowed'], row['previous_line'],
                                         row['allowed'], row['line'], row['change']])
        self.assertEqual(json.loads(proc.stdout), expected)

def test_browser_and_legacy_routes(tmp_path):
    from fastapi.testclient import TestClient
    from agent404.api import create_app
    app = create_app(db_path=str(tmp_path / "robots.sqlite3"), secret="test-secret")
    with TestClient(app) as client:
        response = client.get("/tools/robots_check?lang=pl")
        assert response.status_code == 200
        assert response.text == PAGE.read_text(encoding="utf-8")
        assert 'data-slug="robots_check"' in client.get("/tools/robots_check?mode=api").text
        assert 'data-slug="json_guard"' in client.get("/tools/json_guard").text
