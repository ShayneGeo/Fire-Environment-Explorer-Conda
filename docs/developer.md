# Developer and release guide

## Architecture

`app/server.py` is the stdlib HTTP server, `app/launcher.py` is the native launcher, `app/web/` contains the browser application and bundled Plotly, and `app/data/` contains the existing station catalog. Internal legacy filenames are retained to avoid breaking load order and regressions. The local port and legacy data directory stay unchanged to preserve compatibility.

## Build a Windows installer

GitHub Actions uses Conda Constructor to bundle the application, Python, Tk and related runtime packages. The workflow runs Python and JavaScript regressions, creates the Windows installer, and checks installation and shortcuts on a Windows runner. Run manually without publish first, then with publish enabled after testing to create a release in this repository. The repo owner/name is injected into the installer at build time. Updates are user-approved downloads from GitHub; anonymous checks require a public stable release.

Maintainers can use `installer/build_conda.py` in a Windows environment with conda-build, conda-index, constructor, conda-standalone and NSIS. End users need none of those tools separately. The original standard installer scripts are retained for reference but its GitHub workflow is not included.

Run offline checks with `python -m unittest discover -s tests -v`, `node tests/test_fee6.js`, `node tests/test_vgov4.js`, and `python installer/check_version.py`. To change version, run `python installer/bump_version.py 1.0.1`, review diffs, and revise release notes.

## Before public release

Confirm institutional ownership and release authority, license, data/catalog usage rights, third-party dependencies and signing. Review GitHub workflow permissions and dependencies. The installer is not signed. Future enterprise hosting requires authentication, isolation, concurrency, security review, and scalable caching; do not expose the local server directly.
