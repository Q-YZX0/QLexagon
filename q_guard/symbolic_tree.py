# symbolic_tree_builder.py

import json
from collections import defaultdict
from config import paths


def load_findings(path=paths.FIELD_FINDING):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_schema_fields(path=paths.SCHEMA_GRAPHQL):
    tree = defaultdict(lambda: defaultdict(dict))
    current_input = None
    current_op = None

    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()

            if line.startswith("type Mutation"):
                current_op = "Mutation"

            elif "(" in line and ":" in line and current_op == "Mutation":
                mutation_name = line.split("(")[0].strip()
                raw_input = line.split("(")[1].split(")")[0].strip()
                input_type = raw_input.split(":")[-1].replace("!", "").strip()
                tree["Mutation"][mutation_name]["input_type"] = input_type
                tree["Mutation"][mutation_name]["input"] = {}

            elif line.startswith("input"):
                current_input = line.split()[1]

            elif line.startswith("}") or line.startswith("type"):
                current_input = None

            elif current_input and ":" in line:
                field, typ = [x.strip() for x in line.split(":", 1)]
                for mutation, data in tree["Mutation"].items():
                    if data.get("input_type") == current_input:
                        data["input"][field] = {"type": typ, "severity": "ok"}

    return tree


def apply_findings_to_tree(tree, findings):
    for full_field, levels in findings.items():
        parts = full_field.split(".")
        if len(parts) != 2:
            continue
        mutation, field = parts
        if mutation in tree["Mutation"]:
            if field in tree["Mutation"][mutation]["input"]:
                if "critical" in levels:
                    tree["Mutation"][mutation]["input"][field]["severity"] = "critical"
                elif "warning" in levels:
                    tree["Mutation"][mutation]["input"][field]["severity"] = "warning"


def save_tree(tree, path=paths.SYMBOLIC_TREE_FILE):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(tree, f, indent=2, ensure_ascii=False)
    print(f"✅ Árbol simbólico guardado en {path}")


if __name__ == "__main__":
    findings = load_findings()
    tree = load_schema_fields()
    apply_findings_to_tree(tree, findings)
    save_tree(tree)
