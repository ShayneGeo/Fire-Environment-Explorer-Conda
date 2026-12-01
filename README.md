# Fire Environment Explorer (FEE)

**Version 1.0.0 | Phase 1 Conda release candidate**

A locally hosted wildfire environment analysis application for exploring FEMS weather and NFDRS observations, historical climatology, wind roses, fire-growth relationships, NIFC perimeters, and satellite imagery. No hosted analysis server or account is required by FEE itself.

## Install (Windows 64-bit)

From this repository's **Releases**, download `FireEnvironmentExplorer_Conda_Setup_1.0.0.exe`. For a private pilot without a published release, download the `FEE-Conda-Windows-Installer` artifact from the completed GitHub Actions build, unzip it, and run the installer. The Conda Constructor installer bundles a private Python runtime and creates desktop and Start menu shortcuts. No Git, Python or Conda installation is needed by end users. Windows or agency policy may block an unsigned executable; do not bypass agency controls.

Open the Fire Environment Explorer (Conda) desktop icon. Your browser opens at `http://127.0.0.1:8766/`. Keep the small launcher window open; close it to stop the app. Internet access is needed for FEMS and live map services. Cached historical data may remain available offline.

## Documentation

[User guide](docs/index.md) · [Technical notes](docs/methods.md) · [Developer and release guide](docs/developer.md) · [Acceptance checklist](docs/acceptance.md) · [GitHub publishing quick start](PUBLISH_TO_GITHUB.md)

## Run from source

With Python 3.10+ and system curl available, run `python app/server.py`. Windows users may also use `Start.bat` as a source-only fallback, or use `python app/launcher.py` for the native GUI (requires Tk). The runtime itself has no external Python package dependencies. Optional Conda build environment: `conda env create -f environment.yml`, then `conda activate fee-build`.

## Updates and data

Settings > Application updates checks public GitHub releases; no code is downloaded or installed automatically. Private pilot builds can use GitHub manually. Existing saved incidents and cache remain under `%LOCALAPPDATA%\FireWeatherExplorer_V1_7` (legacy name retained for compatibility); UI preferences remain in browser local storage. The installer never deletes this workspace. Back it up before upgrades. Local server binds only to loopback. This is not a production multi-user hosted web service.

## Release status and rights

Research pilot, not an official operational forecasting system. Institutional ownership, licensing, public release, third-party service usage, and station catalog redistribution rights require confirmation. No new project license has been assigned; keep the repository private until cleared. See [third-party notices](THIRD_PARTY_NOTICES.txt). No incident data or FEMS caches are shipped.
