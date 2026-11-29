# Local data guide

Use processed/movies_clean.csv (28,023 cleaned US movies, 2000-2025) for models.
processed/model_validation_summary.json contains initial results/settings, not
movie records. processed/imdb_candidates_us.csv has 28,391 rows before cleaning.
Worldwide candidates belong in cache/; budget_coverage_summary.json records the rejected budget experiment.
See ../README.md for every-file descriptions, source conditions and commands.

Teammates with a permitted local copy of movies_clean.csv can place it under
processed/ and run from the repo root:

```powershell
.\.venv\Scripts\python.exe src\train_models.py --input data\processed\movies_clean.csv
```

Keep the original summary if rerunning from already-cleaned data: removal counts
then become zero. For collection, run collect_imdb_candidates.py, collect_us_registry.py, select_us_movies.py,
then train_models.py. Successful country responses are reused.
Fresh source snapshots may change counts and ratings. No API key is required.

IMDb: https://data.imdb.com/non-commercial-datasets/
Wikidata structured data: https://www.wikidata.org/wiki/Wikidata:Licensing
Budget audit: https://www.omdb.org/en/us/content/Help:DataDownload

All source/derived data stays Git-ignored. Gitignore does not grant sharing rights.
Only this README and raw/processed .gitkeep placeholders are tracked in data/.
