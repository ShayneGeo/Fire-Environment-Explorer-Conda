"""VGOV3 historical hourly downloader and packaging regression tests.
These mock external FEMS downloads. No Internet or agency credentials needed.
"""
from __future__ import annotations
import importlib.util
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from urllib.parse import urlparse,parse_qs

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('vgov3_server', ROOT/'app/server.py')
server=importlib.util.module_from_spec(spec)
spec.loader.exec_module(server)

class HistoricalHourlyTests(TestCase):
 def test_fems_historical_hourly_one_year_and_cache(self):
  with TemporaryDirectory() as tmp:
   with patch.object(server,'CACHE_ROOT',Path(tmp)),patch.object(server,'ensure_workspace',return_value=None):
    calls=[]
    def fake_csv(url,dest,kind,context,**kw):
     query=parse_qs(urlparse(url).query)
     self.assertEqual(kind,'hourly_por')
     self.assertEqual(urlparse(url).path.rsplit('/',1)[-1],'download-nfdr')
     self.assertEqual(query['dataset'],['observation'])
     self.assertEqual(query['dateTimeFormat'],['UTC'])
     self.assertEqual(query['fuelModels'],['Z'])
     self.assertEqual(query['stationIds'],['20503'])
     calls.append(query)
     Path(dest).write_text('StationId,StationName,ObservationTime,NFDRType,fuelModelType,ERC,BI\n20503,Alpha,2007-01-01T01:00:00Z,O,Z,60,35\n')
     return Path(dest)
    with patch.object(server,'download_csv',side_effect=fake_csv):
     result=server.download_fems('hourly_por','20503','Z','2007-01-01',today=date(2026,11,19))
     self.assertEqual(len(calls),31) # each request spans at most 12 days
     self.assertGreater(result.stat().st_size,100)
     self.assertEqual(len(result.read_text().splitlines()),32)
     result2=server.download_fems('hourly_por','20503','Z','2007-01-01',today=date(2026,11,19))
     self.assertEqual(result,result2)
     self.assertEqual(len(calls),31) # repeated runs use local cache
 def test_prevents_current_year_as_historical_por(self):
  with self.assertRaisesRegex(ValueError,'completed prior'):
   server.download_fems('hourly_por','20503','Z','2026-01-01',today=date(2026,11,19))
 def test_handles_fems_authorization_without_fabricated_fallback(self):
  with TemporaryDirectory() as tmp:
   with patch.object(server,'CACHE_ROOT',Path(tmp)),patch.object(server,'ensure_workspace',return_value=None),patch.object(server,'download_csv',side_effect=RuntimeError('FEMS requires authorization (hourly)')):
    with self.assertRaisesRegex(RuntimeError,'authorization'):
     server.download_fems('hourly_por','20503','Z','2007-01-01',today=date(2026,11,19))
 def test_package_includes_all_three_scripts(self):
  text=(ROOT/'app/web/index.html').read_text(encoding='utf-8')
  for f in ('vgov3_base.js','vgov3.js','vgov3_pdf.js'):
   self.assertIn('/'+f,text)
   self.assertTrue((ROOT/'app/web'/f).stat().st_size>100)
  self.assertIn('1.0.0',(ROOT/'app/server.py').read_text(encoding='utf-8'))
