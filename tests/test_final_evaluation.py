import json,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
import final_evaluation as f
class FinalEvaluationChecks(unittest.TestCase):
    def test_saved_test_results_are_reused_without_reading_or_fitting(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);out=root/"data/processed";out.mkdir(parents=True)
            (out/"final_test_results.json").write_text(json.dumps({"test_evaluated":True}))
            with patch.object(f,"ROOT",root),patch.object(f.pd,"read_csv",side_effect=AssertionError("Test data must not be reopened")):
                f.main()
