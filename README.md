# seo-cannibalization-checker

A small CLI tool that scans exported blog articles (CSV) and flags pairs of pages competing for the same search intent (keyword cannibalization) using TF-IDF and cosine similarity.

## Why I built this

When managing sites with 150+ articles in Arabic and English, writers frequently end up publishing two posts that cover the same query from slightly different angles. Manually cross-checking spreadsheets in Excel stopped scaling once a blog passed ~80 URLs. I wrote this script to surface obvious overlaps quickly before deciding which URLs to merge or redirect.

## Local setup

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

Input CSV must contain `url`, `title`, and `content` columns.

```bash
python main.py --input data/sample_articles.csv --threshold 0.30 --output report.csv
```

### Example terminal output

```text
Loaded 6 valid articles from data/sample_articles.csv
Found 2 overlapping pairs (threshold >= 0.30)
------------------------------------------------------------------------
[0.53] https://example.com/blog/arabic-seo-guide  <-->  https://example.com/blog/seo-arabic-websites
       A: دليل تحسين محركات البحث للمواقع العربية
       B: تحسين محركات البحث للمواقع العربية خطوة بخطوة
[0.48] https://example.com/blog/technical-seo-checklist  <-->  https://example.com/blog/wordpress-technical-seo-guide
       A: Technical SEO Checklist for WordPress Sites
       B: WordPress Technical SEO Guide and Checklist
```

## Running tests

```bash
pytest -v
# or without pytest:
python -m unittest discover -s tests -v
```

## Known Limitations

- Lexical matching only: TF-IDF catches shared terms and bigrams, but it misses semantic cannibalization where two articles use completely different synonyms for the same topic. I plan to add an optional `sentence-transformers` backend later, though TF-IDF is much faster on low-RAM laptops.
- Very long pillar pages (3,000+ words) dilute term weights compared to short 500-word posts, which can push true overlaps below the default `0.45` threshold.
- Does not pull Google Search Console impression data yet, so it flags content overlap rather than confirmed ranking splits.
