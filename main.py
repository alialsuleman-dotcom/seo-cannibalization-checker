import argparse
import sys
from src.detector import load_articles, find_cannibalization, export_report


def parse_args():
    parser = argparse.ArgumentParser(
        description="Detect keyword cannibalization candidates across blog articles."
    )
    parser.add_argument("--input", required=True, help="Path to CSV file (url, title, content)")
    parser.add_argument("--output", default="", help="Optional output CSV path for flagged pairs")
    parser.add_argument("--threshold", type=float, default=0.45, help="Cosine similarity threshold (0-1)")
    parser.add_argument("--min-words", type=int, default=5, help="Skip thin pages below this word count")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    df = load_articles(args.input, min_words=args.min_words)
    pairs = find_cannibalization(df, threshold=args.threshold)

    print(f"Loaded {len(df)} valid articles from {args.input}")
    print(f"Found {len(pairs)} overlapping pairs (threshold >= {args.threshold:.2f})")
    print("-" * 72)

    for p in pairs:
        print(f"[{p.similarity:.2f}] {p.url_a}  <-->  {p.url_b}")
        print(f"       A: {p.title_a}")
        print(f"       B: {p.title_b}")

    if args.output:
        export_report(pairs, args.output)
        print("-" * 72)
        print(f"Report saved to {args.output}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
