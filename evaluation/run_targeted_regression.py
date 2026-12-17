import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from groq import Groq
from app.core.config import settings
from run_prompt_comparison import run_one, GOLD

DATA_PATH = ROOT / "evaluation" / "synthetic_leads.json"
PROMPT_PATH = ROOT / "prompts" / "qualification_v1.txt"
OUTPUT_PATH = ROOT / "evaluation" / "targeted_regression_results.json"

def main():
    if not settings.GROQ_API_KEY:
        raise RuntimeError("GROQ_API_KEY is missing")

    dataset = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    indexed = {case["id"]: case for case in dataset}

    selected_ids = ["AMB-01", "NOISY-01"]
    cases = [indexed[case_id] for case_id in selected_ids]
    prompt = PROMPT_PATH.read_text(encoding="utf-8")

    client = Groq(
        api_key=settings.GROQ_API_KEY,
        timeout=settings.LLM_TIMEOUT,
        max_retries=1,
    )

    results = []

    print("Targeted regression: Prompt v1")
    print("Cases:", selected_ids)
    print("API calls: 2")

    for index, case in enumerate(cases):
        if index:
            time.sleep(6.5)

        try:
            result = run_one(client, "v1-regression", prompt, case)
        except Exception as exc:
            result = {
                "case_id": case["id"],
                "valid": False,
                "error": str(exc),
            }

        results.append(result)

        print(f"\nCase: {case['id']}")
        print("Valid:", result.get("valid"))
        print("Field results:", json.dumps(
            result.get("field_results", {}),
            indent=2
        ))
        print("Latency (ms):", result.get("latency_ms"))
        if result.get("error"):
            print("Error:", result["error"])

    OUTPUT_PATH.write_text(
        json.dumps(results, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print("\nSaved:", OUTPUT_PATH)
    print("Regression run completed.")

if __name__ == "__main__":
    main()