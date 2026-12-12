import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from agent404.lab import run_lab, LabInputError
from agent404.robots_diff import evaluate
from agent404.store import Store

BASE = 'User-agent: *\nDisallow: /admin/\nDisallow: /offers/'
HEAD = 'User-agent: *\nDisallow: /admin/\nDisallow: /products/\nAllow: /products/public/'
PATHS = ['/', '/products/42', '/products/public/42', '/offers/summer', '/admin/settings']


class RobotsDiff(unittest.TestCase):
    def test_compare(self):
        r = run_lab('robots_check', dict(robots_txt=HEAD, previous_robots_txt=BASE, paths=PATHS))
        self.assertEqual(r['status'], 'issues')
        d = r['details']
        self.assertEqual((d['checked'], d['newly_blocked'], d['newly_allowed']), (5, 1, 1))
        self.assertEqual([x['change'] for x in d['results']],
                         ['unchanged', 'blocked', 'unchanged', 'opened', 'unchanged'])
        self.assertEqual(d['results'][1]['line'], 3)
        self.assertEqual(d['results'][2]['rule'], 'Allow: /products/public/')

    def test_groups_and_priority(self):
        rules = ('\ufeffUser-agent: *\nDisallow: /\nUser-agent: Foo\nUser-agent: Googlebot\n'
                 'Disallow: /a\nUser-agent: googleBOT\nAllow: /a/b # exception\n'
                 'Disallow: /same\nAllow: /same\nDisallow: /a/b/c')
        self.assertEqual([r['allowed'] for r in evaluate(
            rules, ['/', '/a', '/a/b', '/a/b/c', '/same'], 'Googlebot')['results']],
            [True, False, True, False, True])
        self.assertEqual(evaluate(rules, ['/'], 'Other')['blocked'], 1)

    def test_patterns(self):
        rules = 'User-agent: *\nDisallow: /*.pdf$\nDisallow: /p/*/x*$\nDisallow: /a*a$\nDisallow: /z*end'
        paths = ['/x.pdf', '/x.pdf?a=1', '/p/2/x', '/p/3/x3', '/a', '/aa', '/zendnotes']
        self.assertEqual([r['allowed'] for r in evaluate(rules, paths)['results']],
                         [False, True, False, False, True, False, False])

    def test_escaped(self):
        rules = 'User-agent: *\nDisallow: /café\nDisallow: /a%2fb\nDisallow: /x'
        self.assertEqual(evaluate(rules, ['/caf%C3%A9', '/a/b', '/a%2Fb', '/%78', '/X'])['blocked'], 3)

    def test_empty_and_unchanged(self):
        self.assertEqual(evaluate('', ['/'], previous='')['newly_blocked'], 0)
        self.assertEqual(evaluate('User-agent: *\nDisallow: /', ['/robots.txt'])['blocked'], 0)
        self.assertEqual(evaluate(BASE, PATHS, previous=BASE)['newly_allowed'], 0)
        self.assertEqual(evaluate(HEAD, ['/products/x']*100, previous='')['newly_blocked'], 100)

    def test_limits(self):
        for extra in ({'previous_robots_txt': 1}, {'previous_robots_txt':'x'*14001},
                      {'previous_robots_txt':'\n'*501}, {'agent':' '}, {'paths':['x']},
                      {'paths':[]}, {'paths':['/']*101}, {'path':'/', 'paths':['/']}):
            with self.assertRaises(LabInputError):
                run_lab('robots_check', {'robots_txt':BASE, **extra})

    def test_comparison_metrics(self):
        with tempfile.TemporaryDirectory() as tmp:
            s = Store(str(Path(tmp)/'test.db'))
            for internal, compare in [(True,True), (False,False), (False,True)]:
                s.lab_event('robots_check', 'net:test', 'mcp', 'issues', 0, internal, compare=compare)
            self.assertEqual(s.lab_metrics()['robots_comparisons'],
                             [dict(channel='mcp', outcome='issues', calls=1)])
            with s.connection() as db:
                db.execute('DELETE FROM lab_events')
                self.assertEqual(db.execute('SELECT count(*) FROM robots_comparisons').fetchone()[0],0)

    def test_action(self):
        with tempfile.TemporaryDirectory() as tmp:
            def git(*args):
                return subprocess.check_output(['git', *args], cwd=tmp, text=True).strip()
            git('init','-q')
            shas = []
            for rules in [BASE, HEAD]:
                (Path(tmp)/'robots.txt').write_text(rules,encoding='utf-8')
                git('add','robots.txt')
                git('-c','user.name=Test','-c','user.email=test@example.invalid',
                    '-c','commit.gpgsign=false','commit','-qm','fixture')
                shas.append(git('rev-parse','HEAD'))
            env = dict(os.environ, ROBOTS_BASE=shas[0], ROBOTS_HEAD=shas[1], ROBOTS_AGENT='Googlebot',
                       ROBOTS_FILE='robots.txt', ROBOTS_PATHS='\n'.join(PATHS),
                       GITHUB_OUTPUT=str(Path(tmp)/'out'), GITHUB_STEP_SUMMARY=str(Path(tmp)/'summary'))
            for fail in ['false','true']:
                proc = subprocess.run([sys.executable,'-I',str(Path(__file__).resolve().parents[1]/'robots_action.py')],
                                      env=dict(env, ROBOTS_FAIL=fail), cwd=tmp, capture_output=True,text=True)
                self.assertEqual(proc.returncode,int(fail=='true'),proc.stderr)
                self.assertIn('"newly_blocked": 1',proc.stdout)
                self.assertIn('newly_allowed=1',(Path(tmp)/'out').read_text())


if __name__ == '__main__':
    unittest.main()
