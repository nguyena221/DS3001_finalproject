"""Compare a mean baseline and Ridge models, with/without cast and directors.

Run from project root: python src/train_models.py
Only 2000-2023 training and 2024 validation are modeled. 2025 is not evaluated.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.feature_extraction import DictVectorizer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error
from imdb_merge_helpers import ROOT


def parse_list(value):
    result=json.loads(value) if isinstance(value,str) and value.strip() else []
    if not isinstance(result,list) or not all(isinstance(x,str) for x in result):
        raise ValueError("Expected a JSON list of string IDs or genres")
    return list(dict.fromkeys(result))


def learn_people(train, minimum):
    """Count distinct movies per person using training rows only."""
    return {column: {person for person,n in Counter(person for values in train[column] for person in values).items() if n>=minimum}
            for column in ("director_ids","principal_cast_ids")}


def feature_rows(frame, vocabulary, numeric_stats, include_people):
    result=[]
    for _,row in frame.iterrows():
        features={"type="+row["imdb_title_type"]:1.0}
        for column in ("release_year","runtime_minutes"):
            mean,scale=numeric_stats[column]
            features[column]=(float(row[column])-mean)/scale
        for genre in row["genres"]: features["genre="+genre]=1.0
        if include_people:
            for column in ("director_ids","principal_cast_ids"):
                people=row[column]
                features[column+"__missing"]=float(not people)
                features[column+"__other"]=float(any(person not in vocabulary[column] for person in people))
                for person in people:
                    if person in vocabulary[column]: features[column+"="+person]=1.0
        result.append(features)
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",type=Path,default=ROOT/"data/processed/imdb_candidates_us.csv")
    parser.add_argument("--min-person-movies",type=int,default=5,help="Minimum training movies for a dedicated actor/director indicator")
    args=parser.parse_args()
    if args.min_person_movies<1: parser.error("Minimum must be positive")
    data=pd.read_csv(args.input,keep_default_na=False)
    removed={}
    def retain(mask,reason):
        nonlocal data
        removed[reason]=int((~mask).sum());data=data.loc[mask].copy()
    retain(~data["imdb_id"].duplicated(),"duplicate_id")
    retain(data["us_eligibility"].eq("confirmed"),"US_origin_unconfirmed")
    retain(data["imdb_title_type"].isin(["movie","tvMovie"]),"outside_movie_type")
    for col in ("release_year","runtime_minutes","imdb_rating","imdb_vote_count"):
        data[col]=pd.to_numeric(data[col],errors="coerce")
    retain(data["release_year"].between(2000,2025) & data["release_year"].mod(1).eq(0),"invalid_or_outside_year")
    retain(data["imdb_rating"].between(1,10),"missing_or_invalid_rating")
    retain(data["runtime_minutes"].gt(0) & np.isfinite(data["runtime_minutes"]),"missing_or_invalid_runtime")
    for col in ("genres","director_ids","principal_cast_ids"): data[col]=data[col].map(parse_list)
    retain(data["genres"].map(bool),"missing_genre")
    data["release_year"]=data["release_year"].astype(int)
    data["planned_split"]=np.where(data["release_year"]<=2023,"train",np.where(data["release_year"]==2024,"validation","test"))
    output=ROOT/"data/processed";output.mkdir(parents=True,exist_ok=True)
    export=data.copy()
    for col in ("genres","director_ids","principal_cast_ids"): export[col]=export[col].map(json.dumps)
    export.to_csv(output/"movies_clean.csv",index=False,encoding="utf-8-sig")
    train=data[data.planned_split.eq("train")];valid=data[data.planned_split.eq("validation")]
    if train.empty or valid.empty: raise SystemExit("Both training and validation need eligible movies")
    vocabulary=learn_people(train,args.min_person_movies)
    stats={col:(float(train[col].mean()),float(train[col].std(ddof=0)) or 1.0) for col in ("release_year","runtime_minutes")}
    ytrain=train.imdb_rating.to_numpy();yvalid=valid.imdb_rating.to_numpy()
    def evaluate(predictions):
        return {"MAE":float(mean_absolute_error(yvalid,predictions)),"RMSE":float(np.sqrt(mean_squared_error(yvalid,predictions)))}
    metrics={"mean_baseline":evaluate(np.full(len(valid),ytrain.mean()))}
    sizes={}
    for include_people,name in [(False,"ridge_basic"),(True,"ridge_cast_directors")]:
        vectorizer=DictVectorizer(sparse=True)
        xtrain=vectorizer.fit_transform(feature_rows(train,vocabulary,stats,include_people))
        xvalid=vectorizer.transform(feature_rows(valid,vocabulary,stats,include_people))
        model=Ridge(alpha=10.0,solver="lsqr")
        print(f"Fitting {name}: {len(train):,} training movies, {xtrain.shape[1]:,} features...",flush=True)
        model.fit(xtrain,ytrain);metrics[name]=evaluate(model.predict(xvalid));sizes[name]=xtrain.shape[1]
    summary={"input":str(args.input),"cleaned_rows":len(data),"removed_sequentially":removed,"splits":data.planned_split.value_counts().to_dict(),"minimum_training_movies_per_person":args.min_person_movies,"frequent_people":{key:len(value) for key,value in vocabulary.items()},"feature_counts":sizes,"validation_2024":metrics,"ridge_alpha":10.0,"test_evaluated":False,"notes":["Numeric scaling, people vocabulary, and feature dictionary learned from training only.","Rare and unseen people use an other indicator; missing credits use a missing indicator.","Vote count, IMDb IDs, country source, title text, and target are not predictors.","Credits are current metadata, not historical pre-release snapshots. Principal cast is not full cast.","Runtime and genre cleaning removes rows; no budget feature or Random Forest yet.","Alpha and frequency threshold are starting choices, not tuned parameters."]}
    (output/"model_validation_summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    print(json.dumps(summary,indent=2))

if __name__=="__main__": main()
