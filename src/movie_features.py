"""Scikit-learn transformer that fits movie preprocessing inside each CV fold."""
import numpy as np
from sklearn.base import BaseEstimator,TransformerMixin
from sklearn.feature_extraction import DictVectorizer
from train_models import learn_people,feature_rows

class MovieFeatures(TransformerMixin,BaseEstimator):
    def __init__(self,include_people=False,min_movies=5):
        self.include_people=include_people
        self.min_movies=min_movies
    def fit(self,X,y=None):
        self.vocabulary_=learn_people(X,self.min_movies) if self.include_people else {}
        self.numeric_stats_={col:(float(X[col].mean()),float(X[col].std(ddof=0)) or 1.0) for col in ("release_year","runtime_minutes")}
        self.vectorizer_=DictVectorizer(sparse=True)
        self.vectorizer_.fit(feature_rows(X,self.vocabulary_,self.numeric_stats_,self.include_people))
        return self
    def transform(self,X):
        return self.vectorizer_.transform(feature_rows(X,self.vocabulary_,self.numeric_stats_,self.include_people))
