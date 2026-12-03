#!/usr/bin/env python3
"""valida_cenas.py — confere o cenas.json ANTES de abrir o Blender. Kit maquete-vira-filme (ARCKHÉ AI), MIT.

    python3 ferramentas/valida_cenas.py exemplos/a-ponte/cenas.json

As regras são as de carckhe que salvam clipe pago:
  - cada cena com id único, câmera (de, olha) e lente;
  - cena de 3 a 6 s (corte novo a cada 3–5 s deixa o filme vivo);
  - nunca dois planos iguais em seguida (parece erro de montagem);
  - um close no rosto nas 2 primeiras cenas;
  - cena de salto: algum figurante com "arco" (a física tem que ficar clara: o salto passa o buraco).
Sai 0 se está tudo certo; sai 1 e lista os problemas.
"""
import json
import sys


def valida(d):
    erros = []
    cenas = d.get("cenas") or []
    if not cenas:
        return ["sem cenas"]
    ids = [c.get("id") for c in cenas]
    if len(set(ids)) != len(ids) or None in ids:
        erros.append("ids das cenas faltando ou repetidos")
    for c in cenas:
        cid = c.get("id", "?")
        cam = c.get("camera") or {}
        if not cam.get("de") or not cam.get("olha"):
            erros.append(f"{cid}: câmera sem 'de' ou 'olha'")
        if not cam.get("lente_mm"):
            erros.append(f"{cid}: câmera sem lente_mm")
        s = float(c.get("segundos", 0))
        if not 3 <= s <= 6:
            erros.append(f"{cid}: {s:g} s; cena boa tem de 3 a 6 s")
        if not c.get("plano"):
            erros.append(f"{cid}: diga o plano (close, médio, aberto…)")
        acao = (c.get("acao", "") + " " + c.get("titulo", "")).lower()
        if "salt" in acao and not any(float(f.get("arco", 0)) > 0 for f in c.get("figurantes", [])):
            erros.append(f"{cid}: cena de salto sem 'arco' no figurante (mostre que o salto passa o buraco)")
    for a, b in zip(cenas, cenas[1:]):
        if a.get("plano") and a.get("plano", "").strip().lower() == b.get("plano", "").strip().lower():
            erros.append(f"{a.get('id')} e {b.get('id')}: mesmo plano em seguida; mude o ângulo ou o tamanho")
    if not any("close" in (c.get("plano", "").lower()) for c in cenas[:2]):
        erros.append("falta um close no rosto nas 2 primeiras cenas")
    return erros


def main():
    if len(sys.argv) != 2:
        raise SystemExit("uso: valida_cenas.py cenas.json")
    erros = valida(json.load(open(sys.argv[1], encoding="utf-8")))
    for e in erros:
        print("✗", e)
    print("ok: cenas prontas para o Blender" if not erros else f"{len(erros)} problema(s)")
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())
