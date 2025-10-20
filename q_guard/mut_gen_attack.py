# mutation_generator.py

import json
import os
import copy
from config import paths


def load_mutations(path=paths.MUTATIONS_FILE):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_suggestions(path=paths.SUGGESTIONS_ATTACK_FILE):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def generate_extended_mutations(original_mutations, suggestions):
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

        # Buscar mutación original
        for m in original_mutations:
            if m.get("operationName") != mutation_name:
                continue

            mutated = copy.deepcopy(m)

            # buscar el campo en variables
            found = False

            # 1. Intentar acceso directo (no anidado)
            if field_name in mutated["variables"]:
                # válido si la variable es plana
                mutated["variables"][field_name] = "🧪_IA_SUGGESTED_PAYLOAD"
                mutated["meta"] = "IA"
                extended.append(mutated)
                found = True

            if not found:
                # válido si es una estructura agrupada (dict anidado)
                for group, subfields in mutated["variables"].items():
                    if isinstance(subfields, dict) and field_name in subfields:
                        subfields[field_name] = "🧪_IA_SUGGESTED_PAYLOAD"
                        mutated["meta"] = "IA"
                        extended.append(mutated)
                        found = True
                        break

            if not found:
                print(
                    f"⚠️ No se encontró el campo {field_name} en la mutación {mutation_name}"
                )

    return extended


def save_mutations(mutations, path=paths.MUTATIONS_ATTACK_FILE):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(mutations, f, indent=2, ensure_ascii=False)
    print(f"✅ Nuevas mutaciones IA guardadas en {path} ({len(mutations)} generadas)")


if __name__ == "__main__":
    originals = load_mutations()
    suggestions = load_suggestions()
    extended = generate_extended_mutations(originals, suggestions)
    save_mutations(extended)
