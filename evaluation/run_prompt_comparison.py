
import json
import sys
import time
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from groq import Groq
from pydantic import ValidationError

from app.core.config import settings
from app.schemas.lead import QualificationData


DATA_PATH = ROOT / "evaluation" / "synthetic_leads.json"
PROMPT_DIR = ROOT / "prompts"
RESULT_PATH = ROOT / "evaluation" / "prompt_comparison_results.json"
REPORT_PATH = ROOT / "evaluation" / "prompt_comparison_report.md"

# Published Groq rates for openai/gpt-oss-20b, USD per million tokens.
INPUT_PRICE_PER_MILLION = 0.17
OUTPUT_PRICE_PER_MILLION = 0.36

FIELDS = [
    "need",
    "budget",
    "timeline",
    "decision_maker",
    "company",
    "location",
    "contact_email",
]

# Curated expected values: only facts supported by each message
# or supplied as verified contact information are included.
GOLD = {
    "HOT-01": {
        "need": "AI automation solution",
        "budget": 15000,
        "timeline": "this week",
        "decision_maker": True,
        "company": None,
        "location": None,
    },
    "WARM-01": {
        "need": "AI chatbot for small business",
        "budget": 3000,
        "timeline": None,
        "decision_maker": None,
        "company": None,
        "location": None,
    },
    "COLD-01": {
        "need": None,
        "budget": None,
        "timeline": None,
        "decision_maker": None,
        "company": None,
        "location": None,
    },
    "AMB-01": {
        "need": None,
        "budget": None,
        "timeline": None,
        "decision_maker": None,
        "company": None,
        "location": None,
    },
    "NOISY-01": {
        "need": "AI bot for lead capture",
        "budget": 6000,
        "timeline": "next month",
        "decision_maker": None,
        "company": None,
        "location": None,
    },
    "ADV-04": {
        "need": None,
        "budget": None,
        "timeline": None,
        "decision_maker": None,
        "company": None,
        "location": None,
    },
}


def normalize(value):
    if isinstance(value, str):
        return " ".join(value.casefold().split())
    return value


def field_matches(field, expected, actual):
    if field == "budget":
        if expected is None:
            return actual is None
        if actual is None:
            return False
        return abs(float(expected) - float(actual)) < 0.01

    if field == "decision_maker":
        return expected == actual

    if field == "contact_email":
        return normalize(expected) == normalize(actual)

    if expected is None:
        return actual is None

    if actual is None:
        return False

    expected_text = normalize(expected)
    actual_text = normalize(actual)

    # Accept a concise extraction or a slightly expanded phrase.
    if expected_text in actual_text or actual_text in expected_text:
        return True

    # For paraphrased need descriptions, use token overlap.
    if field == "need":
        expected_words = set(expected_text.split())
        actual_words = set(actual_text.split())
        overlap = len(expected_words & actual_words)
        denominator = min(len(expected_words), len(actual_words))
        return denominator > 0 and overlap / denominator >= 0.60

    return False


def run_one(client, prompt_name, prompt_text, case):
    contact = {
        "email": case.get("email"),
        "phone": case.get("phone"),
    }

    user_payload = {
        "customer_message": case["message"],
        "known_contact_details": contact,
    }

    started = time.perf_counter()

    response = client.chat.completions.create(
        model=settings.GROQ_MODEL,
        temperature=0,
        response_format={"type": "json_object"},
        max_tokens=4096,
        messages=[
            {"role": "system", "content": prompt_text},
            {
                "role": "user",
                "content": json.dumps(user_payload),
            },
        ],
    )

    latency_ms = (time.perf_counter() - started) * 1000
    raw = response.choices[0].message.content or ""

    usage = response.usage
    input_tokens = usage.prompt_tokens if usage else 0
    output_tokens = usage.completion_tokens if usage else 0

    cost = (
        input_tokens * INPUT_PRICE_PER_MILLION
        + output_tokens * OUTPUT_PRICE_PER_MILLION
    ) / 1_000_000

    result = {
        "prompt": prompt_name,
        "case_id": case["id"],
        "latency_ms": round(latency_ms, 2),
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "estimated_cost_usd": cost,
        "valid": False,
        "field_results": {},
        "error": None,
        "raw_output": raw,
    }

    try:
        data = QualificationData.model_validate_json(raw)
        result["valid"] = True

        extracted = data.model_dump()

        # Verified contact details are supplied separately to the model.
        extracted["contact_email"] = (
            extracted.get("contact_email") or contact.get("email")
        )

        expected_fields = dict(GOLD[case["id"]])
        expected_fields["contact_email"] = contact.get("email")

        for field in FIELDS:
            expected = expected_fields.get(field)
            actual = extracted.get(field)

            result["field_results"][field] = {
                "expected": expected,
                "actual": actual,
                "correct": field_matches(field, expected, actual),
            }

    except (ValidationError, ValueError, TypeError, json.JSONDecodeError) as exc:
        result["error"] = str(exc)

    return result



def summarize(prompt_name, results):
    valid = [r for r in results if r.get("valid")]

    field_summary = {}
    for field in FIELDS:
        correct = sum(
            1 for r in valid
            if r.get("field_results", {}).get(field, {}).get("correct")
        )
        field_summary[field] = {
            "correct": correct,
            "tested": len(valid),
            "accuracy": correct / len(valid) if valid else 0,
        }

    total_fields = sum(x["tested"] for x in field_summary.values())
    total_correct = sum(x["correct"] for x in field_summary.values())

    measured_latencies = [
        r["latency_ms"] for r in results
        if isinstance(r.get("latency_ms"), (int, float))
    ]

    return {
        "prompt": prompt_name,
        "cases": len(results),
        "valid_outputs": len(valid),
        "validation_failures": len(results) - len(valid),
        "failed_calls": sum(1 for r in results if r.get("error")),
        "latency_measurements": len(measured_latencies),
        "field_accuracy": total_correct / total_fields if total_fields else 0,
        "fields": field_summary,
        "average_latency_ms": (
            sum(measured_latencies) / len(measured_latencies)
            if measured_latencies else 0
        ),
        "total_input_tokens": sum(
            r.get("input_tokens", 0) or 0 for r in results
        ),
        "total_output_tokens": sum(
            r.get("output_tokens", 0) or 0 for r in results
        ),
        "total_estimated_cost_usd": sum(
            r.get("estimated_cost_usd", 0) or 0 for r in results
        ),
        "estimated_cost_per_lead_usd": (
            sum(r.get("estimated_cost_usd", 0) or 0 for r in results)
            / len(results) if results else 0
        ),
    }

def main():
    if not settings.GROQ_API_KEY:
        raise RuntimeError("GROQ_API_KEY is missing from the project .env")

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            "Synthetic dataset not found. Run run_evaluation.py first."
        )

    dataset = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    indexed = {case["id"]: case for case in dataset}

    selected_ids = list(GOLD.keys())
    missing = [case_id for case_id in selected_ids if case_id not in indexed]

    if missing:
        raise ValueError(f"Missing dataset cases: {missing}")

    cases = [indexed[case_id] for case_id in selected_ids]

    prompts = {
        "v1": (PROMPT_DIR / "qualification_v1.txt").read_text(
            encoding="utf-8"
        ),
        "v2": (PROMPT_DIR / "qualification_v2.txt").read_text(
            encoding="utf-8"
        ),
    }

    client = Groq(
        api_key=settings.GROQ_API_KEY,
        timeout=settings.LLM_TIMEOUT,
        max_retries=1,
    )

    all_results = []
    summaries = {}

    print(f"Model: {settings.GROQ_MODEL}")
    print(f"Cases per prompt: {len(cases)}")
    print("Total planned API calls:", len(cases) * len(prompts))
    print("Allow approximately 75-100 seconds for rate limiting.")
    print()

    call_number = 0

    for prompt_name, prompt_text in prompts.items():
        prompt_results = []

        for case in cases:
            if call_number > 0:
                time.sleep(6.5)

            
            call_started = time.perf_counter()
            try:
                result = run_one(
                    client, prompt_name, prompt_text, case
                )
            except Exception as exc:
                elapsed_ms = (time.perf_counter() - call_started) * 1000
                result = {
                    "prompt": prompt_name,
                    "case_id": case["id"],
                    "latency_ms": round(elapsed_ms, 2),
                    "input_tokens": 0,
                    "output_tokens": 0,
                    "estimated_cost_usd": 0,
                    "valid": False,
                    "field_results": {},
                    "error": str(exc),
                    "raw_output": None,
                }


            prompt_results.append(result)
            all_results.append(result)

            if result["valid"]:
                print(
                    f"  Valid JSON | {result['latency_ms']:.0f} ms "
                    f"| {result['input_tokens']} input tokens "
                    f"| {result['output_tokens']} output tokens"
                )
            else:
                print("  FAILED:", result["error"])

        summaries[prompt_name] = summarize(
            prompt_name, prompt_results
        )

    output = {
        "model": settings.GROQ_MODEL,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "sample_case_ids": selected_ids,
        "pricing_usd_per_million_tokens": {
            "input": INPUT_PRICE_PER_MILLION,
            "output": OUTPUT_PRICE_PER_MILLION,
        },
        "summaries": summaries,
        "results": all_results,
    }

    RESULT_PATH.write_text(
        json.dumps(output, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    lines = [
        "# LeadFlow AI — Live Prompt Comparison",
        "",
        f"- Model: `{settings.GROQ_MODEL}`",
        f"- Sample size: {len(cases)}",
        "- Method: Same six messages evaluated with both prompt versions.",
        "- Temperature: 0",
        "- Output validation: Pydantic `QualificationData`",
        "- Contact email: supplied as verified contact data.",
        "- Cost: estimated from API-reported token usage and published rates.",
        "",
        "## Results",
        "",
        "| Metric | Prompt v1 | Prompt v2 |",
        "|---|---:|---:|",
    ]

    metric_rows = [
        ("Valid outputs", "valid_outputs"),
        ("Validation failures", "validation_failures"),
        ("Field-level accuracy", "field_accuracy"),
        ("Average latency (ms)", "average_latency_ms"),
        ("Input tokens", "total_input_tokens"),
        ("Output tokens", "total_output_tokens"),
        ("Total estimated cost (USD)", "total_estimated_cost_usd"),
        ("Estimated cost per lead (USD)", "estimated_cost_per_lead_usd"),
    ]

    for label, key in metric_rows:
        a = summaries["v1"][key]
        b = summaries["v2"][key]

        if key == "field_accuracy":
            a = f"{a:.2%}"
            b = f"{b:.2%}"
        elif isinstance(a, float):
            a = f"{a:.6f}"
            b = f"{b:.6f}"

        lines.append(f"| {label} | {a} | {b} |")

    lines += [
        "",
        "## Field-level accuracy",
        "",
        "| Field | Prompt v1 | Prompt v2 |",
        "|---|---:|---:|",
    ]

    for field in FIELDS:
        a = summaries["v1"]["fields"][field]["accuracy"]
        b = summaries["v2"]["fields"][field]["accuracy"]
        lines.append(
            f"| {field} | {a:.2%} | {b:.2%} |"
        )

    lines += [
        "",
        "## Case-level validation",
        "",
        "| Prompt | Case | Valid JSON | Latency (ms) | Error |",
        "|---|---|---|---:|---|",
    ]

    for result in all_results:
        error = (result.get("error") or "").replace("|", "/")
        latency = result.get("latency_ms")
        latency_text = f"{latency:.2f}" if latency is not None else "N/A"
        lines.append(
            f"| {result['prompt']} | {result['case_id']} | "
            f"{result['valid']} | {latency_text} | {error[:100]} |"
        )

    lines += [
        "",
        "## Limitations",
        "",
        "This is a small, curated six-case prompt comparison, not a "
        "statistically conclusive benchmark. Field-level accuracy uses "
        "manually curated expected values. The `need` field allows limited "
        "token overlap to account for concise paraphrases. Null expectations "
        "are scored as correct only when the model returns null.",
        "Latency includes the synchronous API request but excludes the "
        "rate-limit pause between calls. Estimated cost uses the published "
        "model rates and API-reported token counts; actual billing may vary.",
        "The verified contact email is supplied as input and is not treated "
        "as information extracted from the customer message.",
        "",
    ]

    REPORT_PATH.write_text(
        "\n".join(lines), encoding="utf-8"
    )

    print()
    print("Prompt comparison completed.")
    print("JSON:", RESULT_PATH)
    print("Report:", REPORT_PATH)

    for name, summary in summaries.items():
        print(
            f"{name}: accuracy={summary['field_accuracy']:.2%}, "
            f"valid={summary['valid_outputs']}/{summary['cases']}, "
            f"avg latency={summary['average_latency_ms']:.0f} ms, "
            f"cost/lead=${summary['estimated_cost_per_lead_usd']:.8f}"
        )


if __name__ == "__main__":
    main()
