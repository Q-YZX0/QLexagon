import json
import os
from config import paths
from core.utils.parser import save_headers_only
from core.hunter import start_proxy
import asyncio


def pause():
    input("\nPresiona Enter para continuar...")


def load_json(absolute_path):
    if not os.path.exists(absolute_path):
        print(f"⚠️ Archivo no encontrado: {absolute_path}")
        return []
    with open(absolute_path, "r", encoding="utf-8") as f:
        return json.load(f)


def run_command(description, command):
    print(f"\n🔄 {description}...")
    code = os.system(command)
    if code != 0:
        print(f"❌ Error ejecutando: {command}")
    pause()


def show_fields_from_memory():
    memory = load_json(paths.MEMORY_FILE)
    print("\n📌 Campos con historial crítico:")
    for k, v in memory.items():
        if v["severity_counts"]["critical"] > 0:
            print(f"🛑 {k} - {v['severity_counts']['critical']}x critical")
    pause()


def show_ia_suggestions():
    suggestions = load_json(paths.SUGGESTIONS_FILE)
    print("\n🧠 Sugerencias IA activas:")
    for s in suggestions:
        print(f"🔁 {s['target']} ← {s['source']} ({s['reason']})")
    pause()


def show_mutations():
    muts = load_json(paths.MUTATIONS_FILE)
    print(f"\n📄 Total mutaciones: {len(muts)}")
    for i, m in enumerate(muts):
        op = m.get("operationName", "unknown")
        print(f"[{i}] {op}")
    pause()


def fuzz_manual(mutation_path=paths.MUTATIONS_FILE):
    url = input("🔗 URL de destino: ")
    cmd = f"python main.py --url {url} --mutations-file {mutation_path}"
    run_command("Ejecutando fuzzing manual", cmd)


def fuzz_ia():
    files = [paths.MUTATIONS_MEMORY_FILE, paths.MUTATIONS_ATTACK_FILE]
    merged = []

    for f in files:
        try:
            with open(f, "r", encoding="utf-8") as file:
                merged += json.load(file)
        except Exception:
            continue

    with open(paths.MUTATIONS_IA_FILE, "w", encoding="utf-8") as out:
        json.dump(merged, out, indent=2, ensure_ascii=False)

    url = input("🔗 URL de destino: ")
    cmd = f"python main.py --url {url} --mutations-file {paths.MUTATIONS_IA_FILE}"
    run_command("Ejecutando fuzzing manual", cmd)


def show_results():
    res = load_json(paths.RESULTS_FILE)
    print(f"\n📊 Resultados ({len(res)} respuestas):")
    for r in res[:10]:
        print(
            f"{r.get('field', r.get('mutation', '???'))}: {r.get('status')} → {r.get('response', '')[:60]}"
        )
    pause()


def modify_mutation():
    muts = load_json(paths.MUTATIONS_FILE)
    if not muts:
        return
    for i, m in enumerate(muts):
        print(f"[{i}] {m['operationName']}")
    index = int(input("Selecciona ID de mutación a editar: "))
    if 0 <= index < len(muts):
        m = muts[index]
        print(json.dumps(m, indent=2))
        key = input("Campo a modificar (ej: variables.deviceSwapInput.imei): ")
        new_value = input("Nuevo valor: ")
        try:
            keys = key.split(".")
            ref = m
            for k in keys[:-1]:
                ref = ref[k]
            ref[keys[-1]] = new_value
            with open(paths.CUSTOM_MUTATION_FILE, "w", encoding="utf-8") as f:
                json.dump([m], f, indent=2)
            print(f"✅ Guardado en {paths.CUSTOM_MUTATION_FILE}")
        except Exception as e:
            print(f"❌ Error modificando: {e}")
        pause()


def detect_and_use_introspection():
    if os.path.exists(paths.INTROSPECTION_FILE):
        run_command(
            "Generando árbol IA desde introspección",
            "python -m q_guard.schema_parser",
        )
    else:
        print("⚠️ No se encontró introspección activa (data/introspection.json).")
        pause()


def generate_headers():
    item = input("Agrega la ruta del archivo: ").strip()
    with open(item, "r", encoding="utf-8") as f:
        raw_data = f.read()
    save_headers_only(raw_data)
    print("💥 Parseando Header TXT to JSON")


def active_hunter():
    print("active hunter")
    asyncio.run(start_proxy())


def main_menu():
    while True:
        print("\n🧠 Q•Hexagon Offensive Suite CLI (Modo Empresa)")

        print("a. Parsear Headers TXT to JSON")
        print("b. Activate HunterCapture Trainer")
        print("1. Fuzz manual (mutations_fixed.json)")
        print("2. Ejecutar solo IA (brain.py)")
        print("3. Fuzz IA automático (mutations_ia.json)")
        print("4. Modificar y lanzar mutación manual")
        print("[OPCIONES DE DATOS]")
        print("5. Ver campos críticos (memoria)")
        print("6. Ver sugerencias IA activas")
        print("7. Ver mutaciones originales")
        print("8. Ver últimos resultados")

        print("x. Salir")
        choice = input("👉 Elige una opción: ").strip().lower()

        if choice == "a":
            generate_headers()
        elif choice == "b":
            active_hunter()
        elif choice == "1":
            print("Archivo default=data/mutations.js")
            dir = input("Ingresa la ruta del archivo de mutaciones")
            fuzz_manual(dir)
        elif choice == "2":
            run_command("Ejecutando IA ofensiva", "python -m q_guard.brain")
        elif choice == "3":
            fuzz_ia()
        elif choice == "4":
            modify_mutation()
        elif choice == "5":
            show_fields_from_memory()
        elif choice == "6":
            show_ia_suggestions()
        elif choice == "7":
            show_mutations()
        elif choice == "8":
            show_results()
        elif choice == "x":
            print("👋 Saliendo.")
            break
        else:
            print("❌ Opción no válida.")


if __name__ == "__main__":
    main_menu()
