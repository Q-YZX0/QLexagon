# mutation_generator_memory.py

import json
import copy
import os
from config import paths


def load_mutations(path=paths.MUTATIONS_FILE):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_suggestions(path=paths.SUGGESTIONS_FILE):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def generate_from_suggestions(mutations, suggestions):
    extended = []

    for suggestion in suggestions:
        target = suggestion["target"]
        parts = target.split(".")
        if len(parts) >= 2:
            mutation_name = parts[0]
            field_name = parts[-1]
        else:
            print(f"[⚠️] Target mal formado: {target}")
            continue

        for m in mutations:
            if m.get("operationName") != mutation_name:
                continue

            mutated = copy.deepcopy(m)

            found = False

            # 1. Intentar acceso directo (no anidado)
            if field_name in mutated["variables"]:
                mutated["variables"][field_name] = "🧠_IA_MEMORY_PAYLOAD"
                mutated["meta"] = "MEM"
                extended.append(mutated)
                found = True

            # 2. Intentar acceso anidado (por ejemplo, variables["input"]["field"])
            if not found:
                for group, subfields in mutated["variables"].items():
                    if isinstance(subfields, dict) and field_name in subfields:
                        subfields[field_name] = "🧠_IA_MEMORY_PAYLOAD"
                        mutated["meta"] = "MEM"
                        extended.append(mutated)
                        found = True
                        break

            if not found:
                print(
                    f"⚠️ No se encontró el campo {field_name} en la mutación {mutation_name}"
                )

    return extended


def save_mutations(muts, path=paths.MUTATIONS_MEMORY_FILE):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(muts, f, indent=2, ensure_ascii=False)
    print(f"✅ Mutaciones IA desde memoria generadas en {path} ({len(muts)} generadas)")


if __name__ == "__main__":
    mutations = load_mutations()
    suggestions = load_suggestions()
    generated = generate_from_suggestions(mutations, suggestions)
    save_mutations(generated)
