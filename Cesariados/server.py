from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import urllib.request
import os
from datetime import datetime

PORT = 8766

class Handler(BaseHTTPRequestHandler):

    def send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")

        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()

        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):

        if self.path == "/" or self.path == "/index.html":

            try:
                with open("index.html", "rb") as f:
                    data = f.read()

                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()

                self.wfile.write(data)

            except Exception as e:
                self.send_error(500, str(e))

            return

        self.send_error(404)

    def do_POST(self):

        if self.path != "/chat":
            self.send_error(404)
            return

        try:

            length = int(
                self.headers.get("Content-Length", 0)
            )

            raw = self.rfile.read(length)

            data = json.loads(
                raw.decode("utf-8")
            )

            print("Mensagem recebida.")

            data["model"] = "cesariados"
            data["stream"] = False
            data["think"] = False

            payload = json.dumps(
                data,
                ensure_ascii=False
            ).encode("utf-8")

            request = urllib.request.Request(
                "http://127.0.0.1:11434/api/chat",
                data=payload,
                headers={
                    "Content-Type":
                    "application/json"
                },
                method="POST"
            )

            with urllib.request.urlopen(
                request,
                timeout=120
            ) as response:

                result = json.loads(
                    response.read().decode("utf-8")
                )

            print("Resposta enviada.")

            self.send_json(result)

        except Exception as e:

            print("ERRO:", e)

            self.send_json(
                {
                    "error": str(e)
                },
                500
            )

    def log_message(self, format, *args):
        pass


server = ThreadingHTTPServer(
    ("127.0.0.1", PORT),
    Handler
)

print()
print("================================")
print("       CESARIA ONLINE")
print("================================")
print()
print(f"Site: http://localhost:{PORT}")
print("Ollama: http://127.0.0.1:11434")
print()
print("Nao feche esta janela.")
print()

server.serve_forever()


