"""Collect worldwide IMDb candidates now; US eligibility remains unconfirmed.

Does not call Wikidata or overwrite the US-only processed/movies.csv.
"""
import csv
import json
import time
from collections import Counter, defaultdict
from collect_data_imdb import download, scan
from imdb_merge_helpers import ROOT, now, items, known
from handle_release_dates import split_for_year


def main():
    snapshots = ROOT / "data/raw/imdb"
    snapshots.mkdir(parents=True, exist_ok=True)
    output = ROOT / "data/processed"
    output.mkdir(parents=True, exist_ok=True)
    basics = download("title.basics", snapshots)
    ratings_path = download("title.ratings", snapshots)
    print("Reading rated IDs and selecting worldwide movie/tvMovie candidates, 2000-2025...", flush=True)
    ratings = {r["tconst"]: (r["averageRating"], r["numVotes"]) for r in scan(ratings_path)}
    selected = {}
    last = time.monotonic()
    for index, row in enumerate(scan(basics), 1):
        year = row["startYear"]
        if row["titleType"] in ("movie", "tvMovie") and year.isdigit() and 2000 <= int(year) <= 2025 and row["tconst"] in ratings:
            selected[row["tconst"]] = row
        if time.monotonic() - last >= 20:
            print(f"  Scanned {index:,} titles; selected {len(selected):,} candidates", flush=True)
            last = time.monotonic()
    print(f"Selected {len(selected):,} worldwide candidates. Saving initial dataset before cast/director downloads...", flush=True)
    directors, cast = {}, defaultdict(list)
    fields = ["imdb_id","imdb_title","imdb_title_type","release_year","planned_split","runtime_minutes","genres","imdb_rating","imdb_vote_count","director_ids","principal_cast_ids","us_eligibility","credits_complete"]
    def save(complete):
        path = output / "imdb_candidates_worldwide.csv"
        temporary = path.with_suffix(".part")
        missing = Counter()
        years = Counter()
        splits = Counter()
        for_missing = {"Runtime":"runtime_minutes","Genre":"genres","Director":"director_ids","Principal cast":"principal_cast_ids"}
        with temporary.open("w", encoding="utf-8-sig", newline="") as f:
            writer=csv.DictWriter(f,fieldnames=fields); writer.writeheader()
            for imdb_id, basic in selected.items():
                year=int(basic["startYear"])
                row=dict(imdb_id=imdb_id,imdb_title=basic["primaryTitle"],imdb_title_type=basic["titleType"],release_year=year,planned_split=split_for_year(year),runtime_minutes=known(basic["runtimeMinutes"]),genres=json.dumps(items(basic["genres"])),imdb_rating=ratings[imdb_id][0],imdb_vote_count=ratings[imdb_id][1],director_ids=json.dumps(directors.get(imdb_id,[])),principal_cast_ids=json.dumps(list(dict.fromkeys(person for _,person in sorted(cast.get(imdb_id,[]))))),us_eligibility="unconfirmed",credits_complete=complete)
                writer.writerow(row); years[year]+=1; splits[row["planned_split"]]+=1
                for label,key in for_missing.items():
                    if row[key] in ("", "[]"): missing[label]+=1
        temporary.replace(path)
        summary={"created_at_utc":now(),"scope":"worldwide candidates; NOT US-confirmed", "count":len(selected),"start_year":2000,"end_year":2025,"credits_complete":complete,"by_year":dict(sorted(years.items())),"splits":dict(splits),"missing_counts":dict(missing),"note":"Director/cast missing counts are meaningful only when credits_complete is true. No missing-value row cleaning has been applied."}
        (output / "imdb_candidates_worldwide_summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
        print(f"Saved {len(selected):,} candidates to {path} (credits_complete={complete})",flush=True)
    save(False)
    for source in ("title.crew","title.principals"):
        path=download(source,snapshots)
        print(f"Reading {source} for selected candidates...",flush=True)
        last=time.monotonic()
        for index,row in enumerate(scan(path),1):
            imdb_id=row["tconst"]
            if imdb_id in selected:
                if source=="title.crew": directors[imdb_id]=items(row["directors"])
                elif row["category"] in ("actor","actress"): cast[imdb_id].append((int(row["ordering"]),row["nconst"]))
            if time.monotonic()-last>=20:
                print(f"  {source}: scanned {index:,} rows",flush=True);last=time.monotonic()
    save(True)

if __name__=="__main__":
    try: main()
    except KeyboardInterrupt: raise SystemExit("Stopped. Completed downloads and initial candidate CSV are preserved; rerun to continue.")
