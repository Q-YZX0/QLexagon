import httpx
import json
import copy
from config import paths


def load_payloads(deep=False):
    path = paths.INJECTIONS
    try:
        with open(path, "r", encoding="utf-8") as f:
            payloads = json.load(f)
        return payloads["deep"] if deep else payloads["basic"]
    except Exception as e:
        print(f"[⚠️] Error cargando payloads: {e}")
        return []


def inject_variable_payloads(url, headers, base_mutation, deep=False, verify=True):
    """
    base_mutation debe tener: 'operationName', 'variables', 'query'
    """
    payloads = load_payloads(deep)
    results = []

    with httpx.Client(http2=True, timeout=10, headers=headers, verify=verify) as client:
        for field in base_mutation["variables"]["deviceSwapInput"]:
            for payload in payloads:
                mutated = copy.deepcopy(base_mutation)
                mutated["variables"]["deviceSwapInput"][field] = payload

                try:
                    response = client.post(url, json=mutated)
                    results.append(
                        {
                            "field": field,
                            "payload": payload,
                            "status": response.status_code,
                            "response": response.text,
                        }
                    )
                    print(
                        f"[💉] Campo '{field}' inyectado con payload → {response.status_code}"
                    )
                except Exception as e:
                    results.append(
                        {"field": field, "payload": payload, "error": str(e)}
                    )
                    print(f"[💥] Error en campo '{field}': {e}")

    return results
