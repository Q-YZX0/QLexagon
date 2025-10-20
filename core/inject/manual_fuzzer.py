# manual_fuzzer.py

import json
import copy
import httpx
from core.injector import load_payloads


def inject_from_file(url, headers, mutations_file, deep=False, verify=True):
    try:
        with open(mutations_file, "r", encoding="utf-8") as f:
            base_mutations = json.load(f)
    except Exception as e:
        print(f"[❌] Error leyendo archivo de mutaciones: {e}")
        return []

    payloads = load_payloads(deep)
    results = []

    with httpx.Client(http2=True, timeout=10, headers=headers, verify=verify) as client:
        for base in base_mutations:
            operation = base.get("operationName", "UnknownOp")
            base_variables = base.get("variables", {})

            for top_key in base_variables:
                sub_fields = base_variables[top_key]

                # Caso 1: estructura plana (str, int, bool, etc)
                if isinstance(sub_fields, str) and sub_fields in [
                    "🧪_IA_SUGGESTED_PAYLOAD",
                    "🧠_IA_MEMORY_PAYLOAD",
                ]:
                    for payload in payloads:
                        test_mutation = copy.deepcopy(base)
                        test_mutation["variables"][top_key] = payload

                        try:
                            res = client.post(url, json=test_mutation)
                            results.append(
                                {
                                    "operation": operation,
                                    "field": f"{operation}.{top_key}",
                                    "payload": payload,
                                    "status": res.status_code,
                                    "response": res.text,
                                }
                            )
                            print(f"[💉] {operation}:{top_key} → {res.status_code}")
                        except Exception as e:
                            results.append(
                                {
                                    "operation": operation,
                                    "field": f"{operation}.{top_key}",
                                    "payload": payload,
                                    "error": str(e),
                                }
                            )
                            print(f"[💥] Error en {operation}:{top_key} → {e}")

                # Caso 2: estructura anidada
                elif isinstance(sub_fields, dict):
                    for field in sub_fields:
                        if sub_fields[field] not in [
                            "🧪_IA_SUGGESTED_PAYLOAD",
                            "🧠_IA_MEMORY_PAYLOAD",
                        ]:
                            continue
                        for payload in payloads:
                            test_mutation = copy.deepcopy(base)
                            test_mutation["variables"][top_key][field] = payload

                            try:
                                res = client.post(url, json=test_mutation)
                                results.append(
                                    {
                                        "operation": operation,
                                        "field": f"{operation}.{field}",
                                        "payload": payload,
                                        "status": res.status_code,
                                        "response": res.text,
                                    }
                                )
                                print(
                                    f"[💉] {operation}:{top_key}.{field} → {res.status_code}"
                                )
                            except Exception as e:
                                results.append(
                                    {
                                        "operation": operation,
                                        "field": f"{operation}.{field}",
                                        "payload": payload,
                                        "error": str(e),
                                    }
                                )
                                print(
                                    f"[💥] Error en {operation}:{top_key}.{field} → {e}"
                                )
                else:
                    print(
                        f"[⚠️] Saltando {top_key}: tipo no manejado ({type(sub_fields).__name__})"
                    )

    return results
