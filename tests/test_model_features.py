import sys
import unittest
from pathlib import Path
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from train_models import learn_people,feature_rows

class FeatureChecks(unittest.TestCase):
    def test_people_vocabulary_is_training_only_and_counts_movies(self):
        train=pd.DataFrame({"director_ids":[["d1"],["d1"],["d2"]],"principal_cast_ids":[["a1"],["a1"],[]]})
        vocabulary=learn_people(train,2)
        self.assertEqual(vocabulary,{"director_ids":{"d1"},"principal_cast_ids":{"a1"}})
        valid=pd.DataFrame([dict(director_ids=["new_director"],principal_cast_ids=[],genres=["Drama"],imdb_title_type="movie",release_year=2024,runtime_minutes=100)])
        features=feature_rows(valid,vocabulary,{"release_year":(2010,10),"runtime_minutes":(90,10)},True)[0]
        self.assertNotIn("director_ids=new_director",features)
        self.assertEqual(features["director_ids__other"],1)
        self.assertEqual(features["principal_cast_ids__missing"],1)
        self.assertEqual(features["release_year"],1.4)
        basic=feature_rows(valid,vocabulary,{"release_year":(2010,10),"runtime_minutes":(90,10)},False)[0]
        self.assertFalse(any(key.startswith(("director_ids","principal_cast_ids")) for key in basic))
