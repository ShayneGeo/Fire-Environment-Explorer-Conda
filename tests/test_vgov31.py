"""Wind rose schema regression checks. Browser rendering tested separately."""
from pathlib import Path
from unittest import TestCase

ROOT=Path(__file__).resolve().parents[1]

class WindRoseRegression(TestCase):
    def test_official_fems_wind_azimuth_header_supported(self):
        js=(ROOT/'app/web/vgov3_base.js').read_text(encoding='utf-8')
        self.assertIn("'WindAzimuth(degrees)'",js)
        self.assertIn('function vg2WindAudit(raw)',js)
        self.assertIn('vg2WindAudit(data)',js)
        self.assertIn('calmNoDirection',js)
    def test_single_and_multi_year_wind_have_diagnostics(self):
        base=(ROOT/'app/web/vgov3_base.js').read_text(encoding='utf-8')
        multi=(ROOT/'app/web/vgov3.js').read_text(encoding='utf-8')
        self.assertIn('vg2WindDiagnostic(audit)',base)
        self.assertIn('vg2WindDiagnostic(qa)',multi)
        self.assertIn("rows.push(...audit.values)",multi)
    def test_launcher_points_to_real_script(self):
        startup=(ROOT/'Start.bat').read_text(encoding='utf-8')
        self.assertIn('Launch_FEE6.bat',startup)
        self.assertTrue((ROOT/'Launch_FEE6.bat').is_file())
        test=(ROOT/'Test_FEMS_Connection.bat').read_text(encoding='utf-8')
        self.assertIn('Launch_FEE6.bat',test)
    def test_frontend_backend_version_match(self):
        app=(ROOT/'app/web/app.js').read_text(encoding='utf-8')
        server=(ROOT/'app/server.py').read_text(encoding='utf-8')
        self.assertIn('APP_VERSION = "1.0.0"',server)
        self.assertNotIn("health.version!=='VGOV3'",app)
        self.assertIn("health.version!=='1.0.0'",app)
