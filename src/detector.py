from dataclasses import dataclass
from typing import List
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.text_cleaner import clean_text


@dataclass
class CannibalizationPair:
    url_a: str
    title_a: str
    url_b: str
    title_b: str
    similarity: float


def load_articles(csv_path: str, min_words: int = 5) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    required = {"url", "title", "content"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing required CSV columns: {sorted(missing)}")

    # Drop rows with missing URLs; fill missing titles/content to avoid crashing on messy CMS exports.
    df = df.dropna(subset=["url"]).copy()
    df["title"] = df["title"].fillna("").astype(str)
    df["content"] = df["content"].fillna("").astype(str)

    # Weight title twice because H1/title overlap is a stronger cannibalization signal than body text.
    df["combined_clean"] = (
        df["title"].apply(clean_text)
        + " "
        + df["title"].apply(clean_text)
        + " "
        + df["content"].apply(clean_text)
    ).str.strip()

    word_counts = df["combined_clean"].str.split().str.len()
    df = df[word_counts >= min_words].reset_index(drop=True)
    return df


def find_cannibalization(
    df: pd.DataFrame, threshold: float = 0.45
) -> List[CannibalizationPair]:
    if len(df) < 2:
        return []

    # Avoid English-only stop_words so Arabic articles are not stripped or misweighted.
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1)
    tfidf_matrix = vectorizer.fit_transform(df["combined_clean"])
    sim_matrix = cosine_similarity(tfidf_matrix)

    pairs: List[CannibalizationPair] = []
    n = len(df)
    for i in range(n):
        for j in range(i + 1, n):
            score = float(sim_matrix[i, j])
            if score >= threshold:
                pairs.append(
                    CannibalizationPair(
                        url_a=df.loc[i, "url"],
                        title_a=df.loc[i, "title"],
                        url_b=df.loc[j, "url"],
                        title_b=df.loc[j, "title"],
                        similarity=round(score, 4),
                    )
                )

    pairs.sort(key=lambda p: p.similarity, reverse=True)
    return pairs


def export_report(pairs: List[CannibalizationPair], output_path: str) -> None:
    rows = [
        {
            "url_a": p.url_a,
            "title_a": p.title_a,
            "url_b": p.url_b,
            "title_b": p.title_b,
            "similarity": p.similarity,
        }
        for p in pairs
    ]
    pd.DataFrame(rows).to_csv(output_path, index=False, encoding="utf-8-sig")
