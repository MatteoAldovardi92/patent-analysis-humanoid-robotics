import numpy as np
import json 
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

with open("exploration/first_100_patents.json", "r") as f:
    df = pd.DataFrame(json.load(f))


# What I've learned I should lemmatize first to eliminate noise then I will try sentence embedder.

patent_stop_words = {
        # Legal boilerplate
        "invention", "technical", "field", "technical field", "relates", 
        "provides", "provided", "comprises", "comprising", "includes", 
        "including", "according", "embodiment", "present", "medium", "structural"
        , "main",  "having", "sole"
        # Ordinals and generic references
        "first", "second", "third", "one", "two", "plurality", "piece", 
        "member", "portion", "device", "apparatus", "method",
        # Generic spatial/mechanical relations
        "arranged", "connected", "connecting", "disposed", "configured", 
        "used", "based", "state", "end", "direction", "rotationally", "trajectory"
    }

all_stop_words = sorted(set(ENGLISH_STOP_WORDS) | patent_stop_words)

df["abstract"] = df["abstract"].fillna("").str.strip()
df = df[df["abstract"] != ""].copy()
print(f"Remaining patents with valid abstracts: {len(df)}")


vectorizer = TfidfVectorizer(stop_words=all_stop_words,
 ngram_range=(2, 3), min_df=2, max_df = 0.85,
 token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z0-9-]*\b")

tfidf_matrix = vectorizer.fit_transform(df["abstract"])
feature_names = vectorizer.get_feature_names_out()

mean_tfidf = np.asarray(tfidf_matrix.mean(axis=0)).ravel()
doc_freq = np.asarray((tfidf_matrix > 0).sum(axis=0)).ravel()


ranking_df = pd.DataFrame({
    "term": feature_names,
    "mean_tfidf": mean_tfidf,
    "docu_count": doc_freq
}).sort_values(by = "mean_tfidf", ascending = False)
print("\nTop 25 Highest-Scoring Terms:")
print(ranking_df.head(100).to_string(index=False))