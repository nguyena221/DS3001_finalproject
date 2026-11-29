# DS 3001 - Movie rating prediction

Team 15 | Predict IMDb audience ratings for **US-origin movies and TV movies,
2000-2025**, including US co-productions.

## What we have

- **28,391 US-confirmed candidates**, selected from 245,712 worldwide IMDb records.
- **28,023 cleaned movies** after removing 346 with missing/invalid runtime and
  22 more with no genre. Missing cast/director credits are kept.
- IMDb supplies ratings, vote counts, year, runtime, genre, type and people IDs.
  Wikidata confirms US country of origin; an unmatched movie is not necessarily non-US.
- Budget is excluded: omdb.org provided positive raw values for only 8.6% of
  cleaned movies, and currency was not verified. Language/month are not used.

## The two main files (data/processed/)

| File | What it is |
|---|---|
| movies_clean.csv | Main input: 28,023 movie rows with features, target and time-split labels. Genre/cast/director cells are JSON lists. |
| model_validation_summary.json | Results and settings, not movie records. Includes cleaning counts and validation errors. |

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
model adds yes/no indicators for actors/directors appearing in at least five
training movies. Rare/unseen people and missing credits have separate indicators.
People vocabulary, encoded columns and numeric scaling are learned from training only.
Rating is the target. Vote count, title and matching IDs are not predictors.

| Group | IMDb years | Movies |
|---|---|---:|
| Training | 2000-2023 | 26,180 |
| Validation | 2024 | 1,017 |
| Final test | 2025 | 826 |

| Initial 2024 validation model | MAE (rating points; lower is better) |
|---|---:|
| Training mean baseline | 1.107 |
| Basic Ridge | 0.836 |
| Ridge with cast/directors | 0.789 |

Ridge alpha=10 and the five-movie threshold are starting choices. The 2025 test
has not been evaluated. Next: separate cast/director comparisons, modest tuning,
Random Forest, then final testing and the notebook/report. Compare features on
the same validation rows. Current metadata is not a historical pre-release snapshot;
ratings have unequal voting histories. Results are associations, not causal effects.

## Short file guide

| File / folder | Purpose |
|---|---|
| src/collect_imdb_candidates.py | Current worldwide IMDb collector, including director/principal cast IDs; no Wikidata calls. |
| src/select_us_movies.py | Uses the saved country registry to select US candidates; no network calls. |
| src/train_models.py | Cleans input and runs baseline/basic/people Ridge comparisons; saves the two main files. |
| src/check_budget_coverage.py | Optional budget coverage audit; does not add budget to models. |
| src/collect_us_registry.py | Fetches/reuses the US country registry only; supports --registry-file to import the exact query results. |
| src/imdb_merge_helpers.py | Shared download, compressed-file reading and missing-value helpers; do not run directly. |
| src/request_wikidata.py | Shared request/retry/cooldown functions; do not run directly. |
| src/handle_release_dates.py | Shared year-to-split function; do not run directly. |
| tests/test_collection.py | Time boundaries and unique US country matching, using synthetic records. |
| tests/test_wikidata_requests.py | Simulated retry/cooldown checks without real requests. |
| tests/test_model_features.py | Training-only people vocabulary and missing/unseen-person checks. |
| tests/test_budget_coverage.py | Invalid/missing budget handling checks. |
| data/raw/ | Original IMDb compressed files and download metadata; omdb.org files for the budget audit. |
| data/cache/ | Saved country links and worldwide intermediates; not model inputs. Includes one ignored cleanup rollback ZIP. |
| data/processed/ | Cleaned input, US candidates and their summaries, plus the small budget findings. All are Git-ignored. |
| data/README.md | Short data-access guide. |
| notebook.ipynb | Course notebook to complete with explanations, plots and reproducible results. |
| final_report.docx | Course report template to complete. |
| requirements.txt | Analysis/modeling packages to install. |
| .gitignore | Keeps data, caches, secrets and local environments out of Git. |

7 automated tests passed after cleanup. These check selected code logic; validation assesses
prediction quality. .venv/, __pycache__/, .git/ and .gitkeep placeholders are automatic
infrastructure, not additional datasets.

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

Cleanup removed the unused US-first/enrichment/filtering path, its date/merge
helpers and obsolete tests. The budget-joined CSV was removed because budget is
not modeled; check_budget_coverage.py can recreate it in cache. Its small findings
summary and downloaded sources are retained. One ignored cleanup_rollback.zip in
cache preserves the removed files in case anything needs recovering. No active
movie records, source snapshots or course templates were deleted.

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
