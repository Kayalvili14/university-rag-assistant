
import json
import argparse
import time

from pathlib import Path

from retriever import retrieve, collection
from rag import ask_question


BASE_DIR = Path(__file__).resolve().parent


def evaluate(document_id, generate_answers=False):

    records = collection.get(
    where={"document_id": document_id},
    include=[]
    )

    if not records["ids"]:
        raise ValueError(
          "Invalid document ID or no indexed chunks found."
    )

    with open(
        BASE_DIR / "evaluation" / "questions.json",
        encoding="utf-8"
    ) as file:
        dataset = json.load(file)

    results = []
    hits = []
    reciprocal_ranks = []

    for item in dataset:

        question = item["question"]
        expected_pages = item["expected_pages"]

        start = time.perf_counter()

        retrieved = retrieve(
            question,
            top_k=3,
            document_id=document_id
        )

        retrieval_time = time.perf_counter() - start

        pages = [
            metadata["page"]
            for metadata in retrieved["metadatas"][0]
        ]

        distances = retrieved["distances"][0]

        best_distance = (
            float(distances[0])
            if distances else None
        )

        answerable = bool(expected_pages)

        rank = next(
            (
                i for i, page in enumerate(pages, start=1)
                if page in expected_pages
            ),
            0
        )

        if answerable:
            hits.append(int(rank > 0))

            reciprocal_ranks.append(
                1 / rank if rank else 0
            )

        result = {
            "question": question,
            "answerable": answerable,
            "expected_answer": item["expected_answer"],
            "expected_pages": expected_pages,
            "retrieved_pages": pages,
            "first_relevant_rank": rank,
            "best_distance": best_distance,
            "retrieval_seconds": round(retrieval_time, 3)
        }

        if generate_answers:

            start = time.perf_counter()

            answer, sources = ask_question(
                question,
                document_id=document_id
            )

            result["generated_answer"] = answer
            result["sources"] = sources

            result["response_seconds"] = round(
                time.perf_counter() - start, 3
            )

        results.append(result)

        print("\nQuestion:", question)
        print("Expected pages:", expected_pages)
        print("Retrieved pages:", pages)
        print("Best distance:", best_distance)
        print("Retrieval time:", round(retrieval_time, 3))

    hit_rate = sum(hits) / len(hits) if hits else 0

    mrr = (
        sum(reciprocal_ranks) / len(reciprocal_ranks)
        if reciprocal_ranks else 0
    )

    print("\n--- EVALUATION SUMMARY ---")
    print(f"Hit Rate@3: {hit_rate:.2%}")
    print(f"MRR@3: {mrr:.3f}")

    print("\n--- THRESHOLD EXPERIMENT ---")

    for threshold in [0.4, 0.5, 0.6, 0.65, 0.7, 0.8]:

        accepted = [
            result["best_distance"] is not None
            and result["best_distance"] <= threshold
            for result in results
        ]

        positives = sum(
            flag and result["answerable"]
            for flag, result in zip(accepted, results)
        )

        negatives = sum(
            not flag and not result["answerable"]
            for flag, result in zip(accepted, results)
        )

        print(
            f"Threshold {threshold}: "
            f"Answerable accepted = {positives}, "
            f"Unanswerable rejected = {negatives}"
        )

    report = {
        "hit_rate_at_3": hit_rate,
        "mrr_at_3": mrr,
        "results": results
    }

    with open(
        BASE_DIR / "evaluation" / "results.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(report, file, indent=4)

    print("\nReport saved to evaluation/results.json")


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument("document_id")

    parser.add_argument(
        "--answers",
        action="store_true"
    )

    args = parser.parse_args()

    evaluate(args.document_id, args.answers)
