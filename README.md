# DS 3001 Semester Project

## Project Information

- **Project title:** Predicting IMDb Ratings from Pre-Release Movie Features, 2000-2025
- **Team:** 15
- **Team members:** Sritha Alluri, Anh Bach, Annie Nguyen
- **Repository URL:** https://github.com/nguyena221/DS3001_finalproject

## Project Overview

Our project examines whether movie characteristics can predict IMDb audience ratings for US-origin movies and TV movies released from 2000 to 2025, including US co-productions. We compare Ridge regression and Random Forest models against a mean-rating baseline and examine whether adding principal cast and director information improves predictive performance.

## Repository Structure

```text
.
├── README.md
├── notebook.ipynb
├── final_report.docx
├── requirements.txt
├── .gitignore
├── data/
│   ├── README.md
│   └── processed/
│       └── movies_clean.csv
├── src/
└── tests/
```

- `notebook.ipynb`: Main analysis notebook containing exploratory data analysis, feature engineering, model training, evaluation, results, and conclusions.
- `final_report.docx`: Completed final report following the original course template.
- `requirements.txt`: Required Python packages for running the analysis.
- `data/`: Cleaned model input and data-access documentation.
- `src/`: Supporting scripts for data collection, preprocessing, feature engineering, model evaluation, and notebook verification.
- `tests/`: Automated tests for data collection, feature engineering, and evaluation.

Raw datasets, intermediate files, cached models, and generated results are not required to run the notebook from the cleaned dataset.

## Data

We collected 245,712 rated worldwide movie candidates from IMDb. Wikidata country-of-origin information was used to identify 28,391 US-confirmed candidates, including US co-productions.

After removing 346 movies with missing or invalid runtimes and 22 additional movies with missing genres, our final dataset contained 28,023 unique movies. Missing cast and director information was retained.

The primary data sources are:

- IMDb: Audience ratings, vote counts, release year, runtime, genre, movie type, and principal cast and director identifiers.
- Wikidata: Country-of-origin information.
- omdb.org: Budget coverage investigation.

Budget was excluded from the final analysis because only 8.64% of cleaned movies had positive recorded budget values, and currency information could not be verified. Language and release month were also excluded.

The notebook uses `data/processed/movies_clean.csv`, which contains the original cleaned November 2026 dataset. This file is not committed due to source data usage restrictions. Obtain an authorized copy or reconstruct the dataset using the instructions in `data/README.md` before running the notebook.

## Getting Started

Clone the repository:

```bash
git clone https://github.com/nguyena221/DS3001_finalproject.git
cd DS3001_finalproject
```

### macOS and Linux

Create a virtual environment and install the required dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Run the complete analysis notebook:

```bash
python src/verify_notebook.py
```

### Windows

Create a virtual environment and install the required dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Run the complete analysis notebook:

```powershell
.\.venv\Scripts\python.exe src\verify_notebook.py
```

### Running the Notebook in Jupyter

Alternatively, launch JupyterLab from the project environment:

```bash
python -m jupyterlab
```

Open `notebook.ipynb`, select the appropriate Python kernel, restart the kernel, and run all cells from beginning to end.

Make sure `movies_clean.csv` is located in `data/processed/` before running the analysis. No additional data collection or preprocessing is needed when the original cleaned dataset is available.

The original analysis used Python 3.12.3 and scikit-learn 1.9.1. Minor numerical differences may occur when using different package versions.

## Features and Methodology

Our basic feature set includes release year, runtime, genre, and movie or TV-movie type. The extended feature set adds indicators for principal actors, actresses, and directors appearing in at least five training movies.

In the full 2000-2023 training set, 8,267 principal actors and actresses and 967 directors met this threshold. Rare or previously unseen people are represented using separate indicators, while missing credit information is retained.

The target variable is the IMDb average audience rating. Vote count, movie titles, and matching identifiers are not used as predictors.

We compare four model configurations:

- Ridge regression with basic features.
- Ridge regression with cast and director features.
- Random Forest with basic features.
- Random Forest with cast and director features.

A mean-rating baseline is used to measure the predictive improvement provided by the machine learning models.

## Evaluation Design

We use a chronological split to evaluate how well models trained on older movies generalize to later releases.

| Dataset | Release years | Movies |
|---|---|---:|
| Training | 2000-2023 | 26,180 |
| Validation | 2024 | 1,017 |
| Final test | 2025 | 826 |
| Total | 2000-2025 | 28,023 |

Hyperparameters were selected using five-fold shuffled cross-validation within the training set, with a random seed of 3001. Feature vocabularies, numeric scaling, and frequent-person indicators were fitted separately within each training fold to prevent data leakage.

We use mean absolute error (MAE) as our primary evaluation metric and root mean squared error (RMSE) as a secondary metric. We also use 2,000 paired bootstrap resamples to estimate uncertainty in model performance differences.

The 2024 validation set was used for model selection, while the 2025 test set was held out until the final model configuration was selected and frozen.

### Selected Hyperparameters

| Model | Selected settings |
|---|---|
| Basic Ridge | alpha = 10 |
| Ridge with cast/directors | alpha = 10 |
| Basic Random Forest | n_estimators = 100, max_features = 0.5, min_samples_leaf = 10 |
| Random Forest with cast/directors | n_estimators = 100, max_features = sqrt, min_samples_leaf = 5 |

The two Random Forest models use different hyperparameter grids due to computational constraints. This limits our ability to isolate the effect of adding cast and director information.

## Results

### 2024 Validation Results

| Model | MAE | RMSE |
|---|---:|---:|
| Training mean baseline | 1.107 | 1.369 |
| Basic Ridge | 0.836 | 1.067 |
| Ridge with cast/directors | 0.789 | 1.014 |
| Basic Random Forest | **0.766** | **0.998** |
| Random Forest with cast/directors | 0.842 | 1.071 |

All four machine learning models performed better than the mean baseline. The basic Random Forest achieved the lowest validation MAE and RMSE.

Adding cast and director information improved Ridge regression but did not improve the Random Forest configurations we tested.

The paired 95% bootstrap confidence intervals for validation MAE differences were:

| Comparison | 95% confidence interval |
|---|---|
| Ridge with people minus basic Ridge | [-0.066, -0.026] |
| Forest with people minus basic forest | [0.050, 0.101] |
| Basic forest minus Ridge with people | [-0.048, 0.001] |

Although the basic Random Forest achieved the lowest observed validation error, its paired confidence interval against Ridge with cast and director information included zero. We selected the basic Random Forest because it achieved the lowest observed error while requiring fewer features.

### 2025 Final Test Results

After model selection, the basic Random Forest was refitted using 27,197 movies released from 2000 to 2024. Its frozen configuration was then evaluated on 826 movies released in 2025.

| Model | MAE | RMSE |
|---|---:|---:|
| Mean-rating baseline | 1.065 | 1.318 |
| Selected Random Forest | **0.732** | **0.971** |

The selected Random Forest reduced MAE by 31.3% and RMSE by 26.4% compared to the mean-rating baseline.

The fixed-model 95% bootstrap confidence interval for the Random Forest's MAE was [0.687, 0.776]. The paired confidence interval for the MAE difference between the forest and the baseline was [-0.384, -0.283].

These results suggest that basic movie characteristics contain useful predictive information for IMDb audience ratings within our documented sample. The percentage reductions represent improvements in prediction error, not prediction accuracy.

## Reproducibility and Verification

The primary notebook contains the complete analysis and reproduces the results reported in `final_report.docx` when executed with the original cleaned dataset and appropriate dependencies.

The notebook verification script creates a fresh local kernel and executes every notebook cell. The executed notebook is saved at:

```text
data/cache/notebook_verified.ipynb
```

The generated evaluation and verification files include:

- `data/processed/notebook_validation_summary.json`
- `data/processed/notebook_validation_results.csv`
- `data/processed/notebook_validation_intervals.csv`
- `data/processed/notebook_paired_differences.csv`
- `data/processed/final_protocol.json`
- `data/processed/final_test_results.json`
- `data/processed/final_test_predictions.csv`
- `data/processed/notebook_verification.json`
- `data/processed/figures/`

These files are generated locally during execution and do not need to be committed to GitHub. The fitted final model is saved in `data/cache/final_model.joblib`.

Previous notebook verification completed all 28 code cells with zero recorded cell errors. All nine automated tests passed.

Model searches may take longer than other notebook cells. The verification script prints execution progress and saves the executed notebook. Successful execution should be confirmed by the script's exit status and the absence of cell errors.

The final evaluation script reuses saved test results on subsequent runs. When reproducing the analysis in a fresh repository without cached results, the script performs the documented frozen evaluation.

No model selection or hyperparameter changes should be made based on the held-out 2025 test results.

## Automated Tests

To run the automated tests from the activated project environment:

```bash
python -m unittest discover -s tests
```

The tests cover data collection boundaries, country matching, request handling, budget coverage, training-only feature engineering, and reuse of saved final evaluation results.

## Source File Guide

| File | Purpose |
|---|---|
| `src/collect_imdb_candidates.py` | Collects worldwide IMDb movie candidates and principal credits. |
| `src/collect_us_registry.py` | Collects or imports Wikidata country-of-origin information. |
| `src/select_us_movies.py` | Selects US-confirmed movie candidates. |
| `src/train_models.py` | Performs data cleaning and the initial Ridge analysis. |
| `src/movie_features.py` | Implements feature engineering and fold-local preprocessing. |
| `src/verify_notebook.py` | Executes and verifies the complete analysis notebook. |
| `src/final_evaluation.py` | Performs the frozen final model evaluation or reuses saved results. |
| `src/check_budget_coverage.py` | Investigates budget data availability. |
| `src/imdb_merge_helpers.py` | Shared data collection and processing functions. |
| `src/request_wikidata.py` | Shared Wikidata request and retry functions. |
| `src/handle_release_dates.py` | Defines chronological dataset splits. |

The initial `train_models.py` script is not needed when running the final notebook from the cleaned dataset. Running it may rewrite the cleaned dataset and its initial cleaning summary.

## Rebuilding the Dataset

If the original cleaned dataset is unavailable, the source data can be collected and processed using the following commands from the repository root and activated environment:

```bash
python src/collect_imdb_candidates.py
python src/collect_us_registry.py
python src/select_us_movies.py
python src/train_models.py
```

The collection scripts reuse completed downloads and saved country-of-origin information when available. The Wikidata registry script also supports importing previously collected registry information using `--registry-file`.

Exact reproduction requires the original November 2026 data snapshot. Downloading newer versions of IMDb or Wikidata may result in different movie counts, ratings, and model performance.

Data collection scripts should not be run concurrently, and server-requested cooldown periods should be respected.

## Discussion and Limitations

Our results support the use of movie characteristics to predict later-year IMDb ratings within the documented sample. However, our analysis does not establish causal effects or generalize to every US movie.

Important limitations include incomplete Wikidata country coverage, unequal voting histories, voluntary IMDb ratings, current rather than historical pre-release metadata, and potentially incorrect runtime records.

The different Random Forest hyperparameter grids also limit conclusions about the individual contribution of cast and director information. Our bootstrap intervals are conditional on fitted models and do not capture retraining uncertainty, model-selection uncertainty, or dependence between related movies.

Further discussion and interpretation are provided in `final_report.docx`.

## AI Usage Disclosure

We used OpenAI Codex for coding, debugging, evaluation checks, documentation, and drafting explanations. We also used ChatGPT to review the project against the grading rubric and revise report explanations based on the executed notebook.

Outputs were checked using automated tests, notebook execution, and comparisons with saved numerical results.

## Data Sources and Usage

- [IMDb non-commercial datasets](https://data.imdb.com/non-commercial-datasets/)
- [IMDb data usage conditions](https://help.imdb.com/article/imdb/general-information/can-i-use-imdb-data-in-my-software/G5JTRESSHJBBHTGX)
- [Wikidata](https://www.wikidata.org/)
- [Wikidata licensing](https://www.wikidata.org/wiki/Wikidata:Licensing)
- [omdb.org data downloads](https://www.omdb.org/en/us/content/Help:DataDownload)
- [omdb.org movie facts](https://www.omdb.org/en/us/content/Help:LayoutMovieFacts)
- [omdb.org copyright and licensing](https://www.omdb.org/en/us/content/Copyright)
- [Scikit-learn documentation](https://scikit-learn.org/stable/user_guide.html)

The cleaned dataset is derived from IMDb and Wikidata. Access and redistribution remain subject to the original data providers' usage conditions. Raw datasets, intermediate exports, cached models, and generated data-bearing files remain excluded from Git tracking.

## Final Report

The completed report is available in [final_report.docx](final_report.docx).

The full technical analysis is available in [notebook.ipynb](notebook.ipynb), with additional data-access documentation in [data/README.md](data/README.md).