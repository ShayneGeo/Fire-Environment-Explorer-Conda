import io
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from urllib.error import HTTPError
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'app'))
import updates

class UpdateTests(TestCase):
    def setUp(self):
        updates._cache.clear()
    def test_unconfigured_does_not_contact_network(self):
        with TemporaryDirectory() as d, patch.object(updates,'urlopen',side_effect=AssertionError('no network')):
            self.assertEqual(updates.check(Path(d)/'missing.json','1.0.0')['status'],'unconfigured')
    def test_stable_release_numeric_comparison_and_cache(self):
        with TemporaryDirectory() as d:
            cfg=Path(d)/'release.json';cfg.write_text(json.dumps({'repository':'owner/FEE'}))
            with patch.object(updates,'urlopen',return_value=io.BytesIO(b'{"tag_name":"v1.10.0","draft":false,"prerelease":false}')) as fetch:
                self.assertEqual(updates.check(cfg,'1.9.0')['status'],'available')
                self.assertEqual(updates.check(cfg,'1.9.0')['url'],'https://github.com/owner/FEE/releases')
                self.assertEqual(fetch.call_count,1)
    def test_private_repository_fails_gracefully(self):
        with TemporaryDirectory() as d:
            cfg=Path(d)/'release.json';cfg.write_text(json.dumps({'repository':'owner/FEE'}))
            with patch.object(updates,'urlopen',side_effect=HTTPError('https://api.github.com',404,'Not Found',{},None)):
                self.assertEqual(updates.check(cfg,'1.0.0')['status'],'unavailable')
