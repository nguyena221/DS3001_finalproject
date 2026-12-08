# Project Data

## Model Input

The main analysis in `notebook.ipynb` uses `data/processed/movies_clean.csv`, containing 28,023 unique US-origin movies and TV movies released from 2000 to 2025, including US co-productions. The cleaned dataset is from our November 2026 source snapshot.

| Split | Release years | Movies |
|---|---|---:|
| Training | 2000-2023 | 26,180 |
| Validation | 2024 | 1,017 |
| Final test | 2025 | 826 |
| Total | 2000-2025 | 28,023 |

The target is the IMDb average audience rating. Movie characteristics and principal cast and director identifiers are used as candidate predictors. Vote count is used for diagnostics, not prediction.

## Data Sources

The original source snapshots were acquired in November 2026.

### IMDb

- Provider: IMDb
- Source: https://data.imdb.com/non-commercial-datasets/
- Download URL: https://datasets.imdbws.com/
- Method of access: Direct downloads using `src/collect_imdb_candidates.py`.
- Files used:
  - `title.basics.tsv.gz`
  - `title.ratings.tsv.gz`
  - `title.crew.tsv.gz`
  - `title.principals.tsv.gz`

These files provided movie titles, release years, runtimes, genres, title types, audience ratings, vote counts, directors, and principal cast information. Records were matched using unique IMDb title identifiers.

Exact download timestamps are recorded locally in `data/raw/imdb/*.provenance.json`.

### Wikidata

- Provider: Wikidata
- Source: https://www.wikidata.org/
- Query endpoint: https://query.wikidata.org/sparql
- Method of access: SPARQL queries using `src/collect_us_registry.py`.
- Records used: IMDb title identifiers (P345) associated with records whose country of origin (P495) includes the United States (Q30).

Only unique matching Wikidata records were accepted. US co-productions were included. A missing match does not establish that a movie is non-US.

The retrieval timestamp is recorded locally in `data/cache/us_registry_metadata.json`. The original query and returned records are saved locally as `data/cache/us_registry.sparql` and `data/cache/us_registry.json`.

### omdb.org

- Provider: omdb.org
- Source: https://www.omdb.org/en/us/content/Help:DataDownload
- Method of access: Direct downloads using `src/check_budget_coverage.py`.
- Files used:
  - `movie_links.csv.bz2`
  - `movie_details.csv.bz2`

These files were used to investigate production budget availability. Budget was excluded from the models because of limited coverage and unverified currency information.

The budget audit records its execution timestamp and source file hashes in `data/processed/budget_coverage_summary.json`.

## Data Preparation

We collected 245,712 rated worldwide movie candidates from IMDb. Country-of-origin matching retained 28,391 US-confirmed candidates.

Cleaning removed 346 movies with missing or invalid runtimes and 22 additional movies with missing genres, leaving 28,023 unique movies. Missing cast and director information was retained to avoid disproportionately excluding certain genres, particularly documentaries.

Additional cleaning, exploratory analysis, and feature engineering decisions are documented in `notebook.ipynb` and `final_report.docx`.

## Running the Analysis

The cleaned dataset is not included in the repository because of source data usage restrictions. After cloning, obtain an authorized copy or reconstruct the dataset using the instructions below, then place it at `data/processed/movies_clean.csv`.

No additional data collection or preprocessing is needed when the original cleaned dataset is available.

From the repository root, activate the Python environment described in the main README, install the dependencies, and execute the notebook:

```bash
python -m pip install -r requirements.txt
python src/verify_notebook.py
```

Alternatively, open `notebook.ipynb` in Jupyter using the same Python environment, restart the kernel, and run all cells in order.

The verification script saves the executed notebook in `data/cache/notebook_verified.ipynb` and generates evaluation results in `data/processed/`.

The initial `train_models.py` script is not required when running the final notebook from the original cleaned dataset.

## Rebuilding the Dataset

If the original cleaned dataset is unavailable, the source data can be collected and processed using the following commands from the repository root:

```bash
python src/collect_imdb_candidates.py
python src/collect_us_registry.py
python src/select_us_movies.py
python src/train_models.py
```

No API key is required. Successful downloads and cached country-of-origin records are reused when available. Collection scripts should not be run concurrently, and server-requested cooldown periods should be respected.

Exact reproduction of the reported results requires the original November 2026 dataset and matching software versions. Downloading newer source datasets may result in different movie counts, ratings, and model performance. The frozen final evaluation expects the original sample sizes, so newer snapshots may not run through the final evaluation unchanged.

## Directory Structure

- `raw/`: Original source downloads.
- `cache/`: Cached collection files, executed notebook, and fitted model.
- `processed/`: Cleaned model input and generated evaluation results.

Raw and cleaned datasets, intermediate exports, cached models, and generated results remain Git-ignored. The cleaned `processed/movies_clean.csv` must remain local and must not be committed.

## Data Usage and Licensing

Access and redistribution remain subject to the original data providers' usage conditions. Private, restricted, or confidential data should not be committed to the repository.

- [IMDb data usage conditions](https://help.imdb.com/article/imdb/general-information/can-i-use-imdb-data-in-my-software/G5JTRESSHJBBHTGX)
- [Wikidata licensing](https://www.wikidata.org/wiki/Wikidata:Licensing)
- [omdb.org copyright and licensing](https://www.omdb.org/en/us/content/Copyright)

## Additional Documentation

- [Main README](../README.md)
- [Analysis notebook](../notebook.ipynb)
- [Final report](../final_report.docx)