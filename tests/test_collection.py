"""Synthetic checks for the current collection workflow; no network."""
import csv,json,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
import select_us_movies as selection
from handle_release_dates import split_for_year

class CollectionChecks(unittest.TestCase):
    def test_time_boundaries(self):
        for year,expected in [(1999,"outside_scope"),(2000,"train"),(2023,"train"),(2024,"validation"),(2025,"test"),(2026,"outside_scope")]:
            self.assertEqual(split_for_year(year),expected)

    def test_country_selection_requires_unique_registry_link(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);cache=root/"data/cache";processed=root/"data/processed"
            cache.mkdir(parents=True);processed.mkdir(parents=True)
            bindings=[{"imdb":{"value":key},"movie":{"value":"http://www.wikidata.org/entity/"+qid}} for key,qid in [("ttUS","Q1"),("ttAMB","Q2"),("ttAMB","Q3")]]
            (cache/"us_registry.json").write_text(json.dumps({"results":{"bindings":bindings}}))
            with (cache/"imdb_candidates_worldwide.csv").open("w",newline="") as f:
                writer=csv.DictWriter(f,fieldnames=["imdb_id","credits_complete","release_year","planned_split","us_eligibility"]);writer.writeheader()
                for key in ["ttUS","ttAMB","ttUNKNOWN"]:writer.writerow(dict(imdb_id=key,credits_complete=True,release_year=2024,planned_split="validation",us_eligibility="unconfirmed"))
            with patch.object(selection,"ROOT",root):selection.main()
            with (processed/"imdb_candidates_us.csv").open(encoding="utf-8-sig") as f:rows=list(csv.DictReader(f))
            self.assertEqual([r["imdb_id"] for r in rows],["ttUS"])
            self.assertEqual(rows[0]["us_eligibility"],"confirmed")
            summary=json.loads((processed/"imdb_candidates_us_summary.json").read_text())
            self.assertEqual(summary["ambiguous_links_excluded"],1)
