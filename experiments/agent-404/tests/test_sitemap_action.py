"""Exercise the actual Git entry point and cross-check against the offline CLI."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / 'examples' / 'robots-review'


class ActionReview(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self.git('init', '-q')
        self.git('config', 'core.autocrlf', 'false')
        self.base = self.commit('before.txt', b'not a sitemap')
        self.head = self.commit('after.txt', (DEMO / 'sitemap.xml').read_bytes())

    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.repo, text=True).strip()

    def commit(self, source, xml):
        (self.repo / 'robots.txt').write_bytes((DEMO / source).read_bytes())
        (self.repo / 'sitemap.xml').write_bytes(xml)
        self.git('add', 'robots.txt', 'sitemap.xml')
        self.git('-c', 'user.name=Review', '-c', 'user.email=review@example.invalid',
                 '-c', 'commit.gpgsign=false', 'commit', '-qm', 'sample')
        return self.git('rev-parse', 'HEAD')

    def action(self, status, **changes):
        out, summary = self.repo / 'output', self.repo / 'summary'
        out.write_bytes(b'')
        summary.write_bytes(b'')
        env = dict(os.environ, ROBOTS_BASE=self.base, ROBOTS_HEAD=self.head, ROBOTS_AGENT='Googlebot',
                   ROBOTS_FILE='robots.txt', ROBOTS_SITEMAP='sitemap.xml', ROBOTS_PATHS='',
                   ROBOTS_FAIL='false', GITHUB_OUTPUT=str(out), GITHUB_STEP_SUMMARY=str(summary))
        env.update(changes)
        r = subprocess.run([sys.executable, '-I', str(ROOT / 'robots_action.py')], env=env,
                           cwd=self.repo, capture_output=True, text=True)
        self.assertEqual(r.returncode, status, r.stderr)
        body = summary.read_text(encoding='utf-8')
        for marker in ('products/42', 'offers/summer', 'shop.example'):
            self.assertNotIn(marker, r.stdout + r.stderr + body)
        return dict(line.split('=', 1) for line in out.read_text().splitlines()), body

    def test_receipt_matches_cli_even_if_worktree_differs(self):
        (self.repo / 'sitemap.xml').write_bytes(b'<broken')
        (self.repo / 'robots.txt').write_bytes(b'')
        cli = json.loads(subprocess.check_output(
            [sys.executable, '-I', str(ROOT / 'robots_review.py'), '--demo']))
        for fail in (False, True):
            out, summary = self.action(int(fail), ROBOTS_FAIL=str(fail))
            self.assertEqual(out, dict(checked='4', newly_blocked='1', newly_allowed='1',
                                       decision='REVIEW_BLOCKS', receipt_sha256=cli['receipt_sha256']))
            for marker in (self.base, self.head, cli['receipt_sha256'], 'Silent Door'):
                self.assertIn(marker, summary)
        new, _ = self.action(0, ROBOTS_FAIL='true', ROBOTS_BASE=self.head)
        self.assertEqual(new['decision'], 'NO_NEW_BLOCKS')
        self.assertNotEqual(new['receipt_sha256'], cli['receipt_sha256'])

    def test_bad_inputs_never_publish_a_receipt(self):
        for options in [dict(ROBOTS_SITEMAP=''), dict(ROBOTS_PATHS='/'),
                        dict(ROBOTS_SITEMAP='../sitemap.xml'), dict(ROBOTS_FAIL='tru'),
                        dict(ROBOTS_HEAD='HEAD'), dict(ROBOTS_SITEMAP='missing.xml'),
                        dict(ROBOTS_HEAD=self.base)]:
            self.assertEqual(self.action(1, **options), ({}, ''))
        self.head = self.commit('after.txt', b'x' * 524289)
        self.assertEqual(self.action(1), ({}, ''))

    def test_legacy_path_input(self):
        out, _ = self.action(0, ROBOTS_PATHS='/', ROBOTS_SITEMAP='')
        self.assertEqual(out['checked'], '1')
        self.assertNotIn('receipt_sha256', out)
