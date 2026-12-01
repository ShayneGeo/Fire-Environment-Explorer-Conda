"""VGOV3.2 regression tests for concurrency, browser payloads and cached reference."""
import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from datetime import date
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import parse_qs,urlparse
import json
import threading
import time
import sys
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('vgov32_server',ROOT/'app/server.py')
server=importlib.util.module_from_spec(spec);spec.loader.exec_module(server)
from hourly_reference import compact_hourly

class FastRequests(TestCase):
 def test_parallel_chunks_bounded_and_ordered(self):
  with TemporaryDirectory() as tmp:
   maximum=[0];active=[0];lock=threading.Lock()
   def fake(url,path,kind,context,**kwargs):
    with lock:
     active[0]+=1;maximum[0]=max(maximum[0],active[0])
    time.sleep(.025)
    Path(path).write_text('StationName,ERC\nTest,40\n')
    with lock:active[0]-=1
    return Path(path)
   tasks=[(Path(tmp)/f'{i}.csv',f'https://example.invalid/{i}',str(i),24) for i in range(9)]
   with patch.object(server,'download_csv',side_effect=fake):
    ordered=server.run_parallel_chunks(tasks,'hourly_por','test_parallel')
   self.assertEqual([p.name for p in ordered],[f'{i}.csv' for i in range(9)])
   self.assertGreater(maximum[0],1)
   self.assertLessEqual(maximum[0],4)
   self.assertEqual(server.PROGRESS['test_parallel']['completed'],9)
   with patch.object(server,'download_csv',side_effect=AssertionError('should be cached')):
    ordered2=server.run_parallel_chunks(tasks,'hourly_por','test_parallel2')
   self.assertEqual(len(ordered2),9)
   self.assertEqual(server.PROGRESS['test_parallel2']['cached'],9)
 def test_compact_requires_all_stations_and_nonforecast(self):
  rows='StationId,StationName,ObservationTime,NFDRType,FuelModelType,ERC,BI\n'
  rows+='20503,Alpha,2024-01-01T00:00:00Z,O,Z,60,45\n'
  rows+='20504,Beta,2024-01-01T00:00:00Z,O,Z,80,65\n'
  rows+='20503,Alpha,2024-01-01T01:00:00Z,O,Z,61,47\n'
  rows+='20504,Beta,2024-01-01T01:00:00Z,F,Z,81,67\n'
  rows+='20503,Alpha,2024-01-01T02:00:00Z,O,W,61,47\n'
  rows+='20504,Beta,2024-01-01T02:00:00Z,O,Z,81,67\n'
  rows+='20503,Alpha,2025-01-01T00:00:00Z,O,Z,62,48\n'
  rows+='20504,Beta,2025-01-01T00:00:00Z,O,Z,82,68\n'
  with TemporaryDirectory() as tmp:
   csvfile=Path(tmp)/'data.csv';csvfile.write_text(rows)
   stations=Path(tmp)/'stations.json';stations.write_text('[]')
   data=compact_hourly(csvfile,['20503','20504'],'Z',stations,calendar_year=2024)
  self.assertEqual(data['hours'],[['2024-01-01T00:00',70.0,55.0]])
  self.assertEqual(data['calendarYear'],2024)
  self.assertEqual(data['counts']['outsideYear'],2)
  self.assertEqual(data['counts']['completeGroups'],1)
  self.assertEqual(data['counts']['incompleteGroups'],2)
  self.assertEqual(data['counts']['forecast'],1)
  self.assertEqual(data['counts']['otherFuel'],1)
 def test_browser_and_server_version(self):
  index=(ROOT/'app/web/index.html').read_text(encoding='utf-8')
  js=(ROOT/'app/web/vgov32.js').read_text(encoding='utf-8')
  self.assertIn('src="/vgov32.js?version=1.0.0"',index)
  self.assertIn('APP_VERSION = "1.0.0"',(ROOT/'app/server.py').read_text(encoding='utf-8'))
  self.assertIn('vg32BackgroundReference',js)
  self.assertIn('vg32FetchCompact',js)
  self.assertIn('run_parallel_chunks',(ROOT/'app/server.py').read_text(encoding='utf-8'))
  self.assertIn('Launch_FEE6.bat',(ROOT/'Start.bat').read_text(encoding='utf-8'))
