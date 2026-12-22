"""Export from the static Soho 1854 source tree without evaluating scripts."""
import datetime, json, pathlib, sys
folder=pathlib.Path(sys.argv[1])
def read(name, prefix):
    return json.JSONDecoder().raw_decode((folder/name).read_text().split(prefix,1)[1])[0]
data=read('snow.js','const snow=')
for name in ['parks','work']: data.pop(name)
data['fronts']=read('fronts.js','const fronts=')
data['graph']=read('access.js','const streetGraph=')
data['points']=read('access.js','projected=')
data['daily']=[dict(date=str(datetime.date(1854,8,19)+datetime.timedelta(days=i)),deaths=n)
               for i,n in enumerate(read('index.html','const mortality='))]
assert sorted(j for x,y,a,ids in data['fronts'] for j in ids)==list(range(len(data['marks'])))
pathlib.Path('broad_street_mcp/snapshot.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
