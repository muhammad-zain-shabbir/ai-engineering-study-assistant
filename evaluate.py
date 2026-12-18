"""
Measure how good the search is.
Run:  python evaluate.py
For every test question we check whether the right section appears in the top results.
"""
import json
import sys

from rag_core import Retriever, load_chunks

TEST_FILE = "tests/eval_questions.json"


def score(retriever, items):
    hit1 = hit3 = 0
    reciprocal = 0.0
    missed = []
    for item in items:
        results = retriever.search(item["question"], k=5)
        titles = [c.title for c, _ in results]
        if item["expected_title"] in titles:
            rank = titles.index(item["expected_title"]) + 1
            reciprocal += 1.0 / rank
            hit1 += rank == 1
            hit3 += rank <= 3
        else:
            missed.append(item["question"])
    n = len(items)
    return {"hit@1": hit1 / n, "hit@3": hit3 / n, "MRR": reciprocal / n, "missed": missed}


def main():
    with open(TEST_FILE, "r", encoding="utf-8") as f:
        items = json.load(f)
    chunks = load_chunks()
    print("Test questions: %d | Sections: %d\n" % (len(items), len(chunks)))

    configs = [("keyword only", Retriever(chunks, use_embeddings=False))]
    hybrid = Retriever(chunks, use_embeddings=True)
    if hybrid.embedder is not None:
        configs.append(("hybrid (keyword + meaning)", hybrid))
    else:
        print("Note: 'fastembed' is not available, so only keyword search is tested.\n")

    print("| Method | hit@1 | hit@3 | MRR |")
    print("|---|---|---|---|")
    results = []
    for name, retriever in configs:
        r = score(retriever, items)
        results.append((name, r))
        print("| %s | %.2f | %.2f | %.2f |" % (name, r["hit@1"], r["hit@3"], r["MRR"]))

    for name, r in results:
        if r["missed"]:
            print("\nMissed by %s:" % name)
            for q in r["missed"]:
                print(" -", q)


if __name__ == "__main__":
    sys.exit(main())
