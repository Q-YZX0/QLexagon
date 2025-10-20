# schema_infer.py

import json
import re
from typing import Dict, Any
from config import paths


def infer_type(value: Any) -> str:
    if isinstance(value, bool):
        return "Boolean"
    if isinstance(value, int):
        return "Int"
    if isinstance(value, float):
        return "Float"
    if isinstance(value, str):
        if re.match(r"^[\w\.-]+@[\w\.-]+\.\w{2,4}$", value):
            return "String (email)"
        if re.match(r"^\d{15,}$", value):
            return "String (imei/id?)"
        if value.lower() in ("true", "false"):
            return "Boolean (string)"
        return "String"
    if isinstance(value, list):
        if value:
            return f"[{infer_type(value[0])}]"
        else:
            return "[Unknown]"
    if isinstance(value, dict):
        return "{object}"
    return "Unknown"


def load_mutations(path=paths.MUTATIONS_FILE) -> list:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ Error cargando mutaciones: {e}")
        return []


def infer_schema(mutations: list) -> Dict[str, Dict[str, str]]:
    inferred = {}

    for m in mutations:
        op_name = m.get("operationName")
        variables = m.get("variables", {})

        if not variables:
            continue

        op_fields = {}
        for top_key, subfields in variables.items():
            if isinstance(subfields, dict):
                for field, value in subfields.items():
                    op_fields[f"{top_key}.{field}"] = infer_type(value)
            else:
                op_fields[top_key] = infer_type(subfields)

        inferred[op_name] = op_fields

    return inferred


def save_inferred_schema(inferred: dict, path=paths.SCHEMA_INFERRED):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(inferred, f, indent=2, ensure_ascii=False)
        print(f"✅ Esquema inferido guardado en: {path}")
    except Exception as e:
        print(f"❌ Error guardando esquema: {e}")


def export_graphql_schema(inferred: dict, path=paths.SCHEMA_GRAPHQL):
    try:
        lines = ["type Mutation {"]
        input_types = {}

        for op, fields in inferred.items():
            input_name = f"{op}Input"
            lines.append(f"  {op}(input: {input_name}!): Result")
            input_fields = []
            for k, v in fields.items():
                if "." in k:
                    _, field = k.split(".", 1)
                else:
                    field = k
                gql_type = v.split(" ")[0]  # remove (email), etc.
                input_fields.append(f"  {field}: {gql_type}")
            input_types[input_name] = input_fields

        lines.append("}\n")

        for input_name, fields in input_types.items():
            lines.append(f"input {input_name} {{")
            lines += fields
            lines.append("}\n")

        lines.append("type Result {\n  success: Boolean\n}")

        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        print(f"✅ Esquema .graphql exportado en: {path}")
    except Exception as e:
        print(f"❌ Error generando .graphql: {e}")


if __name__ == "__main__":
    mutations = load_mutations()
    inferred = infer_schema(mutations)
    save_inferred_schema(inferred)
    export_graphql_schema(inferred)
