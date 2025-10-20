import json
from config import paths

EXCLUDED_HEADERS = {
    "Host",
    "Content-length",
}


def parse_raw_http_request(raw_text: str) -> dict:
    lines = raw_text.strip().splitlines()
    result = {
        "method": "",
        "url": "",
        "http_version": "",
        "headers": {},
        "body": "",
    }

    # Primera línea: método, URL, versión
    first_line = lines[0].strip()
    if first_line:
        parts = first_line.split()
        result["method"] = parts[0]
        result["url"] = parts[1]
        result["http_version"] = parts[2] if len(parts) > 2 else "HTTP/1.1"

    # Encabezados
    headers = {}
    body_lines = []
    in_headers = True

    for line in lines[1:]:
        if in_headers:
            if line.strip() == "":
                in_headers = False
                continue
            if ":" in line:
                key, value = line.split(":", 1)
                headers[key.strip()] = value.strip()
        else:
            body_lines.append(line)

    result["headers"] = headers

    return result


def extract_relevant_headers(raw_text: str) -> dict:
    headers = {}
    lines = raw_text.strip().splitlines()
    in_headers = False

    for i, line in enumerate(lines):
        if i == 0:
            in_headers = True
            continue

        if line.strip() == "":
            break

        if ":" in line:
            key, value = line.split(":", 1)
            key_lower = key.strip().lower()
            if key_lower not in EXCLUDED_HEADERS:
                headers[key.strip()] = value.strip()

    return headers


def save_headers_only(raw_text: str):
    headers = extract_relevant_headers(raw_text)
    with open(paths.HEADER_FILE, "w", encoding="utf-8") as f:
        json.dump(headers, f, indent=2, ensure_ascii=False)
    print(f"[✅] Encabezados HTTP guardados en: {paths.HEADER_FILE}")
