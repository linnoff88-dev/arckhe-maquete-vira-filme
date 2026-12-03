"""maquete.py — monta a MAQUETE CINZA do filme no Blender a partir de um cenas.json.

Uma câmera por cena, figurantes (blocos coloridos no tamanho real, sem braço nem perna mexendo),
o cenário em cinza liso e, para cada cena:
  - <id>-quadro.png   o quadro de conferência (com os figurantes)
  - <id>-vazio.png    o mesmo quadro sem ninguém (vira a "foto do lugar" no gerador de imagem)
  - <id>.json         a ficha da cena: lugar, lente, câmera, o que se move e quando
  - <id>-clipe/       (só com --clipes) os quadros do movimento, para virar MP4 com o ffmpeg

Roda sem janela, no Blender 4.x ou 5.x:
    blender -b --factory-startup -P blender/maquete.py -- exemplos/a-ponte/cenas.json saida/ [--clipes] [--escala 0.5]

Motor de render: Workbench (cinza, rápido, sem placa de vídeo). Kit maquete-vira-filme (ARCKHÉ AI), licença MIT.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector


def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if len(a) < 2:
        raise SystemExit("uso: blender -b -P maquete.py -- cenas.json pasta_saida [--clipes] [--escala 0.5]")
    opts = {"cenas": a[0], "saida": a[1], "clipes": "--clipes" in a, "escala": 1.0}
    if "--escala" in a:
        opts["escala"] = float(a[a.index("--escala") + 1])
    return opts


def limpa():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.timeline_markers.clear()  # marcador com câmera passa por cima de scene.camera
    return sc


def material(nome, cor):
    m = bpy.data.materials.get(nome) or bpy.data.materials.new(nome)
    m.diffuse_color = (*cor, 1.0)
    return m


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def bloco(nome, tipo, pos, escala, cor, rot_z=0.0, colecao=None):
    if tipo == "cilindro":
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, location=pos)
    elif tipo == "esfera":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, location=pos)
    elif tipo == "cone":
        bpy.ops.mesh.primitive_cone_add(vertices=16, location=pos)
    else:
        bpy.ops.mesh.primitive_cube_add(location=pos)
    o = bpy.context.active_object
    o.name = nome
    o.scale = escala
    o.rotation_euler[2] = math.radians(rot_z)
    o.data.materials.append(material(f"m-{cor}", hex_rgb(cor)))
    if colecao is not None:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        colecao.objects.link(o)
    return o


def figurante(f, colecao):
    """Bloco no tamanho real: corpo (cor da roupa) + cabeça. Sem membros: o gerador de vídeo copia
    todo movimento que vê, e perna dura na maquete vira corrida dura no filme."""
    alt = float(f.get("altura", 1.7))
    larg = float(f.get("largura", alt * 0.26))
    x, y = f["de"]
    corpo = bloco(f["nome"], "cubo", (x, y, alt * 0.42), (larg / 2, larg / 3, alt * 0.42),
                  f.get("cor", "#b03030"), colecao=colecao)
    cab = bloco(f["nome"] + "-cabeca", "esfera", (x, y, alt * 0.84 + alt * 0.08), (alt * 0.08,) * 3,
                f.get("cor_cabeca", "#c8a080"), colecao=colecao)
    return [corpo, cab]


def mira(cam, alvo):
    d = Vector(alvo) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def render_cfg(sc, w, h, escala):
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "STUDIO"
    sc.display.shading.color_type = "MATERIAL"
    sc.display.shading.show_shadows = True
    sc.display.shading.show_cavity = True
    sc.render.resolution_x = int(w * escala)
    sc.render.resolution_y = int(h * escala)
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.fps = 24
    world = bpy.data.worlds.new("ceu") if not sc.world else sc.world
    sc.world = world
    world.color = (0.62, 0.64, 0.66)


def monta_cena(cena, geral, saida, clipes, escala):
    sc = limpa()
    w, h = geral.get("resolucao", [1280, 720])
    render_cfg(sc, w, h, escala)
    cinza = geral.get("cinza", "#9a9a9a")
    # chão
    if not cena.get("sem_chao"):
        bloco("chao", "cubo", (0, 0, -0.05), (200, 200, 0.05), "#8c8c8c")
    # cenário: tudo cinza liso (sem textura): fogo, árvore e fumaça viram formas simples
    for i, b in enumerate(cena.get("cenario", [])):
        bloco(b.get("nome", f"b{i}"), b.get("tipo", "cubo"), b["pos"], b["escala"], b.get("cor", cinza),
              b.get("rot_z", 0.0))
    # figurantes numa coleção própria, para o quadro vazio
    col = bpy.data.collections.new("figurantes")
    sc.collection.children.link(col)
    figs = [(f, figurante(f, col)) for f in cena.get("figurantes", [])]
    # câmera
    cdef = cena["camera"]
    bpy.ops.object.camera_add(location=cdef["de"])
    cam = bpy.context.active_object
    cam.data.lens = float(cdef.get("lente_mm", 35))
    sc.camera = cam
    seg = float(cena.get("segundos", 5))
    n = max(2, int(round(seg * sc.render.fps)))
    sc.frame_start, sc.frame_end = 1, n
    # movimento: câmera e figurantes deslizam em linha reta (interpolação linear)
    alvo_de = cdef.get("olha", [0, 0, 1])
    alvo_ate = cdef.get("olha_ate", alvo_de)
    cam_ate = cdef.get("ate", cdef["de"])
    for fr, pos, alvo in ((1, cdef["de"], alvo_de), (n, cam_ate, alvo_ate)):
        cam.location = pos
        mira(cam, alvo)
        cam.keyframe_insert("location", frame=fr)
        cam.keyframe_insert("rotation_euler", frame=fr)
    for f, partes in figs:
        ate = f.get("para", f["de"])
        for o in partes:
            z = o.location.z
            o.location = (*f["de"], z)
            o.keyframe_insert("location", frame=1)
            o.location = (*ate, z)
            o.keyframe_insert("location", frame=n)
            if f.get("arco"):  # salto: sobe no meio do caminho (a física tem que ficar clara)
                m = (n + 1) // 2
                o.location = ((f["de"][0] + ate[0]) / 2, (f["de"][1] + ate[1]) / 2, z + float(f["arco"]))
                o.keyframe_insert("location", frame=m)
    for o in [cam] + [o for _, ps in figs for o in ps]:
        ad = o.animation_data
        if ad and ad.action and hasattr(ad.action, "fcurves"):
            try:
                for fc in ad.action.fcurves:
                    for k in fc.keyframe_points:
                        k.interpolation = "LINEAR"
            except Exception:  # Blender 5: action em camadas; fica a interpolação padrão
                pass
    meio = max(1, n // 2)
    sc.frame_set(meio)
    cid = cena["id"]
    sc.render.filepath = os.path.join(saida, f"{cid}-quadro.png")
    bpy.ops.render.render(write_still=True)
    col.hide_render = True
    sc.render.filepath = os.path.join(saida, f"{cid}-vazio.png")
    bpy.ops.render.render(write_still=True)
    col.hide_render = False
    if clipes:
        pasta = os.path.join(saida, f"{cid}-clipe")
        os.makedirs(pasta, exist_ok=True)
        sc.render.filepath = os.path.join(pasta, "q")
        bpy.ops.render.render(animation=True)
    ficha = {
        "id": cid,
        "titulo": cena.get("titulo", cid),
        "lugar": cena.get("lugar", ""),
        "acao": cena.get("acao", ""),
        "segundos": seg,
        "quadros": n,
        "fps": sc.render.fps,
        "lente_mm": cam.data.lens,
        "camera": {"de": cdef["de"], "ate": cam_ate, "olha": alvo_de, "olha_ate": alvo_ate},
        "tamanho_do_plano": cena.get("plano", ""),
        "figurantes": [{"nome": f["nome"], "altura": f.get("altura", 1.7), "de": f["de"],
                        "para": f.get("para", f["de"]), "arco": f.get("arco", 0)} for f, _ in figs],
        "arquivos": {"quadro": f"{cid}-quadro.png", "vazio": f"{cid}-vazio.png",
                     "clipe": f"{cid}-clipe/" if clipes else None},
    }
    with open(os.path.join(saida, f"{cid}.json"), "w", encoding="utf-8") as fh:
        json.dump(ficha, fh, ensure_ascii=False, indent=1)
    return ficha


def main():
    o = args()
    with open(o["cenas"], encoding="utf-8") as fh:
        filme = json.load(fh)
    os.makedirs(o["saida"], exist_ok=True)
    fichas = [monta_cena(c, filme, os.path.abspath(o["saida"]), o["clipes"], o["escala"])
              for c in filme["cenas"]]
    resumo = {"filme": filme.get("titulo", ""), "blender": bpy.app.version_string,
              "cenas": [f["id"] for f in fichas]}
    with open(os.path.join(o["saida"], "maquete.json"), "w", encoding="utf-8") as fh:
        json.dump(resumo, fh, ensure_ascii=False, indent=1)
    print("MAQUETE OK", json.dumps(resumo, ensure_ascii=False))


if __name__ == "__main__":
    main()
