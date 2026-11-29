"""Download omdb.org budget/link exports and audit exact IMDb-ID matches.

Budget amounts are source-reported raw values, NOT verified USD predictors.
Preserves all cleaned movies; never fills missing budgets with zero.
"""
import bz2
import csv
from collections import defaultdict,Counter
import hashlib
import json
import math
from urllib.request import Request,urlopen
from imdb_merge_helpers import ROOT,now


def positive_budget(value):
    try: amount=float(value)
    except (ValueError,TypeError): return None
    return amount if math.isfinite(amount) and amount>0 else None


def main():
    raw=ROOT/"data/raw/omdb";raw.mkdir(parents=True,exist_ok=True)
    provenance=[]
    for name in ("movie_links","movie_details"):
        path=raw/(name+".csv.bz2");url="https://www.omdb.org/data/"+path.name
        if not path.exists():
            print("Downloading "+url,flush=True)
            request=Request(url,headers={"User-Agent":"DS3001-MovieProject/0.5 (https://github.com/nguyena221/DS3001_finalproject)"})
            with urlopen(request,timeout=90) as response,path.with_suffix(".part").open("wb") as dest:
                while chunk:=response.read(1024*1024):dest.write(chunk)
            path.with_suffix(".part").replace(path)
        provenance.append({"url":url,"sha256":hashlib.sha256(path.read_bytes()).hexdigest()})
    links=defaultdict(set)
    with bz2.open(raw/"movie_links.csv.bz2","rt",encoding="utf-8",newline="") as f:
        for row in csv.DictReader(f):
            if row["source"]=="imdbmovie":links[row["key"]].add(row["movie_id"])
    # Reject duplicate detail records rather than silently choosing one.
    details=defaultdict(list)
    with bz2.open(raw/"movie_details.csv.bz2","rt",encoding="utf-8",newline="") as f:
        for row in csv.DictReader(f):details[row["movie_id"]].append(row["budget"])
    output=ROOT/"data/processed";rows=[];counts=Counter();coverage=defaultdict(Counter)
    with (output/"movies_clean.csv").open(encoding="utf-8-sig",newline="") as f:
        reader=csv.DictReader(f);fields=reader.fieldnames
        for row in reader:
            ids=links.get(row["imdb_id"],set());mid="";amount=None
            if not ids: status="no_omdb_match"
            elif len(ids)!=1:status="ambiguous_omdb_match"
            else:
                mid=next(iter(ids));values=details.get(mid,[])
                if len(values)>1:status="ambiguous_budget_records"
                elif not values:status="no_budget_record"
                else:
                    amount=positive_budget(values[0]);status="positive_raw_budget" if amount is not None else "missing_or_nonpositive_budget"
            row.update(omdb_id=mid,omdb_budget_raw="" if amount is None else amount,omdb_budget_currency="unverified" if amount is not None else "",omdb_budget_status=status,omdb_source_url="https://www.omdb.org/movie/"+mid if mid else "")
            rows.append(row);counts[status]+=1;coverage[row["planned_split"]]["total"]+=1
            if amount is not None:coverage[row["planned_split"]]["positive_raw_budget"]+=1
    path=ROOT/"data/cache/movies_budget_audit.csv";temporary=path.with_suffix(".part")
    with temporary.open("w",encoding="utf-8-sig",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=fields+["omdb_id","omdb_budget_raw","omdb_budget_currency","omdb_budget_status","omdb_source_url"]);writer.writeheader();writer.writerows(rows)
    temporary.replace(path)
    summary={"audited_at_utc":now(),"total_clean_movies":len(rows),"status_counts":dict(counts),"positive_budget_percent":100*counts["positive_raw_budget"]/len(rows),"by_split":{k:dict(v) for k,v in coverage.items()},"files":provenance,"currency_verified":False,"added_to_model":False,"license":"omdb.org: CC BY 2.0 Germany; credit source, link license and required version histories when sharing","source_documentation":"https://www.omdb.org/en/us/content/Help:DataDownload","source_license":"https://www.omdb.org/en/us/content/Copyright","limitations":["Positive raw amounts do not establish currency, accuracy, or historical pre-release availability.","Missing and zero amounts are unknown, not zero-cost productions.","No title-based fuzzy matching; ambiguous ID/detail mappings are withheld.","Known budgets are selective; restricting evaluation changes the population.","Budget is not a predictor in train_models.py. Main model and original cleaned CSV remain unchanged."]}
    (output/"budget_coverage_summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    print(json.dumps(summary,indent=2))

if __name__=="__main__":main()
