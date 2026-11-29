"""Request handling tests without contacting Wikidata or sleeping."""
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import request_wikidata as w

class RequestChecks(unittest.TestCase):
    def test_long_retry_stops_and_remembers_server_pause(self):
        with tempfile.TemporaryDirectory() as folder:
            cooldown = Path(folder) / "pause.json"
            error = HTTPError("https://query.wikidata.org/sparql",429,"throttled",{"Retry-After":"1000"},None)
            with patch.object(w,"COOLDOWN_FILE",cooldown), patch.object(w,"NEXT_QUERY_AT",0), patch.object(w,"urlopen",side_effect=error) as request, patch.object(w.time,"sleep") as sleep:
                with self.assertRaisesRegex(SystemExit,"1000s pause"):
                    w.get_json("https://query.wikidata.org/sparql","test")
                self.assertTrue(cooldown.exists())
                sleep.assert_not_called()
                with self.assertRaisesRegex(SystemExit,"previously requested"):
                    w.get_json("https://query.wikidata.org/sparql","test")
                self.assertEqual(request.call_count,1)

    def test_short_retry_waits_then_succeeds(self):
        with tempfile.TemporaryDirectory() as folder:
            error=HTTPError("url",429,"throttled",{"Retry-After":"70"},None)
            with patch.object(w,"COOLDOWN_FILE",Path(folder)/"pause.json"), patch.object(w,"NEXT_QUERY_AT",0), patch.object(w,"urlopen",side_effect=[error,io.BytesIO(b'{"ok":true}')]), patch.object(w,"wait_with_progress") as wait, patch.object(w.time,"sleep"):
                self.assertEqual(w.get_json("https://query.wikidata.org/sparql","test"),{"ok":True})
                self.assertIn(unittest.mock.call(70,"Retry wait"),wait.call_args_list)

    def test_countdown_reports_and_finishes(self):
        with patch.object(w.time,"monotonic",side_effect=[0,0,30,61]), patch.object(w.time,"sleep") as sleep, patch("builtins.print") as output:
            w.wait_with_progress(60,"Retry wait")
            self.assertEqual(sleep.call_count,2)
            self.assertEqual(output.call_count,2)
