import functools
import http.server
import os
import socketserver
import sys

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def iniciar_servidor(porta=8080):
    os.chdir(BASE_DIR)
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=BASE_DIR)
    with socketserver.TCPServer(("127.0.0.1", int(porta)), handler) as httpd:
        print(f"MAIA Web rodando em: http://127.0.0.1:{porta}/app_web/index.html")
        print("Pressione Ctrl+C para encerrar.")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServidor encerrado.")


def main():
    porta = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    iniciar_servidor(porta)


if __name__ == "__main__":
    main()
