"""Fetch/cache US country-of-origin IMDb links; no IMDb scan required."""
import argparse,json
from pathlib import Path
from urllib.parse import urlencode
from imdb_merge_helpers import ROOT,now
from request_wikidata import get_json
QUERY=('PREFIX wd: <http://www.wikidata.org/entity/> PREFIX wdt: <http://www.wikidata.org/prop/direct/> '
       'SELECT DISTINCT ?imdb ?movie WHERE { ?movie wdt:P495 wd:Q30; wdt:P345 ?imdb . '
       'FILTER(STRSTARTS(?imdb, "tt")) }')
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry-file",type=Path,help="Import complete results JSON from our exact US query")
    args=parser.parse_args();cache=ROOT/"data/cache";cache.mkdir(parents=True,exist_ok=True)
    path=cache/"us_registry.json"
    if path.exists() and not args.registry_file:
        print("Using saved US country registry; no request needed.");return
    (cache/"us_registry.sparql").write_text(QUERY,encoding="utf-8")
    if args.registry_file:result=json.loads(args.registry_file.read_text(encoding="utf-8-sig"))
    else:result=get_json("https://query.wikidata.org/sparql?"+urlencode({"query":QUERY,"format":"json"}),"DS3001-MovieProject/0.5 (https://github.com/nguyena221/DS3001_finalproject)")
    bindings=result.get("results",{}).get("bindings",[])
    if not bindings or not all(b.get("imdb",{}).get("value","").startswith("tt") and b.get("movie",{}).get("value","").startswith("http://www.wikidata.org/entity/Q") for b in bindings):
        parser.error("Expected nonempty results JSON from the exact saved US query")
    temporary=path.with_suffix(".part");temporary.write_text(json.dumps(result),encoding="utf-8");temporary.replace(path)
    metadata={"retrieved_at_utc":now(),"source":"https://query.wikidata.org/sparql","country_property":"P495","country_id":"Q30"}
    if args.registry_file:metadata["imported_from"]=str(args.registry_file.resolve())
    (cache/"us_registry_metadata.json").write_text(json.dumps(metadata,indent=2),encoding="utf-8")
    print(f"Saved {len(bindings):,} country links.")
if __name__=="__main__":
    try:main()
    except KeyboardInterrupt:raise SystemExit("Stopped; completed saved files are preserved.")
