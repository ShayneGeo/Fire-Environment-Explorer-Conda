"""Build a self-contained Conda Windows installer from the FEE source.
Run in a Windows Conda build environment containing conda-build and constructor.
Use --prepare-only to inspect the recipe without building.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
NAME = 'fire-environment-explorer'
BOOTSTRAP = '''"""Launch FEE using only its private Conda runtime."""
import os
from pathlib import Path
import sys

prefix = Path(sys.prefix)
lib = prefix / 'Library' / 'bin'
os.environ['PATH'] = os.pathsep.join([str(prefix), str(lib), str(prefix / 'Scripts'), os.environ.get('PATH', '')])
_dll = os.add_dll_directory(str(lib)) if os.name == 'nt' and lib.is_dir() else None
for variable, pattern in [('TCL_LIBRARY', 'tcl[0-9]*'), ('TK_LIBRARY', 'tk[0-9]*')]:
    for directory in sorted((prefix / 'Library' / 'lib').glob(pattern)):
        if directory.is_dir() and (directory / ('init.tcl' if variable == 'TCL_LIBRARY' else 'tk.tcl')).is_file():
            os.environ[variable] = str(directory)
            break
cert = prefix / 'Library' / 'ssl' / 'cacert.pem'
if cert.is_file():
    os.environ.setdefault('SSL_CERT_FILE', str(cert))
if '--smoke-test' in sys.argv:
    import ssl
    import tkinter
    assert tkinter.Tcl().eval('info patchlevel')
    assert ssl.create_default_context()
import launcher
raise SystemExit(launcher.main())
'''


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2) + '\n', encoding='utf-8')


def prepare(root, work, repository):
    version = (root / 'VERSION').read_text().strip()
    if not re.fullmatch(r'\d+\.\d+\.\d+', version):
        raise ValueError('VERSION must be major.minor.patch')
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_.-]+', repository):
        raise ValueError('Repository must be owner/repository')
    payload, recipe, construct, channel = [work / p for p in ('payload', 'recipe', 'construct', 'channel')]
    for path in (payload, recipe, construct, channel):
        path.mkdir(parents=True, exist_ok=False)
    shutil.copytree(root / 'app', payload / 'app', ignore=shutil.ignore_patterns('__pycache__', '*.pyc', '*.pyo', '*.log'))
    shutil.copy2(root / 'THIRD_PARTY_NOTICES.txt', payload / 'app')
    write_json(payload / 'app' / 'release.json', {'repository': repository})
    (payload / 'app' / 'conda_launcher.py').write_text(BOOTSTRAP, encoding='utf-8')
    write_json(payload / 'menu.json', {
        '$schema': 'https://schemas.conda.org/menuinst/menuinst-1-1-0.schema.json',
        'menu_name': 'Fire Environment Explorer (Conda)',
        'menu_items': [{
            'name': 'Fire Environment Explorer (Conda)',
            'description': 'Launch the Fire Environment Explorer local application',
            'command': ['{{ PREFIX }}/pythonw.exe', '{{ PREFIX }}/fee_app/conda_launcher.py'],
            'icon': '{{ PREFIX }}/fee_app/fee.ico',
            'working_dir': '{{ PREFIX }}/fee_app',
            'activate': False, 'terminal': False,
            'platforms': {'win': {'desktop': True}},
        }],
    })
    # JSON is valid YAML; the recipe copies the exact existing app into the prefix.
    write_json(recipe / 'meta.yaml', {
        'package': {'name': NAME, 'version': version},
        'source': {'path': '../payload'},
        'build': {'number': 0, 'string': '0'},
        'requirements': {'run': ['python 3.12.*', 'tk', 'openssl', 'ca-certificates']},
        'about': {'summary': 'Fire Environment Explorer local research application',
                  'license': 'LicenseRef-Pending-Institutional-Approval'},
    })
    (recipe / 'bld.bat').write_text(r'''@echo off
mkdir "%PREFIX%\fee_app" || exit /b 1
xcopy "%SRC_DIR%\app\*" "%PREFIX%\fee_app\" /E /I /Y >nul || exit /b 1
if not exist "%PREFIX%\Menu" mkdir "%PREFIX%\Menu"
copy /Y "%SRC_DIR%\menu.json" "%PREFIX%\Menu\fire-environment-explorer.json" >nul || exit /b 1
''', encoding='ascii')
    # No general-purpose Conda CLI is needed on the end user's machine.
    write_json(construct / 'construct.yaml', {
        'name': 'FireEnvironmentExplorerConda', 'version': version,
        'installer_type': 'exe',
        'installer_filename': f'FireEnvironmentExplorer_Conda_Setup_{version}.exe',
        'channels': [channel.resolve().as_uri(), 'https://conda.anaconda.org/conda-forge'],
        'specs': [f'{NAME}={version}=0', 'python 3.12.*', 'tk', 'openssl', 'ca-certificates', 'menuinst>=2'],
        'menu_packages': [NAME],
        'default_prefix': r'%LOCALAPPDATA%\FireEnvironmentExplorerConda',
        'default_prefix_domain_user': r'%LOCALAPPDATA%\FireEnvironmentExplorerConda',
        'initialize_conda': False, 'register_python': False,
        'register_envs': False, 'check_path_spaces': False,
        'keep_pkgs': False, 'write_condarc': False,
        'welcome_text': 'Install Fire Environment Explorer and its private Conda-based Python runtime. Choose Just Me and keep the shortcuts option enabled.',
    })
    return version, recipe, construct, channel


def run(*args):
    print('Running:', *args, flush=True)
    if args[0] == 'conda':
        # CONDA_EXE points to base on GitHub Actions. Load Conda and its
        # build/index plugins from the Python environment running this script.
        command = [sys.executable, '-m', 'conda', *map(str, args[1:])]
    else:
        exe = shutil.which(args[0], path=str(Path(sys.prefix) / 'Scripts')) or shutil.which(args[0])
        if not exe:
            raise RuntimeError(f'Build command missing: {args[0]}')
        command = [exe, *map(str, args[1:])]
    subprocess.run(command, check=True, cwd=ROOT)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repository', default=os.environ.get('GITHUB_REPOSITORY', 'ShayneGeo/Fire-Environment-Explorer-Conda'))
    p.add_argument('--work-dir', type=Path, default=ROOT / 'build' / 'conda')
    p.add_argument('--output-dir', type=Path, default=ROOT / 'release' / 'conda')
    p.add_argument('--prepare-only', action='store_true')
    args = p.parse_args()
    work = args.work_dir.resolve()
    if work.exists():
        raise SystemExit(f'Work directory already exists: {work}; choose a new directory.')
    version, recipe, construct, channel = prepare(ROOT, work, args.repository)
    if args.prepare_only:
        print('Prepared recipe:', recipe, '\nConstructor specification:', construct)
        return
    if sys.platform != 'win32':
        raise SystemExit('Run the Windows build on a Windows runner.')
    output = args.output_dir.resolve()
    output.mkdir(parents=True, exist_ok=True)
    run('conda', 'build', recipe, '--override-channels', '-c', 'conda-forge', '--output-folder', channel, '--no-anaconda-upload')
    run('conda', 'index', channel)
    run('constructor', '--output-dir', output, construct)
    setup = output / f'FireEnvironmentExplorer_Conda_Setup_{version}.exe'
    if not setup.is_file():
        raise SystemExit(f'Missing installer: {setup}')
    with setup.open('rb') as f:
        digest = hashlib.file_digest(f, 'sha256').hexdigest()
    setup.with_suffix('.exe.sha256').write_text(f'{digest}  {setup.name}\n', encoding='ascii')
    print('Installer:', setup)


if __name__ == '__main__':
    main()
