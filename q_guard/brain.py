import os
import subprocess
import sys
from config import paths
from core.introspect import get_schema, save_schema_to_file
from core.fuzzer import load_custom_headers


def run_step(description, command):
    print(f"\n🔄 {description}...")
    code = os.system(command)
    if code != 0:
        print(f"❌ Error al ejecutar: {command}")
        exit(1)


def main():
    # 1. Verifica que hay resultados de fuzzing
    if not os.path.exists(paths.RESULTS_FILE):
        print("❌ No se encontró fuzzing.json. Ejecuta escaneo primero.")
        exit()

    # 2. Siempre ejecuta field_analyzer primero
    run_step("Buscando Findings", f"{sys.executable} -m q_guard.field_analyzer")

    # 3. Verifica findings
    if not os.path.exists(paths.FIELD_FINDING):
        print("❌ No se encontraron findings. Abortando análisis.")
        exit()

    # 4. Si hay introspección, usa parser; si no, usa infer
    if os.path.exists(paths.INTROSPECTION_FILE):
        print("📡 Esquema introspectado detectado.")
        run_step(
            "[GEN] Árbol IA(introspección)",
            f"{sys.executable} -m q_guard.schema_parser",
        )
    else:
        print("⚠️ No hay introspección. Usando inferencia estructural.")
        run_step(
            "[GEN] Árbol IA(inferido)", f"{sys.executable} -m q_guard.schema_infer"
        )

    # 5. Combina árbol + findings
    run_step("[GEN] Árbol Simbólico", f"{sys.executable} -m q_guard.symbolic_tree")

    # 6. Construye memoria
    run_step("Analizando resultados", f"{sys.executable} -m q_guard.mem_core")

    run_step("📌 Recomendador estratégico", f"{sys.executable} -m q_guard.strategic")
    run_step(
        "🔁 Predictor de ataques simbólicos",
        f"{sys.executable} -m q_guard.attack_predictor",
    )

    if not os.path.exists(paths.MEMORY_FILE):
        print("❌ No se generó memory.json. Abortando.")
        exit()

    # 7. Genera sugerencias y mutaciones
    run_step("Gen sugerencias IA", f"{sys.executable} -m q_guard.mem_suggester")
    run_step("Gen mutaciones de memoria", f"{sys.executable} -m q_guard.mut_gen_memory")
    run_step(
        "Gen mutaciones de estructura", f"{sys.executable} -m q_guard.mut_gen_attack"
    )

    print("\n✅ Proceso IA completo. Mutaciones listas para ejecución:")


if __name__ == "__main__":
    print("🧠 Q•Guard: Proceso IA ofensivo iniciado")
    main()
