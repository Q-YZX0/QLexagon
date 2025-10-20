import json


def save_report(findings, output_path):
    try:
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(findings, f, indent=2, ensure_ascii=False)
        print(
            f"[✅] Reporte guardado correctamente en '{output_path}' con {len(findings)} hallazgos."
        )
    except Exception as e:
        print(f"[❌] Error al guardar el reporte: {e}")
