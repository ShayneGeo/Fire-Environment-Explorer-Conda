from pathlib import Path
root = Path(__file__).resolve().parents[1]
v = (root / 'VERSION').read_text().strip()
checks = {
    'app/server.py': f'APP_VERSION = "{v}"',
    'app/web/app.js': f"health.version!=='{v}'",
    'app/web/vgov32.js': f"health.version!=='{v}'",
    'app/web/index.html': f'version={v}',
    'app/web/release.js': f'<strong>{v}</strong>',
    'app/web/vgov3_pdf.js': v,
}
for name, expected in checks.items():
    if expected not in (root / name).read_text(encoding='utf-8'):
        raise SystemExit(f'Version mismatch: {name}. Update all version references and tests.')
print('Version checks passed:', v)
