# strategic_recommender.py

import json
import re
from config import paths


def load_findings(path=paths.FIELD_FINDING):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_schema_fields(path=paths.SCHEMA_GRAPHQL):
    fields = {}
    current_input = None
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line.startswith("input"):
                current_input = line.split()[1]
            elif line.startswith("type") or line.startswith("}"):
                current_input = None
            elif current_input and ":" in line:
                field, typ = [x.strip() for x in line.split(":", 1)]
                fields[f"{current_input}.{field}"] = typ
    return fields


def rank_fields(findings, schema_fields):
    field_scores = []

    for field, levels in findings.items():
        score = 0
        severity_flags = []
        if "critical" in levels:
            score += 100
            severity_flags.append("critical")
        if "warning" in levels:
            score += 50
            severity_flags.append("warning")

        inferred_type = "Unknown"
        for key in schema_fields:
            if field.endswith(key.split(".")[-1]):
                inferred_type = schema_fields[key]
                break

        field_scores.append(
            {
                "field": field,
                "score": score,
                "type": inferred_type,
                "severity": severity_flags,
            }
        )

    return sorted(field_scores, key=lambda x: x["score"], reverse=True)


def print_ranked(fields):
    print("📌 Objetivos priorizados por riesgo simbólico:\n")
    for f in fields:
        print(
            f"[{', '.join(f['severity'])}] {f['field']}  ({f['type']}) → score: {f['score']}"
        )


if __name__ == "__main__":
    findings = load_findings()
    schema_fields = load_schema_fields()
    ranked = rank_fields(findings, schema_fields)
    print_ranked(ranked)
