# schema_parser.py

import json
from collections import defaultdict
import os
from config import paths

INTROSPECTION_FILE = paths.INTROSPECTION_FILE
OUTPUT_FILE = paths.SYMBOLIC_TREE_FILE


def load_introspection():
    if not os.path.exists(INTROSPECTION_FILE):
        raise FileNotFoundError(f"No se encontró {INTROSPECTION_FILE}")
    with open(INTROSPECTION_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
        return data["data"]["__schema"]


def get_input_type_name(field):
    t = field["type"]
    while t.get("ofType"):
        t = t["ofType"]
    return t.get("name")


def build_tree(schema):
    tree = defaultdict(lambda: defaultdict(dict))

    # Obtener todos los tipos de entrada
    input_types = {
        t["name"]: t["inputFields"]
        for t in schema["types"]
        if t["kind"] == "INPUT_OBJECT" and t.get("inputFields")
    }

    # Buscar el objeto Mutation
    mutation_type = schema.get("mutationType", {}).get("name")
    mutation_def = next(
        (t for t in schema["types"] if t["name"] == mutation_type), None
    )

    if not mutation_def:
        raise ValueError("No se encontró el tipo de mutación en el esquema.")

    for field in mutation_def["fields"]:
        mutation_name = field["name"]
        input_type = get_input_type_name(field)

        tree["Mutation"][mutation_name]["input_type"] = input_type
        tree["Mutation"][mutation_name]["input"] = {}

        if input_type in input_types:
            for f in input_types[input_type]:
                name = f["name"]
                t = get_input_type_name(f)
                tree["Mutation"][mutation_name]["input"][name] = {
                    "type": t or "Unknown",
                    "severity": "ok",
                }

    return tree


def save_tree(tree):
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(tree, f, indent=2, ensure_ascii=False)
    print(f"✅ Árbol IA generado desde introspección en {OUTPUT_FILE}")


if __name__ == "__main__":
    schema = load_introspection()
    tree = build_tree(schema)
    save_tree(tree)
