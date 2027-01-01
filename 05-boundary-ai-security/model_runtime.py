"""Load a local numeric JSON classifier; never deserialize executable model objects."""
import json
from pathlib import Path
import numpy as np
from scipy.sparse import hstack
from scipy.special import expit
from sklearn.feature_extraction.text import TfidfVectorizer
class BoundaryModel:
    def __init__(self,path):
        d=json.loads(Path(path).read_text())
        if d["format"]!="boundary-tfidf-linear-v2":raise ValueError("unsupported model")
        self.vectors=[]
        for f in d["features"]:
            v=TfidfVectorizer(analyzer=f["analyzer"],ngram_range=tuple(f["ngram_range"]),vocabulary=f["vocabulary"],sublinear_tf=f["sublinear_tf"])
            # Fit initializes the fixed vocabulary without storing any input corpus.
            v.fit(["initialization"])
            v.idf_=np.array(f["idf"],dtype=float)
            self.vectors.append(v)
        self.coef=np.array(d["coef"],dtype=float)
        self.intercept=float(d["intercept"])
    def predict(self,texts):
        X=hstack([v.transform(texts) for v in self.vectors],format="csr")
        return expit(X @ self.coef+self.intercept)
