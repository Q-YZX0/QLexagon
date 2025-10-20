# scanner.py
import json, os, sys
from core.introspect import get_schema
from core.inject.dynamic_injector import inject_dynamic_mutations
from core.inject.manual_fuzzer import inject_from_file
from core.utils.fixer import fixer_main
from config import paths


def run_scan(args):
    verify_cert = args.cert if args.cert else True
    headers = load_custom_headers()

    print(f"[🚀] Iniciando escaneo en: {args.url}")

    schema = None
    schema = get_schema(args.url, headers, verify_cert)
    if schema:
        responses = inject_dynamic_mutations(
            args.url, headers, schema, deep=args.deep_fuzz, verify=verify_cert
        )
        with open(paths.RESULTS_FILE, "w", encoding="utf-8") as f:
            json.dump(responses, f, indent=2, ensure_ascii=False)
        print("[💾] Resultados crudos guardados en data/fuzzing.json")
        return
    else:
        print("[⚠️] Introspección fallida. Cambiando a modo manual...")

        # Fallback a modo manual con fixer
        if not fixer_main(args.mutations_file):
            print("❌ fixer_main() falló. No se puede continuar.")
            return

        if not os.path.exists(args.mutations_file):
            print("❌ No se encontró el archivo:", args.mutations_file)
            print(
                "💡 Crea el archivo manualmente o asegúrate que fixer lo haya generado."
            )
            return

        print(f"[🚀] Iniciando Fuzzing Manual en: {args.url}")
        responses = inject_from_file(
            args.url,
            headers,
            args.mutations_file,
            deep=args.deep_fuzz,
            verify=verify_cert,
        )
        with open(paths.RESULTS_FILE, "w", encoding="utf-8") as f:
            json.dump(responses, f, indent=2, ensure_ascii=False)
        print("[💾] Resultados crudos guardados en data/fuzzing.json")


def load_custom_headers():
    try:
        with open(paths.HEADER_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}
