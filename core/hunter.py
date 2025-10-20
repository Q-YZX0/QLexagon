import asyncio
import json
import os
import time
from mitmproxy import http
from mitmproxy.tools.dump import DumpMaster
from mitmproxy import options
import logging


class GraphQLInterceptor:
    def __init__(self):
        self.mutations = []

    def request(self, flow: http.HTTPFlow):
        if flow.request.method == "POST" and "/graph" in flow.request.pretty_url:
            try:
                content_type = flow.request.headers.get("Content-Type", "")
                if "application/json" not in content_type:
                    return

                data = json.loads(flow.request.get_text())

                if all(k in data for k in ("operationName", "query", "variables")):
                    if data not in self.mutations:
                        print(f"[🎯] Capturada mutación: {data['operationName']}")
                        self.mutations.append(data)

            except Exception as e:
                print(f"[⚠️] Error procesando solicitud GraphQL: {e}")

    def done(self):
        if not self.mutations:
            return

        os.makedirs("data", exist_ok=True)
        path = "data/mutations.json"

        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self.mutations, f, indent=2, ensure_ascii=False)
            print(f"\n💾 Guardadas {len(self.mutations)} mutaciones en {path}")
        except Exception as e:
            print(f"❌ Error guardando archivo: {e}")


async def start_proxy():
    print("📡 Hunter GraphQL")
    logging.getLogger("mitmproxy").setLevel(logging.CRITICAL)
    opts = options.Options(listen_host="0.0.0.0", listen_port=8080, http3=True)
    master = DumpMaster(opts, with_termlog=False, with_dumper=False)

    master.addons.add(GraphQLInterceptor())

    try:
        print("🛡️  Proxy GraphQL activo en http://127.0.0.1:8080")
        await master.run()
    except KeyboardInterrupt:
        print("\n🛑 Proxy detenido por el usuario.")
    except asyncio.exceptions.CancelledError:
        print("\n⛔ Ciclo de eventos cancelado.")
    finally:
        master.shutdown()


if __name__ == "__main__":
    asyncio.run(start_proxy())
