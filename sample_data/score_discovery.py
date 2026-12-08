"""
Score DataPilot's discovery output against ground_truth.json.

Option A - score a saved response (JSON from POST /api/v1/discovery):
    python score_discovery.py --findings discovery.json

Option B - run end to end against a local backend (uvicorn on :8000):
    pip install requests
    python score_discovery.py --run restaurant_sales.csv --max-findings 15

Matching rule: a planted pattern counts as FOUND if some finding mentions all of its
required columns (exact column-name match). The finding type is reported but is only a
soft check. A finding that mentions a decoy column (pure noise) counts as a false positive,
except data_quality findings, which are not penalised.
NOTE: written from the README's API description; adjust field names if your response differs.
"""
import argparse
import json


def load_findings(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return data.get("findings", data)


def run_backend(csv_path, max_findings, base="http://localhost:8000"):
    import requests
    with open(csv_path, "rb") as f:
        r = requests.post(f"{base}/api/v1/datasets/upload", files={"file": (csv_path, f, "text/csv")})
    r.raise_for_status()
    dataset_id = r.json()["dataset_id"]
    r = requests.post(f"{base}/api/v1/discovery", json={"dataset_id": dataset_id, "max_findings": max_findings})
    r.raise_for_status()
    data = r.json()
    with open("discovery.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print("Saved discovery.json")
    return data["findings"]


def score(findings, truth):
    results = []
    for p in truth["planted"]:
        need = set(p["required_columns"])
        hit = None
        for f in findings:
            cols = set(f.get("columns", []))
            if p["type"] == "data_quality" and f.get("type") != "data_quality":
                continue  # quality patterns must come from a data_quality finding
            if need.issubset(cols) or (p.get("min_match") and len(need & cols) >= p["min_match"]):
                hit = f
                if f.get("type") == p["type"]:
                    break
        results.append((p, hit))

    decoys = set(truth["decoy_columns"])
    false_pos = [f for f in findings
                 if f.get("type") != "data_quality" and decoys & set(f.get("columns", []))]

    found = [r for r in results if r[1]]
    print(f"\nPlanted patterns found: {len(found)} / {len(results)}")
    for p, hit in results:
        mark = "FOUND  " if hit else "MISSED "
        extra = ""
        if hit:
            extra = f" -> {hit.get('id')} ({hit.get('type')})"
            if hit.get("type") != p["type"]:
                extra += f"  [type differs, expected {p['type']}]"
        print(f"  {mark}{p['id']}: {p['name']}{extra}")

    print(f"\nFindings returned: {len(findings)}")
    print(f"False positives (noise columns): {len(false_pos)}")
    for f in false_pos:
        print(f"  - {f.get('id')}: {f.get('title')}")
    print(f"\nRecall: {len(found)}/{len(results)} = {len(found)/len(results):.0%}")
    non_dq = [f for f in findings if f.get("type") != "data_quality"]
    if non_dq:
        print(f"Noise rate among non-quality findings: {len(false_pos)}/{len(non_dq)} = {len(false_pos)/len(non_dq):.0%}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--findings")
    ap.add_argument("--run")
    ap.add_argument("--max-findings", type=int, default=15)
    ap.add_argument("--truth", default="ground_truth.json")
    a = ap.parse_args()
    with open(a.truth, encoding="utf-8") as f:
        truth = json.load(f)
    if a.run:
        fs = run_backend(a.run, a.max_findings)
    elif a.findings:
        fs = load_findings(a.findings)
    else:
        ap.error("give --findings FILE or --run CSV")
    score(fs, truth)
