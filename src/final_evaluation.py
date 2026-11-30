"""Frozen final protocol: refit selected basic forest on 2000-2024, test 2025 once.

If results exist, print them without fitting or evaluating again.
"""
import hashlib,json
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error,mean_squared_error
from movie_features import MovieFeatures
from train_models import parse_list
from imdb_merge_helpers import ROOT,now


def main():
    folder=ROOT/"data/processed";folder.mkdir(parents=True,exist_ok=True)
    (ROOT/"data/cache").mkdir(parents=True,exist_ok=True)
    result_path=folder/"final_test_results.json"
    if result_path.exists():
        print("Final test was already evaluated. Reusing saved results; no new evaluation.")
        print(result_path.read_text());return
    selected=json.loads((folder/"notebook_validation_summary.json").read_text())
    if selected["selected_by_validation_mae"]!="Random Forest, basic":raise SystemExit("Unexpected validation selection; review protocol before testing")
    parameters=selected["best_parameters"]["Random Forest, basic"]
    path=folder/"movies_clean.csv"
    protocol={"frozen_at_utc":now(),"model":"Random Forest, basic","n_estimators":100,"max_features":parameters["model__max_features"],"min_samples_leaf":parameters["model__min_samples_leaf"],"random_state":3001,"fit_years":"2000-2024","test_year":2025,"include_people":False,"selection":"Lowest 2024 validation MAE; small uncertain gap versus Ridge with people, simpler feature set","dataset_sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"baseline":"Mean IMDb rating of 2000-2024 fitting rows","test_rule":"Evaluate selected model and baseline only; no retuning from 2025 outcomes"}
    freeze=folder/"final_protocol.json"
    if freeze.exists():
        existing=json.loads(freeze.read_text())
        for key in protocol:
            if key!="frozen_at_utc" and existing[key]!=protocol[key]:raise SystemExit("Frozen protocol differs; refusing evaluation")
        protocol=existing
    else:freeze.write_text(json.dumps(protocol,indent=2),encoding="utf-8")
    data=pd.read_csv(path,keep_default_na=False)
    for column in ["genres","director_ids","principal_cast_ids"]:data[column]=data[column].map(parse_list)
    fit=data[data.release_year.between(2000,2024)].copy();test=data[data.release_year.eq(2025)].copy()
    assert not set(fit.imdb_id)&set(test.imdb_id)
    assert len(test)==826 and len(fit)==27197
    model=Pipeline([("features",MovieFeatures(include_people=False)),("model",RandomForestRegressor(n_estimators=100,max_features=protocol["max_features"],min_samples_leaf=protocol["min_samples_leaf"],random_state=3001,n_jobs=2))])
    columns=["release_year","runtime_minutes","genres","imdb_title_type","director_ids","principal_cast_ids"]
    print(f"Frozen protocol saved. Fitting on {len(fit):,} movies, then evaluating {len(test):,} test movies...",flush=True)
    model.fit(fit[columns],fit.imdb_rating)
    prediction=model.predict(test[columns]);truth=test.imdb_rating.to_numpy();baseline=np.full(len(test),fit.imdb_rating.mean())
    def metrics(pred):return {"MAE":float(mean_absolute_error(truth,pred)),"RMSE":float(np.sqrt(mean_squared_error(truth,pred)))}
    rng=np.random.default_rng(3001);forest_error=np.abs(truth-prediction);baseline_error=np.abs(truth-baseline)
    samples=rng.integers(0,len(test),size=(2000,len(test)))
    forest_mae=forest_error[samples].mean(axis=1);baseline_mae=baseline_error[samples].mean(axis=1)
    interval=lambda values:[float(x) for x in np.quantile(values,[.025,.975])]
    result={"evaluated_at_utc":now(),"fit_movies":len(fit),"test_movies":len(test),"fit_years":"2000-2024","test_year":2025,"model":protocol["model"],"baseline":metrics(baseline),"selected_model":metrics(prediction),"relative_MAE_reduction":float(1-forest_error.mean()/baseline_error.mean()),"bootstrap_replicates":2000,"selected_MAE_95_percentile_interval":interval(forest_mae),"baseline_MAE_95_percentile_interval":interval(baseline_mae),"paired_MAE_difference_forest_minus_baseline_95_interval":interval(forest_mae-baseline_mae),"test_evaluated":True,"protocol":"final_protocol.json","limitations":"Fixed-model movie-row bootstrap; does not include training uncertainty, source changes or shared-person/franchise dependence. No changes made using test errors."}
    predictions=pd.DataFrame({"imdb_id":test.imdb_id,"actual_rating":truth,"forest_prediction":prediction,"baseline_prediction":baseline,"absolute_error":forest_error})
    predictions.to_csv(folder/"final_test_predictions.csv",index=False)
    import joblib
    joblib.dump(model,ROOT/"data/cache/final_model.joblib")
    temp=result_path.with_suffix(".part");temp.write_text(json.dumps(result,indent=2),encoding="utf-8");temp.replace(result_path)
    print(json.dumps(result,indent=2))

if __name__=="__main__":main()
