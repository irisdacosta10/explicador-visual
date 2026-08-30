#!/usr/bin/env python3
"""
Servidor HTTP para servir frontend
Conecta ao backend HTTP em localhost:5000
"""

from http.server import HTTPServer, SimpleHTTPRequestHandler
import os

class MyHTTPRequestHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        """Adicionar headers para evitar cache e problemas CORS"""
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate, max-age=0')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')
        super().end_headers()
    
    def do_GET(self):
        """Servir arquivos HTML, JS, CSS"""
        if self.path == '/' or self.path == '':
            self.path = '/index.html'
        return SimpleHTTPRequestHandler.do_GET(self)

def main():
    # Mudar para pasta frontend
    project_dir = os.path.dirname(os.path.abspath(__file__))
    frontend_dir = os.path.join(project_dir, 'frontend')
    os.chdir(frontend_dir)
    
    server = HTTPServer(('localhost', 8000), MyHTTPRequestHandler)
    
    print("\n" + "="*60)
    print("[FRONTEND] Servidor HTTP iniciado")
    print("="*60)
    print(f"[FRONTEND] Acesse em: http://localhost:8000")
    print(f"[FRONTEND] Acesse em: http://localhost:8000/index.html")
    print(f"[FRONTEND] Backend HTTP: http://localhost:5000")
    print("="*60 + "\n")
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[FRONTEND] Encerrando servidor...")
        server.shutdown()
        server.shutdown()

if __name__ == '__main__':
    main()
