import json
import sys
import time

from app.clients.llm import ask
from app.core.config import DATA_DIR
from app.services.rag import generate

EVALUATION_DIR = DATA_DIR / "evaluation"
REFUSAL_PHRASES = [
    "only answer questions about gravity falls",
    "archives do not",
    "archives don't",
    "do not have this information",
    "can only",
    "can't provide",
    "cannot provide",
]

def normalize(text: str) -> str:
    return text.lower().replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')

def keyword_coverage(text: str, keywords: list[str]) -> float:
    if not keywords:
        return 0.0
    found = [keyword for keyword in keywords if normalize(keyword) in normalize(text)]
    return len(found) / len(keywords)

def is_refusal(text: str) -> bool:
    return any(phrase in normalize(text) for phrase in REFUSAL_PHRASES)

def evaluate_rag(question: dict) -> dict:
    started = time.perf_counter()
    response = generate(question["question"])
    seconds = time.perf_counter() - started

    hits = [
        rank
        for rank, result in enumerate(response["results"], start=1)
        if result["document_id"] in question["expected_documents"]
        and keyword_coverage(result["content"], question["keywords"]) >= 0.5
    ]
    refused = is_refusal(response["text"]) and not response["cited"]
    return {
        "id": question["id"],
        "category": question["category"],
        "question": question["question"],
        "answer": response["text"],
        "cited": response["cited"],
        "retrieved": [
            {
                "rank": rank,
                "chunk_id": result["id"],
                "distance": round(result["distance"], 4),
                "hit": rank in hits,
            }
            for rank, result in enumerate(response["results"], start=1)
        ],
        "recall": 1.0 if hits else 0.0,
        "reciprocal_rank": 1 / hits[0] if hits else 0.0,
        "coverage": keyword_coverage(response["text"], question["keywords"]),
        "citation_correct": any(number in hits for number in response["cited"]),
        "refusal_correct": refused if question["should_refuse"] else not refused,
        "seconds": round(seconds, 2),
    }

def evaluate_no_rag(question: dict) -> dict:
    started = time.perf_counter()
    text = ask([
        {
            "role": "user",
            "content": question["question"],
        },
    ])
    seconds = time.perf_counter() - started
    return {
        "id": question["id"],
        "category": question["category"],
        "question": question["question"],
        "answer": text,
        "coverage": keyword_coverage(text, question["keywords"]),
        "seconds": round(seconds, 2),
    }

def average(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0

def summarize(results: list[dict], questions: list[dict], no_rag: bool) -> dict:
    should_refuse = {question["id"]: question["should_refuse"] for question in questions}
    answerable = [result for result in results if not should_refuse[result["id"]]]
    summary = {
        "keyword_coverage": average([result["coverage"] for result in answerable]),
        "average_seconds": average([result["seconds"] for result in results]),
    }
    if not no_rag:
        summary["recall_at_5"] = average([result["recall"] for result in answerable])
        summary["mrr"] = average([result["reciprocal_rank"] for result in answerable])
        summary["citation_accuracy"] = average([float(result["citation_correct"]) for result in answerable])
        summary["refusal_accuracy"] = average([float(result["refusal_correct"]) for result in results])
    return summary

def summarize_categories(results: list[dict], no_rag: bool) -> dict:
    categories = {}
    for category in dict.fromkeys(result["category"] for result in results):
        items = [result for result in results if result["category"] == category]
        categories[category] = {
            "questions": len(items),
            "coverage": average([result["coverage"] for result in items]),
        }
        if not no_rag:
            categories[category]["recall_at_5"] = average([result["recall"] for result in items])
            categories[category]["mrr"] = average([result["reciprocal_rank"] for result in items])
            categories[category]["refusal_accuracy"] = average([float(result["refusal_correct"]) for result in items])
    return categories

def print_report(run_name: str, summary: dict, categories: dict) -> None:
    print(f"\nRun: {run_name}")
    for name, value in summary.items():
        print(f"{name:<20} {value:.2f}")
    print(f"\n{'category':<14}" + "".join(f"{name:>18}" for name in next(iter(categories.values()))))
    for category, values in categories.items():
        print(f"{category:<14}" + "".join(f"{value:>18}" if isinstance(value, int) else f"{value:>18.2f}" for value in values.values()))

def main() -> None:
    run_name = sys.argv[1]
    no_rag = "--no-rag" in sys.argv
    questions = json.loads((EVALUATION_DIR / "questions.json").read_text(encoding="utf-8"))

    results = []
    for number, question in enumerate(questions, start=1):
        results.append(evaluate_no_rag(question) if no_rag else evaluate_rag(question))
        print(f"[{number}/{len(questions)}] {question['id']} EVALUATED")

    summary = summarize(results, questions, no_rag)
    categories = summarize_categories(results, no_rag)
    print_report(run_name, summary, categories)

    path = EVALUATION_DIR / "results" / f"{run_name}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(
            {
                "run": run_name,
                "summary": summary,
                "categories": categories,
                "questions": results,
            },
            indent=2,
            ensure_ascii=False,
        ) + "\n",
        encoding="utf-8",
    )
    print(f"\nSAVED {path}")

if __name__ == "__main__":
    main()
