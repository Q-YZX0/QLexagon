# memory_suggester.py

import json
import os
import re
from config import paths

MEMORY_PATH = paths.MEMORY_FILE
TREE_PATH = paths.SYMBOLIC_TREE_FILE
OUTPUT_PATH = paths.SUGGESTIONS_FILE


def extract_keywords(name):
    return set(re.findall(r"[a-zA-Z]+", name.lower()))


def load_memory():
    if not os.path.exists(MEMORY_PATH):
        return {}
    with open(MEMORY_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def load_symbolic_tree():
    if not os.path.exists(TREE_PATH):
        return {}
    with open(TREE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def suggest_from_memory(memory, tree):
    suggestions = []
    critical_fields = []
    for k, v in memory.items():
        if v["severity_counts"]["critical"] > 0:
            # Evitar redundancia como mutation.mutation.field
            parts = k.split(".")
            if len(parts) >= 3 and parts[0] == parts[1]:
                cleaned_key = ".".join([parts[0], parts[-1]])
                critical_fields.append(cleaned_key)
            else:
                critical_fields.append(k)

    known = set(memory.keys())

    all_fields = []
    for mutation, data in tree["Mutation"].items():
        for field, meta in data["input"].items():
            full = f"{mutation}.{field}"
            all_fields.append(
                {
                    "name": full,
                    "type": meta["type"],
                    "severity": meta.get("severity", "ok"),
                    "keywords": extract_keywords(full),
                }
            )

    for target in all_fields:
        if target["name"] in known:
            continue  # ya está atacado

        for source_name in critical_fields:
            source_keywords = extract_keywords(source_name)
            shared = target["keywords"] & source_keywords
            if len(shared) >= 1:
                suggestions.append(
                    {
                        "source": source_name,
                        "target": target["name"],
                        "type": target["type"],
                        "shared_symbols": list(shared),
                        "reason": "Similar a campo con historial crítico",
                        "suggested_action": f"Fuzz {target['name']} por similitud con {source_name}",
                    }
                )
                break  # solo una coincidencia fuerte por campo

    return suggestions


def save_suggestions(suggestions):
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(suggestions, f, indent=2, ensure_ascii=False)
    print(
        f"🧠 Sugerencias IA simbólicas guardadas en {OUTPUT_PATH} ({len(suggestions)} sugeridas)"
    )


def print_summary(suggestions):
    print("\n📌 Sugerencias IA basadas en memoria:")
    for s in suggestions:
        print(f"[🔁] {s['target']} ← relacionado con {s['source']} → ({s['reason']})")


if __name__ == "__main__":
    memory = load_memory()
    tree = load_symbolic_tree()
    suggestions = suggest_from_memory(memory, tree)
    save_suggestions(suggestions)
    print_summary(suggestions)
    if not suggestions:
        print("⚠️ No se generaron sugerencias IA. Posibles causas:")
        print("- No hay campos con severidad crítica en memory.json.")
        print("- Todos los campos similares ya fueron atacados.")
        print("- El árbol simbólico no contiene mutaciones relevantes.")
