"""Offline 1.0.0 regression tests: dated hourly observations and POR reuse."""
import importlib.util
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from urllib.parse import urlparse, parse_qs

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('vgov321_hotfix_server', ROOT/'app/server.py')
server = importlib.util.module_from_spec(spec)
spec.loader.exec_module(server)
from hourly_reference import csv_hourly_date


class HistoricalSelectedDate(TestCase):
    def test_historical_date_reuses_real_cached_por(self):
        with TemporaryDirectory() as tmp:
            cache = Path(tmp)
            yearfile = cache/'hourly_por_Z_20503_2024.csv'
            yearfile.write_text(
                'StationId,StationName,ObservationTime,NFDRType,FuelModelType,ERC,BI\n'
                '20503,Test,2024-06-09T15:00:00Z,O,Z,70,35\n'
                '20503,Test,2024-06-10T16:00:00Z,O,Z,71,40\n'
                '20503,Test,2024-06-18T16:00:00Z,O,Z,72,45\n', encoding='utf-8')
            with patch.object(server,'CACHE_ROOT',cache), \
                 patch.object(server,'ensure_workspace',return_value=None), \
                 patch.object(server,'download_csv',side_effect=AssertionError('cached POR must avoid network')):
                output = server.download_fems('hourly','20503','Z','2024-06-11',today=date(2026,11,19))
                lines = output.read_text().splitlines()
                self.assertEqual(len(lines),3)
                self.assertIn('2024-06-09',lines[1])
                self.assertIn('2024-06-10',lines[2])
                self.assertNotIn('2024-06-18',output.read_text())
                progress=server.PROGRESS['hourly_Z_20503_2024-06-11']
                self.assertIn('reused historical',progress['phase'])
    def test_historical_date_fetches_observations_if_not_in_cache(self):
        with TemporaryDirectory() as tmp:
            cache=Path(tmp)
            calls=[]
            def fake_csv(url, target, kind, context, **kwargs):
                calls.append(parse_qs(urlparse(url).query))
                Path(target).write_text('StationId,ObservationTime,NFDRType,FuelModelType,ERC,BI\n'
                                        '20503,2026-06-26T19:00:00Z,O,Z,74,41\n', encoding='utf-8')
                return Path(target)
            with patch.object(server,'CACHE_ROOT',cache), \
                 patch.object(server,'ensure_workspace',return_value=None), \
                 patch.object(server,'download_csv',side_effect=fake_csv):
                path=server.download_fems('hourly','20503','Z','2026-06-27',today=date(2026,11,19))
                self.assertEqual(len(calls),1)
                query=calls[0]
                self.assertEqual(query['dataset'],['observation'])
                self.assertEqual(query['startDate'],['2026-06-22T00:00:00Z'])
                self.assertEqual(query['endDate'],['2026-06-29T23:59:59Z'])
                self.assertIn('2026-06-26',path.read_text())
                self.assertEqual(server.download_fems('hourly','20503','Z','2026-06-27',today=date(2026,11,19)),path)
                self.assertEqual(len(calls),1)
    def test_historical_date_formats(self):
        self.assertEqual(str(csv_hourly_date({'ObservationTime': '2024-06-10T01:00:00Z'})),'2024-06-10')
        self.assertEqual(str(csv_hourly_date({'Observation Time': '06/10/2024 01:00:00'})),'2024-06-10')
        self.assertEqual(str(csv_hourly_date({'DateTime': '2024-06-10 01:00:00'})),'2024-06-10')
        self.assertIsNone(csv_hourly_date({'ObservationTime': 'bad-date'}))
    def test_version_checks_and_complete_handoff_files(self):
        text=(ROOT/'app/web/vgov32.js').read_text(encoding='utf-8')
        self.assertIn("health.version!=='1.0.0'",text)
        self.assertIn('const loadHourly=true;',text)
        for name in ['Start.bat','Launch_FEE6.bat','app/launcher.py','app/updates.py','app/release.json','installer/build_conda.py','.github/workflows/build-conda.yml','Test_FEMS_Connection.bat',
                     'app/server.py','app/hourly_reference.py','app/web/app.js',
                     'app/web/vgov32.js','app/web/plotly.min.js','app/data/stations.json']:
            self.assertTrue((ROOT/name).is_file(),name)

    def test_javascript_syntax_if_node_available(self):
        import shutil, subprocess
        node = shutil.which('node')
        if node is None:
            self.skipTest('Node.js is optional on recipient workstations')
        for path in sorted((ROOT/'app/web').glob('*.js')):
            p=subprocess.run([node,'--check',str(path)],capture_output=True,text=True)
            self.assertEqual(p.returncode,0, f'{path.name}: {p.stderr}')
