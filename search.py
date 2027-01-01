import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer

comments = pd.read_pickle("data/comments.pkl")
vectors = np.load("data/vectors.npy")
model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")


def search_reviews(topic, month, state):
    """Find the 10 low-rated comments closest in meaning to a topic."""
    topic_vector = model.encode(topic, normalize_embeddings=True)

    table = comments.copy()
    table["score"] = (vectors @ topic_vector).round(2)

    table = table[(table["month"] == month) & (table["state"] == state)]
    table = table.sort_values("score", ascending=False)
    return table[["score", "review_score", "comment"]].head(10)


if __name__ == "__main__":
    result = search_reviews("postal strike", "2018-03-01", "RJ")
    print(result.to_string(index=False))