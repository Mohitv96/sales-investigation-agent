import numpy as np
from sentence_transformers import SentenceTransformer

from db import run_query

sql = """
    SELECT
        TO_CHAR(o.order_purchase_timestamp, 'YYYY-MM-01') AS month,
        c.customer_state AS state,
        r.review_score,
        r.review_comment_message AS comment
    FROM orders o
    JOIN customers c     ON o.customer_id = c.customer_id
    JOIN order_reviews r ON o.order_id = r.order_id
    WHERE r.review_score <= 2
      AND r.review_comment_message IS NOT NULL
    ORDER BY r.review_id, r.order_id
"""

comments = run_query(sql)
print("Comments found:", len(comments))

model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
vectors = model.encode(
    comments["comment"].tolist(),
    normalize_embeddings=True,
    show_progress_bar=True,
)

comments.to_pickle("data/comments.pkl")
np.save("data/vectors.npy", vectors)
print("Saved:", vectors.shape)