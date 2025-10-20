import json
import re
from config import paths


def load_tree(path=paths.SYMBOLIC_TREE_FILE):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def extract_keywords(name):
    return set(re.findall(r"[a-zA-Z]+", name.lower()))


def suggest_related_fields(tree):
    suggestions = []

    mutation_fields = {}
    for mutation, data in tree["Mutation"].items():
        keywords = extract_keywords(mutation)
        for field, meta in data["input"].items():
            key = f"{mutation}.{field}"
            mutation_fields[key] = {
                "keywords": keywords | extract_keywords(field),
                "severity": meta.get("severity", "ok"),
                "type": meta.get("type", "Unknown"),
                "mutation": mutation,
                "field": field,
            }

    # Buscar campos relacionados por similitud simbólica
    for k1, meta1 in mutation_fields.items():
        if meta1["severity"] != "critical":
            continue

        for k2, meta2 in mutation_fields.items():
            if k1 == k2:
                continue

            score = len(meta1["keywords"] & meta2["keywords"])
            if score >= 1 and meta2["severity"] == "ok":
                suggestions.append(
                    {
                        "source": k1,
                        "target": k2,
                        "shared_symbols": list(meta1["keywords"] & meta2["keywords"]),
                        "target_type": meta2["type"],
                        "reason": f"Simbolismo compartido con campo crítico",
                        "recommended_action": f"Fuzz {k2} similar a {k1}",
                    }
                )

    return suggestions


def save_suggestions(suggestions, path=paths.SUGGESTIONS_ATTACK_FILE):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(suggestions, f, indent=2, ensure_ascii=False)
    print(f"✅ Sugerencias de ataque simbólico guardadas en {path}")


def print_summary(suggestions):
    print("\n📌 Recomendaciones simbólicas IA:")
    for s in suggestions:
        print(f"[🔁] {s['target']} ← similar a {s['source']} → ({s['reason']})")


if __name__ == "__main__":
    tree = load_tree()
    suggestions = suggest_related_fields(tree)
    save_suggestions(suggestions)
    print_summary(suggestions)
