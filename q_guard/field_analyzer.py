import json
import re
from collections import defaultdict
from config import paths

ERROR_PATTERNS = [
    r"unexpected token",
    r"syntax error",
    r"invalid",
    r"permission",
    r"not authorized",
    r"sql",
    r"traceback",
    r"exception",
    r"internal server error",
]


def load_fuzz_results(path=paths.RESULTS_FILE):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ Error cargando resultados: {e}")
        return []


ERROR_PATTERNS = [
    r"invalid token",
    r"unauthorized",
    r"access denied",
    r"jwt.*expired",
    r"forbidden",
    r"authentication failed",
    r"graphql_validation_failed",
    r"bad request",
]


def classify_response(entry: dict) -> str:
    response_text = entry.get("response", "")
    status = entry.get("status_code")

    # 1. Detección básica por texto
    response_lower = response_text.lower()
    if any(
        k in response_lower
        for k in [
            "unauthorized",
            "unauthenticated",
            "access denied",
            "jwt",
            "forbidden",
            "invalid token",
        ]
    ):
        return "critical"

    for pattern in ERROR_PATTERNS:
        if re.search(pattern, response_lower):
            return "critical"

    # 2. Intentar parsear el campo "response" como JSON
    try:
        parsed_json = json.loads(response_text)
        if isinstance(parsed_json, dict) and "errors" in parsed_json:
            for error in parsed_json["errors"]:
                ext = error.get("extensions", {})
                body = ext.get("response", {}).get("body", {})
                embedded_status = ext.get("response", {}).get("status") or body.get(
                    "status"
                )

                if embedded_status in [400, 401, 403, 500]:
                    return "critical"

                if ext.get("code", "").lower() in [
                    "unauthenticated",
                    "bad_request",
                    "graphql_validation_failed",
                ]:
                    return "critical"
    except Exception:
        pass

    # 3. Fallback al status HTTP
    if status in [400, 401, 403, 500]:
        return "critical"

    return "ok"


def analyze_field_errors(results: list):
    findings = defaultdict(lambda: defaultdict(list))

    for r in results:
        full_field = r.get("field", "unknown")
        payload = r.get("payload")
        status = r.get("status")
        response = r.get("response", r.get("error", ""))
        severity = classify_response(r)

        if severity != "ok":
            findings[full_field][severity].append(
                {
                    "payload": payload,
                    "status": status,
                    "response_snippet": response,
                }
            )

    return findings


def save_findings(findings, path=paths.FIELD_FINDING):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(findings, f, indent=2, ensure_ascii=False)
        print(f"✅ Vulnerabilidades por campo guardadas en: {path}")
    except Exception as e:
        print(f"❌ Error al guardar findings: {e}")


def print_summary(findings):
    total_fields = len(findings)
    total_critical = sum(1 for v in findings.values() if "critical" in v)
    total_warning = sum(1 for v in findings.values() if "warning" in v)
    print(f"\n📊 Resumen de findings:")
    print(f"🔍 Campos evaluados: {total_fields}")
    print(f"🚨 Críticos: {total_critical}")
    print(f"⚠️  Warnings: {total_warning}")


if __name__ == "__main__":
    results = load_fuzz_results()
    findings = analyze_field_errors(results)
    save_findings(findings)
    print_summary(findings)
    # Resumen
    print("\n📌 RESUMEN DE HALLAZGOS")
    for field, levels in findings.items():
        for severity, entries in levels.items():
            print(f"[{severity.upper():8}] {field}: {len(entries)} ocurrencias")
