"""Capture structured native results after running the five presets locally."""
import json,subprocess
from pathlib import Path
out=Path('results/e3_1/logs')
for name in ('windows-release','windows-debug','linux-release','linux-debug','linux-sanitize'):
    path=Path('build')/name/'Testing/Temporary/LastTest.log'
    text=path.read_text(encoding='utf8',errors='replace')
    assert text.count('Test Passed.')==7
    assert 'runtime error:' not in text and 'ERROR: AddressSanitizer' not in text
    docs=[json.loads(line) for line in text.splitlines() if line.startswith('{')]
    assert len(docs)==7
    (out/(name+'.json')).write_bytes((json.dumps(docs,indent=2)+'\n').encode())
