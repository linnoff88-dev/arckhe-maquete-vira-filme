#!/usr/bin/env python3
"""filme.py — as contas do filme com o ffmpeg, sem IA nenhuma. Kit maquete-vira-filme (ARCKHÉ AI), MIT.

Subcomandos:
  clipe  PASTA_QUADROS SAIDA.mp4 [--fps 24]
         Junta os quadros que a maquete renderizou (q0001.png…) num MP4.
  tira   CLIPE_MAQUETE CLIPE_FILME SAIDA.png [--de 1.0] [--n 12]
         Conferência de movimento: 12 quadros do mesmo segundo, a maquete em cima e o filme embaixo.
         Se as poses baterem quadro a quadro, o filme copiou o boneco duro: refaça o clipe.
  pontas CLIPE1 CLIPE2 [...] SAIDA.png
         O último quadro de cada clipe ao lado do primeiro do seguinte: as emendas aparecem.
  junta  LISTA.txt SAIDA.mp4
         Junta os clipes na ordem da lista (um caminho por linha; # comenta), 1280x720 24 fps.
  som    FILME.mp4 DEIXAS.json SAIDA.mp4
         Mixa a trilha única + um som em cada impacto + o som dos clipes baixo, e normaliza em -16 LUFS.
         DEIXAS.json: {"musica": "trilha.mp3", "musica_ate": 20.7, "clipes_db": -14,
                       "deixas": [{"som": "x.wav", "em": 1.2, "db": -3, "por_que": "o fogo cresce"}]}
         Toda deixa precisa de "por_que": som sem motivo não entra.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

FF = shutil.which("ffmpeg") or "ffmpeg"
FP = shutil.which("ffprobe") or "ffprobe"


def roda(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"ffmpeg falhou: {r.stderr.strip()[-600:]}")
    return r


def duracao(arq):
    r = roda([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", arq])
    return float(r.stdout.strip())


def clipe(pasta, saida, fps=24):
    quadros = sorted(f for f in os.listdir(pasta) if f.lower().endswith(".png"))
    if not quadros:
        raise SystemExit(f"nenhum PNG em {pasta}")
    with tempfile.TemporaryDirectory() as t:
        for i, q in enumerate(quadros, 1):
            os.symlink(os.path.abspath(os.path.join(pasta, q)), os.path.join(t, f"{i:05d}.png"))
        roda([FF, "-v", "error", "-y", "-framerate", str(fps), "-i", os.path.join(t, "%05d.png"),
              "-c:v", "libx264", "-pix_fmt", "yuv420p", "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2", saida])
    return saida


def _fileira(arq, de, n, larg=1920):
    """Filtro: n quadros de 1 s a partir de `de`, lado a lado, cada um com larg/n de largura."""
    w = larg // n
    return (f"[{arq}:v]trim=start={de}:duration=1,setpts=PTS-STARTPTS,fps={n},scale={w}:-2,"
            f"tile={n}x1[f{arq}]")


def tira(maquete, filme, saida, de=1.0, n=12):
    fc = ";".join([_fileira(0, de, n), _fileira(1, de, n),
                   "[f0][f1]vstack"])
    roda([FF, "-v", "error", "-y", "-i", maquete, "-i", filme, "-filter_complex", fc,
          "-frames:v", "1", saida])
    return saida


def pontas(clipes, saida):
    with tempfile.TemporaryDirectory() as t:
        pares = []
        for i in range(len(clipes) - 1):
            a, b = os.path.join(t, f"{i}a.png"), os.path.join(t, f"{i}b.png")
            roda([FF, "-v", "error", "-y", "-sseof", "-0.05", "-i", clipes[i], "-frames:v", "1",
                  "-vf", "scale=640:-2", "-update", "1", a])
            roda([FF, "-v", "error", "-y", "-i", clipes[i + 1], "-frames:v", "1", "-vf", "scale=640:-2", b])
            pares += [a, b]
        if not pares:
            raise SystemExit("preciso de pelo menos 2 clipes")
        ent = sum((["-i", p] for p in pares), [])
        k = len(pares) // 2
        fc = "".join(f"[{2*i}][{2*i+1}]hstack[l{i}];" for i in range(k))
        fc += "".join(f"[l{i}]" for i in range(k)) + (f"vstack=inputs={k}" if k > 1 else "copy")
        roda([FF, "-v", "error", "-y", *ent, "-filter_complex", fc, "-frames:v", "1", saida])
    return saida


def le_lista(lista):
    base = os.path.dirname(os.path.abspath(lista))
    out = []
    for ln in open(lista, encoding="utf-8"):
        ln = ln.strip()
        if ln and not ln.startswith("#"):
            out.append(ln if os.path.isabs(ln) else os.path.join(base, ln))
    if not out:
        raise SystemExit("lista vazia")
    return out


def junta(lista, saida):
    clipes = le_lista(lista)
    ent = sum((["-i", c] for c in clipes), [])
    norm = "".join(f"[{i}:v]scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,"
                   f"fps=24,setsar=1[v{i}];" for i in range(len(clipes)))
    fc = norm + "".join(f"[v{i}]" for i in range(len(clipes))) + f"concat=n={len(clipes)}:v=1:a=0[v]"
    roda([FF, "-v", "error", "-y", *ent, "-filter_complex", fc, "-map", "[v]",
          "-c:v", "libx264", "-pix_fmt", "yuv420p", saida])
    return saida


def valida_deixas(d):
    erros = []
    if not d.get("deixas"):
        erros.append("sem deixas")
    for i, x in enumerate(d.get("deixas", [])):
        for k in ("som", "em", "por_que"):
            if not x.get(k) and x.get(k) != 0:
                erros.append(f"deixa {i}: falta '{k}'")
    return erros


def tem_audio(arq):
    r = subprocess.run([FP, "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                        "-of", "csv=p=0", arq], capture_output=True, text=True)
    return bool(r.stdout.strip())


def som(filme, deixas_json, saida):
    d = json.load(open(deixas_json, encoding="utf-8"))
    erros = valida_deixas(d)
    if erros:
        raise SystemExit("deixas.json: " + "; ".join(erros))
    base = os.path.dirname(os.path.abspath(deixas_json))
    p = lambda f: f if os.path.isabs(f) else os.path.join(base, f)
    dur = duracao(filme)
    ent, fc, mix = ["-i", filme], [], []
    k = 1
    if tem_audio(filme):
        fc.append(f"[0:a]volume={d.get('clipes_db', -14)}dB[cl]")
        mix.append("[cl]")
    if d.get("musica"):
        ate = float(d.get("musica_ate", dur))
        ent += ["-i", p(d["musica"])]
        fc.append(f"[{k}:a]atrim=0:{ate},afade=t=out:st={max(0, ate - 0.6)}:d=0.6,"
                  f"volume={d.get('musica_db', -6)}dB[mu]")
        mix.append("[mu]")
        k += 1
    for x in d["deixas"]:
        ent += ["-i", p(x["som"])]
        ms = int(float(x["em"]) * 1000)
        dur_x = f",atrim=0:{x['dura']}" if x.get("dura") else ""
        fc.append(f"[{k}:a]aresample=48000{dur_x},volume={x.get('db', 0)}dB,adelay={ms}|{ms}[d{k}]")
        mix.append(f"[d{k}]")
        k += 1
    fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=longest,"
              f"atrim=0:{dur},loudnorm=I=-16:TP=-1.5:LRA=11[a]")
    roda([FF, "-v", "error", "-y", *ent, "-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[a]",
          "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", saida])
    return saida


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    a = sp.add_parser("clipe"); a.add_argument("pasta"); a.add_argument("saida"); a.add_argument("--fps", type=int, default=24)
    a = sp.add_parser("tira"); a.add_argument("maquete"); a.add_argument("filme"); a.add_argument("saida")
    a.add_argument("--de", type=float, default=1.0); a.add_argument("--n", type=int, default=12)
    a = sp.add_parser("pontas"); a.add_argument("arquivos", nargs="+")
    a = sp.add_parser("junta"); a.add_argument("lista"); a.add_argument("saida")
    a = sp.add_parser("som"); a.add_argument("filme"); a.add_argument("deixas"); a.add_argument("saida")
    o = ap.parse_args(argv)
    if o.cmd == "clipe":
        r = clipe(o.pasta, o.saida, o.fps)
    elif o.cmd == "tira":
        r = tira(o.maquete, o.filme, o.saida, o.de, o.n)
    elif o.cmd == "pontas":
        r = pontas(o.arquivos[:-1], o.arquivos[-1])
    elif o.cmd == "junta":
        r = junta(o.lista, o.saida)
    else:
        r = som(o.filme, o.deixas, o.saida)
    print("ok:", r)


if __name__ == "__main__":
    sys.exit(main())
