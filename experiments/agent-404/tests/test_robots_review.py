import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / 'examples' / 'robots-review'


class RobotsReviewTests(unittest.TestCase):
    def invoke(self, *args, status=0):
        proc = subprocess.run([sys.executable, '-I', '-B', str(ROOT / 'robots_review.py'), *args],
                              capture_output=True, text=True, timeout=10)
        self.assertEqual(proc.returncode, status, proc.stderr)
        if status == 1:
            self.assertEqual(proc.stdout, '')
            self.assertIn('error', json.loads(proc.stderr))
            return
        return json.loads(proc.stdout)

    def test_receipt_and_release_decision(self):
        r = self.invoke('--demo')
        self.assertEqual((r['checked'], r['newly_blocked'], r['reopened']), (4, 1, 1))
        self.assertEqual(r['changes'][0]['line'], 2)
        self.assertFalse(r['verified'])
        v = self.invoke('--demo', '--expect', r['receipt_sha256'], '--fail-on-block', status=2)
        self.assertTrue(v['verified'] and v['demo'])
        self.assertEqual(v['decision'], 'REVIEW_BLOCKS')
        self.invoke('--demo', '--expect', r['receipt_sha256'], '--agent', 'OtherBot', status=1)

    def test_changed_bytes_and_new_revision(self):
        with tempfile.TemporaryDirectory() as td:
            for name in ('before.txt', 'after.txt', 'sitemap.xml'):
                (Path(td) / name).write_bytes((DEMO / name).read_bytes())
            r = self.invoke('--folder', td)
            point = Path(td) / 'after.txt'
            point.write_bytes(point.read_bytes() + b'\n# same policy\n')
            self.invoke('--folder', td, '--expect', r['receipt_sha256'], status=1)
            point.write_bytes(b'User-agent: *\nAllow: /\n')
            clean = self.invoke('--folder', td, '--fail-on-block')
            self.assertFalse(clean['demo'])
            self.assertEqual(clean['decision'], 'NO_NEW_BLOCKS')
            self.assertNotEqual(clean['receipt_sha256'], r['receipt_sha256'])

    def test_incomplete_or_unsupported_sitemaps_fail_closed(self):
        with tempfile.TemporaryDirectory() as td:
            for n in ('before.txt', 'after.txt'):
                (Path(td) / n).write_bytes(b'User-agent: *\nAllow: /\n')
            self.invoke('--folder', td, status=1)
            doc = (DEMO / 'sitemap.xml').read_text(encoding='utf-8')
            for invalid in ['<urlset/>', '<sitemapindex/>', '<broken',
                            '<!DOCTYPE urlset><urlset/>', doc.replace('shop.example/', 'other.example/', 1),
                            doc.replace('/products/42', '/products/42?token=abc'),
                            doc.replace('/products/42', '/offers/summer'),
                            '<urlset>' + ''.join(f'<url><loc>https://x.example/{i}</loc></url>'
                                                 for i in range(101)) + '</urlset>']:
                (Path(td) / 'sitemap.xml').write_text(invalid, encoding='utf-8')
                self.invoke('--folder', td, status=1)
