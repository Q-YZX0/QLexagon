import argparse
from core.fuzzer import run_scan

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="QLexagon vulnerability scanner")
    parser.add_argument("--url", required=True, help="GraphQL endpoint URL")
    parser.add_argument("--token", help="Bearer token or API key")
    parser.add_argument(
        "--deep-fuzz", action="store_true", help="Use extended fuzzing payloads"
    )
    parser.add_argument("--cert", help="Ruta del certificado .pem personalizado")
    parser.add_argument(
        "--mutations-file", help="Archivo JSON con mutaciones para modo manual"
    )
    args = parser.parse_args()
    run_scan(args)
