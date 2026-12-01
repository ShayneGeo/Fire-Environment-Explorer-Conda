"""Read-only GitHub release checks. Never downloads or executes code."""
import json
import re
import time
import threading
from urllib.request import Request, urlopen
from urllib.error import HTTPError

REPO = re.compile(r'[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_.-]+\Z')
VERSION = re.compile(r'v?(\d+)\.(\d+)\.(\d+)\Z')
_lock = threading.Lock()
_cache = {}

def version_tuple(value):
    match = VERSION.fullmatch(str(value))
    return tuple(map(int, match.groups())) if match else None

def check(config, installed):
    try:
        repo = json.loads(config.read_text(encoding='utf-8')).get('repository', '')
    except (OSError, ValueError, AttributeError):
        repo = ''
    base = {'installed': installed}
    if not isinstance(repo, str) or not REPO.fullmatch(repo):
        return {**base, 'status': 'unconfigured', 'message': 'No GitHub release repository is configured in this source build.'}
    page = f'https://github.com/{repo}/releases'
    base['url'] = page
    key = (repo, installed)
    with _lock:
        cached = _cache.get(key)
        if cached and time.monotonic() - cached[0] < 900:
            return cached[1]
        try:
            request = Request(f'https://api.github.com/repos/{repo}/releases/latest', headers={'Accept':'application/vnd.github+json','User-Agent':'FireEnvironmentExplorer/'+installed})
            with urlopen(request, timeout=8) as response:
                release = json.loads(response.read(1_000_001))
            latest = release.get('tag_name', '')
            v, current = version_tuple(latest), version_tuple(installed)
            if not v or not current or release.get('draft') or release.get('prerelease'):
                result = {**base,'status':'unavailable','message':'No comparable stable release was found.'}
            else:
                newer = v > current
                result = {**base,'status':'available' if newer else 'current','latest':latest,'message':f'{latest} is available.' if newer else 'You are up to date.'}
        except HTTPError as exc:
            result = {**base,'status':'unavailable','message':'No accessible public stable release. Private repositories require signing in on GitHub.' if exc.code == 404 else f'GitHub returned HTTP {exc.code}; try again later.'}
        except (OSError, ValueError, AttributeError):
            result = {**base,'status':'unavailable','message':'Could not contact GitHub. The application still works normally.'}
        _cache[key] = (time.monotonic(), result)
        return result
