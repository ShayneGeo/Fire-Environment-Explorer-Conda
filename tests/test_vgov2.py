"""Offline tests for exact routes and FEMS CSV contracts, with mock downloads."""
import contextlib
from datetime import date
import importlib.util
import json
from pathlib import Path
import socket
import tempfile
import threading
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen
import os

BASE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("vgov2_server", BASE / "app" / "server.py")
server = importlib.util.module_from_spec(spec)
spec.loader.exec_module(server)


class ServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.state = Path(cls.folder.name) / "state.json"
        cls.cache = Path(cls.folder.name) / "cache"
        cls.state_patch = patch.object(server, "STATE_PATH", cls.state)
        cls.cache_patch = patch.object(server, "CACHE_ROOT", cls.cache)
        cls.state_patch.start()
        cls.cache_patch.start()
        server.ensure_workspace()
        cls.http = server.LocalServer(("127.0.0.1", 0), server.Handler)
        cls.thread = threading.Thread(target=cls.http.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = f"http://127.0.0.1:{cls.http.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.http.shutdown()
        cls.http.server_close()
        cls.thread.join(timeout=3)
        cls.state_patch.stop()
        cls.cache_patch.stop()
        cls.folder.cleanup()

    def fetch(self, path):
        with urlopen(self.url + path, timeout=5) as response:
            return response.status, response.read(), response.headers.get("Content-Type")

    def test_health_and_selftest(self):
        s, d, _ = self.fetch("/api/health")
        self.assertEqual(s, 200)
        health = json.loads(d)
        self.assertEqual(health["version"], "1.0.0")
        self.assertTrue(health["ok"])
        _, d, _ = self.fetch("/api/selftest")
        self.assertEqual(json.loads(d)["station"], "20503")
        self.assertTrue(json.loads(d)["accepted"])

    def test_static_interface_and_catalog(self):
        for route in ("/", "/app.css", "/app.js", "/vgov3_base.js", "/fee6.js", "/nifc.js", "/mini-map.js", "/plotly.min.js", "/api/stations"):
            code, body, mime = self.fetch(route)
            self.assertEqual(code, 200, route)
            self.assertGreater(len(body), 100, route)
        _, body, _ = self.fetch("/app.js")
        self.assertIn(b"1.0.0", body)
        self.assertIn(b"/api/data", body)

    def test_state_roundtrip(self):
        _, data, _ = self.fetch("/api/state")
        self.assertEqual(json.loads(data)["incidents"], [])
        state = {"incidents": [{"id": "abc", "name": "Canyon fire", "acres": [{"day": "2024-01-01", "acres": 4}]}], "activeId": "abc"}
        body = json.dumps(state).encode()
        request = Request(self.url + "/api/state", body, {"Content-Type": "application/json"}, method="POST")
        with urlopen(request, timeout=5) as response:
            self.assertTrue(json.loads(response.read())["saved"])
        _, raw, _ = self.fetch("/api/state")
        self.assertEqual(json.loads(raw), state)
        self.assertEqual(json.loads(self.state.read_text()), state)

    def test_invalid_state_is_rejected(self):
        request = Request(self.url + "/api/state", b'{}', {"Content-Type": "application/json"}, method="POST")
        with self.assertRaises(HTTPError) as err:
            urlopen(request, timeout=5)
        self.assertEqual(err.exception.code, 400)
        self.assertFalse(self.state.exists(), "Invalid payload must not create a state file")

    def test_fems_csv_route_with_mocked_external_data(self):
        # Complete HTTP route integration, without relying on a live FEMS server.
        csv_path = Path(self.folder.name) / "fems_sample.csv"
        csv_path.write_text("StationName,ERC,BI\n20503,22,44\n", encoding="utf-8")
        with patch.object(server, "download_fems", return_value=csv_path) as fetch:
            status, body, content_type = self.fetch(
                "/api/data?kind=nfdr&stations=20503&fuel=Z&date=2024-06-01"
            )
        self.assertEqual(status, 200)
        self.assertIn("text/csv", content_type)
        self.assertIn(b"StationName,ERC,BI", body)
        fetch.assert_called_once_with("nfdr", "20503", "Z", "2024-06-01")

    def test_hourly_compact_http_route_and_cache(self):
        historical = Path(self.folder.name) / 'historical.csv'
        historical.write_text('StationId,StationName,ObservationTime,NFDRType,fuelModelType,ERC,BI\n'
                              '20503,Unknown,2024-07-01T13:00:00Z,O,Z,60,50\n'
                              '20503,Unknown,2024-07-01T14:00:00Z,O,Z,61,51\n', encoding='utf-8')
        with patch.object(server, 'download_fems', return_value=historical) as get:
            code, content, mime = self.fetch('/api/hourly-compact?stations=20503&fuel=Z&date=2024-01-01')
            self.assertEqual(code, 200)
            self.assertIn('json', mime)
            doc = json.loads(content)
            self.assertEqual(doc['counts']['completeGroups'], 2)
            self.assertEqual(doc['hours'][0][:2], ['2024-07-01T13:00', 60.0])
            code2, content2, _ = self.fetch('/api/hourly-compact?stations=20503&fuel=Z&date=2024-01-01')
            self.assertEqual(content, content2)
        self.assertEqual(get.call_count, 2) # local compact avoids parsing on second request

    def test_download_progress_http_route(self):
        with server.PROGRESS_LOCK:
            server.PROGRESS[server.job_key('hourly_por','Z',['20503'],'2024-01-01')] = {
                'total':31,'completed':19,'cached':14,'downloaded':5, 'phase':'Downloading'}
        code, raw, _ = self.fetch('/api/progress?kind=hourly_por&stations=20503&fuel=Z&date=2024-01-01')
        self.assertEqual(code,200)
        self.assertEqual(json.loads(raw)['progress']['completed'],19)

    def test_cross_origin_state_write_is_rejected(self):
        request = Request(self.url + "/api/state", b'{"incidents":[]}',
                          {"Content-Type": "application/json", "Origin": "https://other.site"},
                          method="POST")
        with self.assertRaises(HTTPError) as err:
            urlopen(request, timeout=5)
        self.assertEqual(err.exception.code, 403)

    def test_unexpected_route_is_404(self):
        with self.assertRaises(HTTPError) as err:
            self.fetch("/../../server.py")
        self.assertEqual(err.exception.code, 404)

    def test_rejects_invalid_fems_arguments_before_network(self):
        for query in ("kind=nfdr&stations=abc&fuel=Z&date=2024-06-01",
                      "kind=weather&stations=20503&fuel=X&date=2024-02-30",
                      "kind=hourly&stations=20503&fuel=Q&date=2024-06-01"):
            with self.assertRaises(HTTPError) as err:
                self.fetch("/api/data?" + query)
            self.assertEqual(err.exception.code, 502)


class CsvContractTests(unittest.TestCase):
    def test_station_validation(self):
        self.assertEqual(server.station_ids("20503,20503,1234"), ["1234", "20503"])
        for bad in ("", "1", "12345678", "20;503", ",".join(str(1000+i) for i in range(11))):
            with self.assertRaises(ValueError):
                server.station_ids(bad)

    def test_date_validation(self):
        self.assertEqual(server.query_date("2024-01-30", date(2026, 11, 19)).year, 2024)
        for bad in ("2024-02-30", "2024-13-01", "1980-01-01", "2027-01-01"):
            with self.assertRaises(ValueError):
                server.query_date(bad, date(2026, 11, 19))

    def test_fetch_url_contract_and_cache(self):
        with tempfile.TemporaryDirectory() as d:
            cache = Path(d) / "cache"
            seen = []
            def fake_download(url, dest, kind, context, **kw):
                seen.append(url)
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text("StationName,ERC\n20503,25\n", encoding="utf-8")
                return dest
            with patch.object(server, "CACHE_ROOT", cache), patch.object(server, "download_csv", side_effect=fake_download):
                path = server.download_fems("nfdr", "20503", "Z", "2006-01-30", today=date(2026, 11, 19))
                self.assertTrue(path.is_file())
                self.assertIn("StationName,ERC", path.read_text())
                self.assertIn("download-nfdr-daily-summary", seen[0])
                self.assertIn("stationIds=20503", seen[0])
                initial_count = len(seen)
                path2 = server.download_fems("nfdr", "20503", "Z", "2006-01-30", today=date(2026, 11, 19))
                self.assertEqual(path2, path)
                self.assertEqual(len(seen), initial_count, "Cached result should not trigger downloads")
                hourly = server.download_fems("hourly", "20503", "Z", "2026-11-19", today=date(2026, 11, 19))
                self.assertTrue(hourly.is_file())
                self.assertTrue(any("download-nfdr?" in u and "dataset=observation" in u and "startDate=" in u for u in seen))

    def test_historical_monthly_wind_contract(self):
        from urllib.parse import urlparse, parse_qs
        with tempfile.TemporaryDirectory() as folder:
            calls = []
            def fake_download(url, dest, kind, context, **kwargs):
                calls.append(url)
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text("StationName,ObservationTime,WindSpeed,WindDirection\n"
                                "Test,2026-09-01T01:00:00Z,12,270\n", encoding="utf-8")
                return dest
            with patch.object(server, "CACHE_ROOT", Path(folder) / "cache"), \
                 patch.object(server, "download_csv", side_effect=fake_download):
                output = server.download_fems("wind", "20503", "Z", "2026-09-12",
                                              today=date(2026, 11, 19))
                self.assertTrue(output.exists())
                self.assertEqual(len(output.read_text().splitlines()), 4)
                self.assertEqual(len(calls), 3, "September should use three ≤12-day requests")
                for url in calls:
                    parsed = urlparse(url)
                    args = parse_qs(parsed.query)
                    self.assertTrue(parsed.path.endswith("/download-weather"))
                    self.assertEqual(args["dataIncrement"], ["hourly"])
                    self.assertEqual(args["dataset"], ["observation"])
                    self.assertEqual(args["stationIds"], ["20503"])
                self.assertEqual(parse_qs(urlparse(calls[0]).query)["startDate"], ["2026-09-01T00:00:00Z"])
                second = server.download_fems("wind", "20503", "Z", "2026-09-12",
                                              today=date(2026, 11, 19))
                self.assertEqual(second, output)
                self.assertEqual(len(calls), 3, "Cached monthly wind should not be downloaded again")

    def test_weather_history_uses_full_reference_period(self):
        with tempfile.TemporaryDirectory() as folder:
            calls = []
            def fake_download(url, dest, kind, context, **kwargs):
                calls.append(url)
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text("StationName,Date,Precipitation24hr(in)\n"
                                "Test,2020-01-01,0.1\n", encoding="utf-8")
                return dest
            with patch.object(server, "CACHE_ROOT", Path(folder) / "cache"), \
                 patch.object(server, "download_csv", side_effect=fake_download):
                path = server.download_fems("weather", "20503", "Z", "2024-01-02",
                                            today=date(2026, 11, 19))
                self.assertTrue(path.exists())
                self.assertEqual(len(calls), 20)
                self.assertIn("startDate=2005-01-01", calls[0])
                self.assertIn("endDate=2024-01-02", calls[-1])

    def test_validate_rejects_html_or_empty_csv(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "bad.csv"
            p.write_text("<html><body>login required</body></html>")
            with self.assertRaises(RuntimeError):
                server.validate_csv(p, "nfdr", "test")
            p.write_text("StationName,ERC\n20503,40\n")
            server.validate_csv(p, "nfdr", "test")


if __name__ == "__main__":
    unittest.main(verbosity=2)
