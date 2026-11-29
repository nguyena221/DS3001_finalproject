"""Use the saved Wikidata country registry to select US IMDb candidates.
No network requests; does not overwrite worldwide candidates.
"""
import csv,json
from collections import defaultdict,Counter
from imdb_merge_helpers import ROOT

def main():
    data=ROOT/"data";links=defaultdict(set)
    for b in json.loads((data/"cache/us_registry.json").read_text(encoding="utf-8"))["results"]["bindings"]:
        links[b["imdb"]["value"]].add(b["movie"]["value"])
    source=data/"cache/imdb_candidates_worldwide.csv"
    target=data/"processed/imdb_candidates_us.csv";temporary=target.with_suffix(".part")
    count=0;ambiguous=0;splits=Counter();years=Counter()
    with source.open(encoding="utf-8-sig",newline="") as f,temporary.open("w",encoding="utf-8-sig",newline="") as out:
        reader=csv.DictReader(f)
        writer=csv.DictWriter(out,fieldnames=reader.fieldnames+["wikidata_id","country_origin_source"]);writer.writeheader()
        for row in reader:
            if row.get("credits_complete", "").lower() != "true":
                raise SystemExit("Credits incomplete; finish collect_imdb_candidates.py first.")
            matches=links.get(row["imdb_id"],set())
            if len(matches)>1:ambiguous+=1
            if len(matches)!=1:continue
            row.update(us_eligibility="confirmed",wikidata_id=next(iter(matches)).rsplit("/",1)[-1],country_origin_source="Wikidata P495 includes Q30; query registry")
            writer.writerow(row);count+=1;splits[row["planned_split"]]+=1;years[row["release_year"]]+=1
    temporary.replace(target)
    summary={"scope":"US-origin movies and TV movies, including co-productions; IMDb years 2000-2025","count":count,"splits":dict(splits),"by_year":dict(sorted(years.items())),"ambiguous_links_excluded":ambiguous,"country_rule":"US Q30 in Wikidata P495, unique Wikidata link","note":"Before missing-value cleaning; no optional Wikidata dates, languages or budgets fetched."}
    (data/"processed/imdb_candidates_us_summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    print(f"Saved {count:,} US candidates; excluded {ambiguous} ambiguous links.")

if __name__=="__main__":main()
