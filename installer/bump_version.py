"""Update application version strings; commit the result before a release build."""
from pathlib import Path
import re
import sys
root=Path(__file__).resolve().parents[1]
if len(sys.argv)!=2 or not re.fullmatch(r'\d+\.\d+\.\d+',sys.argv[1]):
    raise SystemExit('Usage: python installer/bump_version.py 1.0.1')
old=(root/'VERSION').read_text().strip(); new=sys.argv[1]
files=[root/'app/server.py',root/'app/web/index.html',root/'installer/FEE.iss',root/'Launch_FEE6.bat',root/'README.md',root/'README_FIRST.txt',root/'PUBLISH_TO_GITHUB.md',root/'RELEASE_NOTES.md',root/'docs/index.md',*list((root/'app/web').glob('*.js')),*list((root/'tests').glob('*.py'))]
for path in files:
    if path.name=='plotly.min.js' or not path.exists():continue
    raw=path.read_bytes(); updated=raw.replace(old.encode(),new.encode())
    if raw!=updated:path.write_bytes(updated)
(root/'VERSION').write_text(new+'\n')
print(f'Updated {old} to {new}. Review the diff and revise RELEASE_NOTES.md before publishing.')
