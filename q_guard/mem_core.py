# memory_core.py

import json
import os
from q_guard.field_analyzer import classify_response
from config import paths

MEMORY_PATH = paths.MEMORY_FILE


def load_results(path=paths.RESULTS_FILE):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_memory():
    if not os.path.exists(MEMORY_PATH):
        return {}
    with open(MEMORY_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_memory(memory):
    with open(MEMORY_PATH, "w", encoding="utf-8") as f:
        json.dump(memory, f, indent=2, ensure_ascii=False)
    print(f"🧠 Memoria IA actualizada en {MEMORY_PATH}")


def process_results(results):
    memory = load_memory()

    for r in results:
        operation = r.get("operation") or r.get("mutation") or "unknown"
        field = r.get("field", "unknown")
        if "." in field:
            key = field  # formato correcto
        else:
            key = f"{operation}.{field}"
        payload = r.get("payload")
        status = r.get("status")
        response = r.get("response", r.get("error", ""))
        severity = classify_response(response)

        if key not in memory:
            memory[key] = {
                "history": [],
                "tags": [],
                "severity_counts": {"critical": 0, "warning": 0, "ok": 0},
            }

        memory[key]["history"].append(
            {
                "payload": payload,
                "status": status,
                "severity": severity,
                "response_snippet": response,
            }
        )

        memory[key]["severity_counts"][severity] += 1

        # Etiquetado simbólico básico
        if "sql" in response.lower():
            memory[key]["tags"].append("sql-injection")
        if "<script>" in response.lower():
            memory[key]["tags"].append("xss")
        if "permission" in response.lower():
            memory[key]["tags"].append("access-control")

        memory[key]["tags"] = list(set(memory[key]["tags"]))  # deduplicar

    return memory


if __name__ == "__main__":
    results = load_results()
    memory = process_results(results)
    save_memory(memory)
