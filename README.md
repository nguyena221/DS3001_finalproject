# DS 3001 - Movie rating prediction

Team 15: Sritha Alluri, Anh Bach, Annie Nguyen.

Predict IMDb audience ratings for **US-origin movies and TV movies,
2000-2025**, including US co-productions.

## What we have

- **28,391 US-confirmed candidates**, selected from 245,712 worldwide IMDb records.
- **28,023 cleaned movies** after removing 346 with missing/invalid runtime and
  22 more with no genre. Missing cast/director credits are kept.
- IMDb supplies ratings, vote counts, year, runtime, genre, type and people IDs.
  Wikidata confirms US country of origin; an unmatched movie is not necessarily non-US.
- Budget is excluded: omdb.org provided positive raw values for only 8.6% of
  cleaned movies, and currency was not verified. Language/month are not used.

## Main data and result files (data/processed/)

| File | What it is |
|---|---|
| movies_clean.csv | Main input: 28,023 movie rows with features, target and time-split labels. Genre/cast/director cells are JSON lists. |
| model_validation_summary.json | Initial fixed-alpha Ridge results and original cleaning counts; not the newer notebook comparison. |
| notebook_validation_summary.json | Latest verified notebook comparison, tuned settings and candidate model; not movie records. |

Optional: **imdb_candidates_us.csv** is the 28,391-row version before cleaning.
Other candidate tables, caches and budget-audit files are collection/experiment outputs;
teammates do not need them to model from the cleaned CSV.

## Run from the cleaned dataset

Place movies_clean.csv in data/processed/. From the repository root, create the
environment if needed and run:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src\train_models.py --input data\processed\movies_clean.csv
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

No collection is needed when you already have the cleaned CSV. The model command
rewrites the cleaned CSV and results summary. Save the original summary first:
rerunning on cleaned data reports zero new removals, not the original 368.

## Features, splits and results

Basic predictors: **year, runtime, genre and movie/TV-movie type**. The extended
model adds yes/no indicators for actors/directors appearing in **at least five
training movies**. In the full **2000-2023 training set**, this gives **8,267
principal actors/actresses and 967 directors** with individual indicators. These
counts describe people represented as features, not movies or the full cast of
each movie. People below the cutoff or unseen in training use an other indicator
for their credit type; empty credit lists use a separate missing indicator.

During cross-validation, the five-movie cutoff and people vocabulary are learned
again using only each fold's training rows, so fold counts can differ. Encoded
columns and numeric scaling are also learned from fitting rows only. The selected
**final basic Random Forest does not use cast or director features**.
Rating is the target. Vote count, title and matching IDs are not predictors.

| Group | IMDb years | Movies |
|---|---|---:|
| Training | 2000-2023 | 26,180 |
| Validation | 2024 | 1,017 |
| Final test | 2025 | 826 |

The notebook contains the current model comparison and final results. Remaining
work is team review and manual report entry. Current metadata is not a historical
pre-release snapshot; ratings have unequal voting histories. Results describe
associations, not causal effects.

## Read the completed notebook without rerunning models

Open **data/cache/notebook_verified.ipynb** locally for the filled explanations,
executed tables and plots. The public **notebook.ipynb** contains the same current
code/prose, including final results, conclusion, AI disclosure and references,
but intentionally has its output cells cleared to avoid publishing movie records.
The cache copy is ignored by Git. No new movies were collected during completion.

## Verify the full analysis notebook

After installing requirements, run:

```powershell
.\.venv\Scripts\python.exe src\verify_notebook.py
```

This creates a kernel inside the project environment and runs every cell in a
fresh session. Executed output goes to `data/cache/notebook_verified.ipynb`;
the source notebook stays clear of data-bearing outputs. Model searches can take
several minutes or longer; progress prints the cell being executed. The runner
saves partial output even on failure, so a cached notebook alone does not prove
success: check the exit status and absence of error outputs.

Verified on November 29, 2026: all **28 code cells completed with zero cell errors**;
nine automated tests passed. The executed local notebook contains eleven plots, including final-test performance.
Windows joblib emitted resource-tracker cleanup warnings after execution; the
notebook cells and saved numerical results completed successfully. The verification
record, including package versions, is `data/processed/notebook_verification.json`.

Current CV design: five shuffled folds within 2000-2023, with scaling, genres
and frequent-person vocabulary fitted inside each fold. Shuffled CV is not a
future-year estimate; 2024 remains the later-year validation comparison. The
forest grids are deliberately small and differ for basic vs people features,
which limits claims about the best possible model. The notebook exports
`notebook_validation_summary.json`, `notebook_validation_results.csv`,
`notebook_validation_intervals.csv` and `notebook_paired_differences.csv` in
`data/processed/`; these are separate from the initial script summary. Paired
bootstrap intervals describe validation-row sampling for fixed fitted models,
not full training/distribution uncertainty. The notebook now calls the guarded final-evaluation step: existing saved test
results are displayed without refitting or reopening test data. On a clean first
run, it freezes the selected configuration and evaluates once.

Latest corrected 2024 validation results:

| Model | MAE | RMSE |
|---|---:|---:|
| Training mean | 1.107 | 1.369 |
| Basic Ridge | 0.836 | 1.067 |
| Ridge + cast/directors | 0.789 | 1.014 |
| Basic Random Forest | **0.766** | **0.998** |
| Random Forest + cast/directors (limited grid) | 0.842 | 1.071 |

Basic Forest was selected, but its paired MAE difference from Ridge
with people has a 95% bootstrap interval about [-0.048, 0.0004], including zero.
Do not claim a clear statistical separation. People improved Ridge in this run;
the forest comparison is also affected by different tuning grids. Graphs are in
`data/processed/figures/`; `cell_46_0.png` is the validation error chart.
**2025 final test completed:** the selected forest was refitted on 2000-2024.
See the final-test section below; these are distinct from validation results.

The root report DOCX is the original template; `final_report.pdf` is the completed report export.
`output/report_text_to_paste.txt` contains section-by-section prose to review and
paste into that template, preserving its formatting and five-page main-content
limit.

## Final test result and locked protocol

The selected **basic Random Forest** uses 100 trees, max_features=0.5,
min_samples_leaf=10, seed=3001. After selection on 2024 validation, it was refitted
on **27,197 movies from 2000-2024**. Scaling and categories were refitted only on
those rows. A frozen protocol was saved before evaluating **826 movies from 2025**.

| One-time 2025 test | MAE | RMSE |
|---|---:|---:|
| Mean of the same fitting population | 1.065 | 1.318 |
| Selected basic forest | **0.732** | **0.971** |

This is a **31.3% reduction in MAE**, not percent accuracy. Forest MAE's fixed-model
95% bootstrap interval is [0.687, 0.776]; paired forest-minus-baseline difference
is [-0.384, -0.284]. These omit training uncertainty and related-film dependence.
Validation and test cover different years and the final refit uses more data;
their score difference is not a controlled model improvement.

`final_protocol.json`, `final_test_results.json` and `final_test_predictions.csv`
are in data/processed/. The model is saved in data/cache/final_model.joblib.
All are Git-ignored. Preserve them so ordinary reruns reuse the completed evaluation.
`python src/final_evaluation.py` prints saved results if they exist; it does not
repeat evaluation. On a genuinely fresh reproduction, it performs the documented
frozen evaluation once. Final figures are in data/processed/figures/.

## Short file guide

| File / folder | Purpose |
|---|---|
| src/collect_imdb_candidates.py | Current worldwide IMDb collector, including director/principal cast IDs; no Wikidata calls. |
| src/select_us_movies.py | Uses the saved country registry to select US candidates; no network calls. |
| src/train_models.py | Cleans input and runs the initial fixed-setting Ridge comparison; its summary is not the notebook tuning result. |
| src/movie_features.py | Scikit-learn transformer: fits scaling and feature/person categories inside each CV fold. |
| src/verify_notebook.py | Runs the notebook in a fresh local kernel; saves executed outputs/plots in ignored data folders. |
| src/final_evaluation.py | Frozen final refit/test script; reuses existing results so ordinary reruns do not evaluate again. |
| src/check_budget_coverage.py | Optional budget coverage audit; does not add budget to models. |
| src/collect_us_registry.py | Fetches/reuses the US country registry only; supports --registry-file to import the exact query results. |
| src/imdb_merge_helpers.py | Shared download, compressed-file reading and missing-value helpers; do not run directly. |
| src/request_wikidata.py | Shared request/retry/cooldown functions; do not run directly. |
| src/handle_release_dates.py | Shared year-to-split function; do not run directly. |
| tests/test_collection.py | Time boundaries and unique US country matching, using synthetic records. |
| tests/test_wikidata_requests.py | Simulated retry/cooldown checks without real requests. |
| tests/test_model_features.py | Training-only people vocabulary, scaling and missing/unseen-person checks. |
| tests/test_final_evaluation.py | Verifies saved test results are reused without reopening data or fitting. |
| tests/test_budget_coverage.py | Invalid/missing budget handling checks. |
| data/raw/ | Original IMDb compressed files and download metadata; omdb.org files for the budget audit. |
| data/cache/ | Saved country links and worldwide intermediates; not model inputs. Includes executed notebook/model files and ignored recovery backups. |
| data/processed/ | Cleaned input, US candidates and their summaries, plus the small budget findings. All are Git-ignored. |
| data/README.md | Short data-access guide. |
| notebook.ipynb | Analysis source with EDA, fold-local CV pipelines, Ridge/Forest searches, validation and bootstrap intervals; public copy stays output-free. |
| final_report.docx | Original course report template. |
| final_report.pdf | Completed report export, including results, figures and references. |
| output/ | Report text for the user to review and paste manually. |
| requirements.txt | Analysis/modeling packages to install. |
| .gitignore | Keeps data, caches, secrets and local environments out of Git. |

Tests cover collection boundaries, request handling, budget values, training-only
features and final-result reuse. .venv/, __pycache__/, .git/ and .gitkeep are
automatic infrastructure, not additional datasets.

To rebuild from source (completed downloads and country links are reused):

```powershell
.\.venv\Scripts\python.exe src\collect_imdb_candidates.py
.\.venv\Scripts\python.exe src\collect_us_registry.py
.\.venv\Scripts\python.exe src\select_us_movies.py
.\.venv\Scripts\python.exe src\train_models.py
```

Worldwide intermediates live in data/cache/. The registry script can also import
`--registry-file PATH` exported from the exact query in data/cache/us_registry.sparql.
Do not run collectors concurrently or bypass a server-requested cooldown.
New snapshots can change counts and results. Source downloads stay in data/raw/.

## Sources and sharing

- [IMDb downloads](https://data.imdb.com/non-commercial-datasets/) and
  [use conditions](https://help.imdb.com/article/imdb/general-information/can-i-use-imdb-data-in-my-software/G5JTRESSHJBBHTGX).
- [Wikidata licensing](https://www.wikidata.org/wiki/Wikidata:Licensing): structured data is CC0.
- Budget audit: [omdb.org downloads](https://www.omdb.org/en/us/content/Help:DataDownload),
  [budget definition](https://www.omdb.org/en/us/content/Help:LayoutMovieFacts),
  [attribution/license requirements](https://www.omdb.org/en/us/content/Copyright).
  Credit the source, link its license and required version histories when sharing its data.

Keep datasets and data-bearing notebook outputs off public GitHub. Gitignore does
not grant sharing permission; private/classroom redistribution of IMDb-derived
records has not independently been cleared. Only data/README.md and folder
placeholders are tracked under data/. No Kaggle, Hugging Face or TMDB data is used.
