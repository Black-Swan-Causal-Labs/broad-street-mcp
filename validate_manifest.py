import json, sys, tomllib, urllib.request
from pathlib import Path
import jsonschema
m=json.loads(Path('server.json').read_text())
p=tomllib.loads(Path('pyproject.toml').read_text())['project']
schema=json.loads(Path(sys.argv[1]).read_bytes() if len(sys.argv)>1 else urllib.request.urlopen(m['$schema'],timeout=30).read())
jsonschema.validate(m,schema)
assert m['version']==p['version']==m['packages'][0]['version']
assert m['packages'][0]['identifier']==p['name']
assert f"<!-- mcp-name: {m['name']} -->" in Path('README.md').read_text()
print('Manifest, package and README agree.')
