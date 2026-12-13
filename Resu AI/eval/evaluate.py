"""Small reproducible evaluation entry point for labeled test pairs."""
import argparse
import csv
from pathlib import Path


def precision_recall_at_k(ranked_ids: list[str], relevant_ids: set[str], k: int):
    top_k = ranked_ids[:k]
    relevant_retrieved = len(set(top_k) & relevant_ids)
    precision = relevant_retrieved / k if k else 0.0
    recall = relevant_retrieved / len(relevant_ids) if relevant_ids else 0.0
    return precision, recall


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("csv_file", help="CSV with job_id,candidate_id,relevant")
    parser.add_argument("--k", type=int, nargs="+", default=[5, 10])
    args = parser.parse_args()

    groups = {}
    with Path(args.csv_file).open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            groups.setdefault(row["job_id"], []).append(row)

    print("job_id,precision@k,recall@k,k")
    for k in args.k:
        for job_id, rows in groups.items():
            relevant = {row["candidate_id"] for row in rows if row["relevant"].lower() in {"1", "true", "yes"}}
            ranked = [row["candidate_id"] for row in rows]
            precision, recall = precision_recall_at_k(ranked, relevant, k)
            print(f"{job_id},{precision:.4f},{recall:.4f},{k}")


if __name__ == "__main__":
    main()
