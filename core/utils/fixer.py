import json, os
import re
from config import paths


def extract_real_operation_name(query: str) -> str:
    """
    Extrae el nombre real de la operación desde el string GraphQL.
    Ej: 'mutation verifyOtp($input: ...) {' → devuelve 'verifyOtp'
    """
    match = re.search(r"(mutation|query)\s+([a-zA-Z0-9_]+)\s*\(", query)
    if match:
        return match.group(2)
    return "unknown_operation"


def fix_operation_names(mutations):
    fixed = []
    changed = 0

    for entry in mutations:
        original_name = entry.get("operationName", "unknown")
        query = entry.get("query", "")
        real_name = extract_real_operation_name(query)

        if real_name != original_name:
            changed += 1
            entry["operationName"] = real_name

        fixed.append(entry)

    return fixed, changed


def fixer_main(item):
    if not os.path.exists(item):
        print(f"❌ No se encontró el archivo: {item}")
        return

    with open(item, "r", encoding="utf-8") as f:
        mutations = json.load(f)

    fixed_mutations, changed = fix_operation_names(mutations)

    with open(paths.MUTATIONS_FILE_FIXED, "w", encoding="utf-8") as f:
        json.dump(fixed_mutations, f, indent=2, ensure_ascii=False)

    print(f"✅ Archivo corregido guardado en: {paths.MUTATIONS_FILE_FIXED}")
    print(f"🔄 Se corrigieron {changed} operationName(s).")
    print(f"📌 Total de mutaciones procesadas: {len(fixed_mutations)}")
    return True
