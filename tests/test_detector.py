import os
import tempfile
import unittest
import pandas as pd

from src.text_cleaner import clean_text, normalize_arabic
from src.detector import load_articles, find_cannibalization


class TestCannibalizationDetector(unittest.TestCase):
    def test_arabic_normalization_handles_hamza_and_diacritics(self):
        a = normalize_arabic("إعدادُ المَقالاتِ العَربيّة")
        b = normalize_arabic("اعداد المقالات العربيه")
        self.assertEqual(a, b)

    def test_clean_text_strips_html_and_handles_non_strings(self):
        self.assertEqual(clean_text("<h1>SEO &amp; Content</h1>"), "seo content")
        self.assertEqual(clean_text(None), "")

    def test_load_articles_handles_missing_values_without_crashing(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8") as f:
            f.write("url,title,content\n")
            f.write("https://a.com/1,Good Title,Enough words here to pass the filter easily\n")
            f.write("https://a.com/2,,\n")
            f.write(",Missing URL,Should be dropped completely\n")
            path = f.name
        try:
            df = load_articles(path, min_words=4)
            self.assertEqual(len(df), 1)
            self.assertEqual(df.loc[0, "url"], "https://a.com/1")
        finally:
            os.remove(path)

    def test_detects_overlapping_articles_and_ignores_unrelated(self):
        df = pd.DataFrame([
            {"url": "/a", "title": "WordPress SEO Guide", "content": "xml sitemap robots txt core web vitals speed"},
            {"url": "/b", "title": "WordPress SEO Checklist", "content": "xml sitemap robots txt core web vitals optimization"},
            {"url": "/c", "title": "Docker Networking Basics", "content": "bridge networks containers ports firewall rules"},
        ])
        df["combined_clean"] = (df["title"] + " " + df["content"]).apply(clean_text)
        pairs = find_cannibalization(df, threshold=0.35)
        self.assertEqual(len(pairs), 1)
        self.assertEqual({pairs[0].url_a, pairs[0].url_b}, {"/a", "/b"})


if __name__ == "__main__":
    unittest.main()
