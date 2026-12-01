# Developer/CI build only. End users never run PowerShell or install Python.
param([string]$Repository = $env:GITHUB_REPOSITORY)
$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
$version = (Get-Content VERSION -Raw).Trim()
if ($version -notmatch '^\d+\.\d+\.\d+$') { throw 'VERSION must be major.minor.patch' }
if ($Repository -and $Repository -notmatch '^[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_.-]+$') { throw 'Invalid repository: use owner/repo' }
if (-not $Repository) { $Repository = '' }
$original = Get-Content app/release.json -Raw
try {
    @{ repository = $Repository } | ConvertTo-Json -Compress | Set-Content app/release.json -Encoding ascii
    python -m PyInstaller --noconfirm --clean --onedir --windowed --name FireEnvironmentExplorer --icon app/fee.ico --add-data 'app/web:web' --add-data 'app/data:data' --add-data 'app/release.json:.' --add-data 'app/fee.ico:.' app/launcher.py
    if ($LASTEXITCODE -ne 0) { throw 'PyInstaller build failed' }
    $exe = Join-Path (Get-Location) 'dist/FireEnvironmentExplorer/FireEnvironmentExplorer.exe'
    $smoke = Start-Process -FilePath $exe -ArgumentList '--smoke-test' -Wait -PassThru
    if ($smoke.ExitCode -ne 0) { throw 'Frozen executable smoke test failed' }
    $iscc = Get-Command ISCC.exe -ErrorAction SilentlyContinue
    if ($iscc) { $compiler = $iscc.Source } else { $compiler = "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe" }
    if (-not (Test-Path $compiler)) { throw 'Install Inno Setup 6 on the build machine.' }
    & $compiler "/DMyAppVersion=$version" installer/FEE.iss
    if ($LASTEXITCODE -ne 0) { throw 'Installer compilation failed' }
    $setup = "release/FireEnvironmentExplorer_Setup_$version.exe"
    if (-not (Test-Path $setup)) { throw 'Missing installer output' }
    $hash = (Get-FileHash $setup -Algorithm SHA256).Hash.ToLower()
    "$hash  FireEnvironmentExplorer_Setup_$version.exe" | Set-Content "$setup.sha256" -Encoding ascii
} finally {
    $original | Set-Content app/release.json -Encoding ascii
}
