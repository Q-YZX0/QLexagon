# dynamic_injector.py

import httpx
import json
import copy
from core.injector import load_payloads


def get_mutations(schema):
    mutations = []
    for t in schema["types"]:
        if t["name"] == "Mutation":
            for field in t["fields"]:
                if field.get("args"):
                    mutations.append({"name": field["name"], "args": field["args"]})
    return mutations


def build_mutation_query(mutation):
    name = mutation["name"]
    args = mutation["args"]

    var_defs = []
    var_usage = []
    variables_obj = {}

    for arg in args:
        arg_name = arg["name"]
        gql_type = arg["type"]["name"] or (arg["type"].get("ofType") or {}).get(
            "name", "String"
        )
        var_defs.append(f"${arg_name}: {gql_type}!")
        var_usage.append(f"{arg_name}: ${arg_name}")
        variables_obj[arg_name] = "FUZZME"

    query = f"""mutation {name}({", ".join(var_defs)}) {{
                {name}({", ".join(var_usage)}) {{
                    __typename
                }}
            }}"""

    return {"operationName": name, "query": query, "variables": variables_obj}


def inject_dynamic_mutations(url, headers, schema, deep=False, verify=True):
    payloads = load_payloads(deep)
    mutations = get_mutations(schema)
    results = []

    with httpx.Client(http2=True, timeout=10, headers=headers, verify=verify) as client:
        for mutation in mutations:
            base = build_mutation_query(mutation)

            for field, value in base["variables"].items():
                if value in [
                    "FUZZME",
                    "🧠_IA_MEMORY_PAYLOAD",
                    "🧪_IA_SUGGESTED_PAYLOAD",
                ]:
                    for payload in payloads:
                        mutated = copy.deepcopy(base)
                        mutated["variables"][field] = payload

                        try:
                            res = client.post(url, json=mutated)
                            results.append(
                                {
                                    "mutation": mutation["name"],
                                    "field": field,
                                    "payload": payload,
                                    "status": res.status_code,
                                    "response": res.text,
                                }
                            )
                            print(
                                f"[🎯] {mutation['name']}:{field} → {res.status_code}"
                            )
                        except Exception as e:
                            results.append(
                                {
                                    "mutation": mutation["name"],
                                    "field": field,
                                    "payload": payload,
                                    "error": str(e),
                                }
                            )
                            print(f"[💥] Error in {mutation['name']}:{field} → {e}")
    return results
