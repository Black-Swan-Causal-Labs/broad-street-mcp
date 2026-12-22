"""Read-only Broad Street teaching tools. Coordinates are local map units."""
from functools import lru_cache
from importlib.resources import files
import heapq
import json
import math

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

server = FastMCP("Broad Street 1854")
read = ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=False, idempotentHint=True)
D = json.loads(files(__package__).joinpath("snapshot.json").read_text())
pumps, fronts = D["pumps"], D["fronts"]
front_id = {i: k for k, (_, _, _, ids) in enumerate(fronts, 1) for i in ids}
limits = [
    "Mapped deaths are graphic marks, not all cases. Three replacement positions were inferred in the amended map.",
    "The 616 deaths in the daily series cannot be linked individually to the 578 marks. Replay dates by location are illustrative.",
    "Pump use and population denominators are missing. Proximity is a proxy and cannot establish exposure or risk.",
    "Frontages and street widths are approximate. Crossings are treated as passable. Adam and Eve Court is disconnected.",
    "Local x increases east and y north on the digitized map, with the Broad Street pump at (0,0). Units are illustrative, not GPS."
]

def page(rows, offset, limit):
    if offset < 0 or not 1 <= limit <= 100:
        raise ValueError("Use offset >= 0 and limit 1–100.")
    end = offset + limit
    return dict(total=len(rows), next_offset=end if end < len(rows) else None, rows=rows[offset:end])

@server.tool(annotations=read)
def list_datasets() -> dict:
    """List included snapshot layers, provenance and row counts."""
    return dict(version="0.1.0", spatial_source="cholera 0.10.0", daily_source="HistData Snow.dates",
                layers={k:len(D[k]) for k in ("marks","pumps","roads","daily","fronts")},
                derived=["fronts","routing graph"], coordinates=limits[-1])

@server.tool(annotations=read)
def get_mapped_deaths(offset:int=0, limit:int=50) -> dict:
    """Page through death marks and derived 1-based frontage IDs. No individual dates."""
    return page([dict(mark_id=i+1,x=x,y=y,frontage_id=front_id[i]) for i,(x,y,_) in enumerate(D["marks"])],offset,limit)

@server.tool(annotations=read)
def get_water_pumps() -> dict:
    """List the 13 pumps with one-based IDs and local map coordinates."""
    return dict(rows=[dict(pump_id=i,name=n,x=x,y=y) for i,(x,y,n) in enumerate(pumps,1)])

@server.tool(annotations=read)
def get_street_network(offset:int=0, limit:int=40) -> dict:
    """Page through named road polylines. Each vertex is a local [x,y] pair."""
    return page([dict(road_id=i,name=n,vertices=p) for i,(p,_,n) in enumerate(D["roads"],1)],offset,limit)

@server.tool(annotations=read)
def get_daily_mortality() -> dict:
    """Historical daily totals, independent of the death map."""
    return dict(rows=D["daily"],deaths=sum(r["deaths"] for r in D["daily"]),warning=limits[1])

def distances(node, start):
    d=[math.inf]*len(D["graph"])
    d[node]=start
    queue=[(start,node)]
    while queue:
        cost,v=heapq.heappop(queue)
        if cost>d[v]:
            continue
        for u,w in D["graph"][v]:
            if cost+w<d[u]:
                d[u]=cost+w
                heapq.heappush(queue,(cost+w,u))
    return d

@lru_cache(maxsize=1)
def assignments():
    routes=[distances(*p) for p in D["points"][:len(pumps)]]
    rows=[]
    for i,(x,y,_,ids) in enumerate(fronts):
        v,offset=D["points"][len(pumps)+i]
        line=[math.hypot(x-u,y-w) for u,w,_ in pumps]
        street=[d[v]+offset for d in routes]
        a=line.index(min(line))+1
        b=street.index(min(street))+1 if math.isfinite(min(street)) else None
        rows.append(dict(frontage_id=i+1,x=x,y=y,deaths=len(ids),straight_pump=a,street_pump=b))
    return rows

@server.tool(annotations=read)
def compare_pump_proximity(pump_id:int=7, offset:int=0, limit:int=20) -> dict:
    """Count mapped deaths assigned to a pump by two methods. Rows cover all frontages. Pump 7 is Broad Street."""
    if not 1 <= pump_id <= len(pumps):
        raise ValueError("Select a pump ID from 1 to 13.")
    rows=assignments()
    def count(test):
        return sum(r["deaths"] for r in rows if test(r["straight_pump"],r["street_pump"]))
    return dict(pump=pumps[pump_id-1][2],straight=count(lambda a,b:a==pump_id),
                street=count(lambda a,b:b==pump_id),both=count(lambda a,b:a==b==pump_id),
                changed_all_pumps=count(lambda a,b:a!=b),warnings=limits[2:4],frontages=page(rows,offset,limit))

@server.tool(annotations=read)
def get_data_limitations() -> dict:
    """Return data linkage, interpretation and reconstruction limits."""
    return dict(limitations=limits)

@server.tool(annotations=read)
def get_historical_sources() -> dict:
    """Return primary accounts, digitization credits and source documentation."""
    return {"Snow 1854 letter, item 84":"https://epi-snow.ph.ucla.edu/Stream1_introduction_d7.html",
            "Snow 1855 book":"https://wellcomecollection.org/works/uqa27qrt",
            "Dodson and Tobler map, amended by Peter Li":"https://github.com/lindbrook/cholera",
            "HistData daily mortality":"https://rdrr.io/cran/HistData/man/Snow.html"}

def main():
    server.run(transport="stdio")

if __name__ == "__main__":
    main()
