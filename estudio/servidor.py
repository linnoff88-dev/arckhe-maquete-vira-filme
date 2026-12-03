#!/usr/bin/env python3
"""Estúdio do filme — servidor local, só biblioteca padrão do Python. Kit maquete-vira-filme (ARCKHÉ AI), MIT.

    python3 estudio/servidor.py          (porta 4870)    →  abra http://127.0.0.1:4870
    python3 estudio/servidor.py 5000     (outra porta)

Rotas:
  GET  /api/projeto        o projeto salvo (estudio/dados/projeto.json) ou o exemplo
  POST /api/projeto        grava o projeto inteiro (JSON)
  POST /api/arquivo?nome=  grava uma imagem ou um clipe em estudio/dados/arquivos/ (o corpo é o arquivo)
  GET  /api/metodo         os 12 passos e os prompts (metodo/metodo.json)
  GET  /…                  a página e os arquivos (com Range, para o vídeo avançar)
Escuta só em 127.0.0.1: nada sai do seu computador.
"""
import http.server
import json
import mimetypes
import os
import re
import sys
import threading
import time
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
DADOS = AQUI / "dados"
PROJETO = DADOS / "projeto.json"
ARQS = DADOS / "arquivos"
EXEMPLO = AQUI / "exemplo.json"
METODO = RAIZ / "metodo" / "metodo.json"
TRAVA = threading.Lock()
TETO = 2 * 1024 ** 3
IMG = {".png", ".jpg", ".jpeg", ".webp"}
VID = {".mp4", ".mov", ".webm", ".m4v"}
for ext, tipo in ((".mp4", "video/mp4"), (".m4v", "video/mp4"), (".mov", "video/quicktime"),
                  (".webm", "video/webm"), (".json", "application/json")):
    mimetypes.add_type(tipo, ext)


def carrega():
    for p in (PROJETO, EXEMPLO):
        if p.exists():
            try:
                return json.loads(p.read_text(encoding="utf-8"))
            except ValueError:
                pass
    return {"titulo": "Meu filme", "personagens": [], "cenas": [], "final": {}}


def nome_seguro(bruto):
    base = os.path.basename(unquote(bruto or "")).strip()
    raiz, ext = os.path.splitext(base)
    raiz = re.sub(r"[^A-Za-z0-9_-]+", "-", raiz).strip("-_")[:50] or "arquivo"
    return f"{int(time.time() * 1000)}-{raiz}{ext.lower()}", ext.lower()


def assinatura_ok(cabeca, ext):
    if ext in IMG:
        return (cabeca[:4] == b"\x89PNG" or cabeca[:3] == b"\xff\xd8\xff"
                or (cabeca[:4] == b"RIFF" and cabeca[8:12] == b"WEBP"))
    if ext in VID:
        return cabeca[4:8] == b"ftyp" or cabeca[:4] == b"\x1a\x45\xdf\xa3"
    return False


# arquivos que a página pode ler: a pasta do estúdio, os exemplos e a prova do kit
LIBERADAS = [AQUI, RAIZ / "exemplos", RAIZ / "prova"]


class Atende(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _json(self, cod, obj):
        corpo = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(cod)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        cam = urlparse(self.path).path
        if cam == "/api/projeto":
            with TRAVA:
                return self._json(200, carrega())
        if cam == "/api/metodo":
            return self._json(200, json.loads(METODO.read_text(encoding="utf-8")))
        if cam in ("/", ""):
            cam = "/estudio/index.html"
        alvo = (RAIZ / unquote(cam).lstrip("/")).resolve()
        if not any(alvo == p or p in alvo.parents for p in LIBERADAS) or not alvo.is_file() \
                or alvo.suffix == ".py":
            return self.send_error(404)
        self.envia(alvo)

    def envia(self, alvo):
        tam = alvo.stat().st_size
        ini, fim, parcial = 0, tam - 1, False
        m = re.fullmatch(r"bytes=(\d*)-(\d*)", (self.headers.get("Range") or "").strip())
        if m and (m.group(1) or m.group(2)):
            if m.group(1):
                ini = int(m.group(1))
                fim = min(int(m.group(2)), tam - 1) if m.group(2) else tam - 1
            else:
                ini = max(0, tam - int(m.group(2)))
            if ini > fim:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{tam}")
                self.end_headers()
                return
            parcial = True
        self.send_response(206 if parcial else 200)
        self.send_header("Content-Type", mimetypes.guess_type(alvo.name)[0] or "application/octet-stream")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(fim - ini + 1))
        self.send_header("Cache-Control", "no-store")
        if parcial:
            self.send_header("Content-Range", f"bytes {ini}-{fim}/{tam}")
        self.end_headers()
        try:
            with open(alvo, "rb") as f:
                f.seek(ini)
                falta = fim - ini + 1
                while falta > 0:
                    b = f.read(min(262144, falta))
                    if not b:
                        break
                    self.wfile.write(b)
                    falta -= len(b)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_POST(self):
        u = urlparse(self.path)
        n = int(self.headers.get("Content-Length") or 0)
        if u.path == "/api/projeto":
            if not 0 < n <= 20 * 1024 ** 2:
                return self._json(400, {"erro": "vazio ou grande demais"})
            try:
                proj = json.loads(self.rfile.read(n))
            except ValueError:
                return self._json(400, {"erro": "não é JSON"})
            if not isinstance(proj, dict):
                return self._json(400, {"erro": "o projeto é um objeto JSON"})
            with TRAVA:
                DADOS.mkdir(exist_ok=True)
                tmp = PROJETO.with_suffix(".tmp")
                tmp.write_text(json.dumps(proj, ensure_ascii=False, indent=1), encoding="utf-8")
                tmp.replace(PROJETO)
            return self._json(200, {"ok": True, "salvo": time.strftime("%H:%M:%S")})
        if u.path == "/api/arquivo":
            nome, ext = nome_seguro((parse_qs(u.query).get("nome") or [""])[0])
            if ext not in IMG | VID:
                return self._json(400, {"erro": "só imagem (png, jpg, webp) ou clipe (mp4, mov, webm)"})
            if not 0 < n <= TETO:
                return self._json(400, {"erro": "arquivo vazio ou maior que 2 GB"})
            ARQS.mkdir(parents=True, exist_ok=True)
            destino = ARQS / nome
            cabeca = self.rfile.read(min(16, n))
            if not assinatura_ok(cabeca, ext):
                return self._json(400, {"erro": "o conteúdo não parece com a extensão"})
            with open(destino, "wb") as f:
                f.write(cabeca)
                falta = n - len(cabeca)
                while falta > 0:
                    b = self.rfile.read(min(262144, falta))
                    if not b:
                        break
                    f.write(b)
                    falta -= len(b)
            return self._json(200, {"ok": True, "caminho": f"estudio/dados/arquivos/{nome}"})
        self.send_error(404)


def main():
    porta = int(sys.argv[1]) if len(sys.argv) > 1 else 4870
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", porta), Atende)
    print(f"Estúdio do filme em http://127.0.0.1:{porta}  (Ctrl+C para parar)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
