"""Testes do kit: python3 -m unittest discover -s testes  (precisa do ffmpeg; o do Blender pula sem Blender)."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "ferramentas"))
import filme  # noqa: E402
import valida_cenas  # noqa: E402


def gera_video(arq, seg=2, cor="red", som=False):
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c={cor}:s=640x360:r=24:d={seg}"]
    if som:
        cmd += ["-f", "lavfi", "-i", f"sine=frequency=300:duration={seg}"]
    cmd += ["-pix_fmt", "yuv420p", arq]
    subprocess.run(cmd, check=True)


def gera_som(arq, seg=0.5, freq=800):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"sine=frequency={freq}:duration={seg}", arq],
                   check=True)


def dims(arq):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "csv=p=0", arq], capture_output=True, text=True, check=True)
    return tuple(int(x) for x in r.stdout.strip().split(","))


def loudness(arq):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", arq, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True)
    linhas = [l for l in r.stderr.splitlines() if l.strip().startswith("I:")]
    return float(linhas[-1].split()[1])


class Ferramentas(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.t, ignore_errors=True)

    def p(self, n):
        return os.path.join(self.t, n)

    def test_tira_tem_duas_fileiras_de_12(self):
        gera_video(self.p("m.mp4"), cor="gray"); gera_video(self.p("f.mp4"), cor="orange")
        filme.tira(self.p("m.mp4"), self.p("f.mp4"), self.p("t.png"), de=0.5)
        w, h = dims(self.p("t.png"))
        self.assertEqual(w, 1920)
        self.assertEqual(h, 2 * (1920 // 12) * 360 // 640)

    def test_junta_soma_duracoes(self):
        for i, c in enumerate(["red", "green", "blue"]):
            gera_video(self.p(f"c{i}.mp4"), seg=1, cor=c)
        with open(self.p("lista.txt"), "w") as f:
            f.write("# ordem do filme\nc0.mp4\nc2.mp4\nc1.mp4\n")
        filme.junta(self.p("lista.txt"), self.p("j.mp4"))
        self.assertAlmostEqual(filme.duracao(self.p("j.mp4")), 3.0, delta=0.15)
        self.assertEqual(dims(self.p("j.mp4")), (1280, 720))

    def test_pontas(self):
        gera_video(self.p("a.mp4"), seg=1); gera_video(self.p("b.mp4"), seg=1, cor="blue")
        gera_video(self.p("c.mp4"), seg=1, cor="green")
        filme.pontas([self.p("a.mp4"), self.p("b.mp4"), self.p("c.mp4")], self.p("p.png"))
        w, h = dims(self.p("p.png"))
        self.assertEqual(w, 1280)
        self.assertEqual(h, 2 * 360)

    def test_som_em_menos_16_lufs(self):
        gera_video(self.p("f.mp4"), seg=4, som=True)
        gera_som(self.p("musica.wav"), seg=4, freq=220)
        gera_som(self.p("baque.wav"), seg=0.4, freq=90)
        json.dump({"musica": "musica.wav", "musica_ate": 3.0,
                   "deixas": [{"som": "baque.wav", "em": 1.0, "db": 0, "por_que": "a aterrissagem"},
                              {"som": "baque.wav", "em": 2.5, "db": -3, "por_que": "a ponte cai"}]},
                  open(self.p("deixas.json"), "w"))
        filme.som(self.p("f.mp4"), self.p("deixas.json"), self.p("s.mp4"))
        self.assertAlmostEqual(filme.duracao(self.p("s.mp4")), 4.0, delta=0.2)
        self.assertAlmostEqual(loudness(self.p("s.mp4")), -16.0, delta=1.5)

    def test_deixa_sem_motivo_e_recusada(self):
        e = filme.valida_deixas({"deixas": [{"som": "x.wav", "em": 1}]})
        self.assertTrue(any("por_que" in x for x in e))
        self.assertTrue(filme.valida_deixas({"deixas": []}))

    def test_clipe_de_quadros(self):
        os.makedirs(self.p("q"))
        for i in range(1, 13):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=gray:s=320x180",
                            "-frames:v", "1", self.p(f"q/q{i:04d}.png")], check=True)
        filme.clipe(self.p("q"), self.p("c.mp4"))
        self.assertAlmostEqual(filme.duracao(self.p("c.mp4")), 0.5, delta=0.1)


class Cenas(unittest.TestCase):
    def test_exemplo_valido(self):
        d = json.load(open(os.path.join(RAIZ, "exemplos/a-ponte/cenas.json"), encoding="utf-8"))
        self.assertEqual(valida_cenas.valida(d), [])

    def test_regras_de_carckhe(self):
        d = json.load(open(os.path.join(RAIZ, "exemplos/a-ponte/cenas.json"), encoding="utf-8"))
        d["cenas"][1]["plano"] = d["cenas"][0]["plano"]   # dois planos iguais em seguida
        d["cenas"][2]["segundos"] = 9                     # cena longa demais
        e = " | ".join(valida_cenas.valida(d))
        self.assertIn("mesmo plano", e)
        self.assertIn("3 a 6 s", e)

    def test_salto_tem_que_passar_o_buraco(self):
        d = json.load(open(os.path.join(RAIZ, "exemplos/a-ponte/cenas.json"), encoding="utf-8"))
        for f in d["cenas"][2]["figurantes"]:
            f["arco"] = 0
        self.assertTrue(any("arco" in x for x in valida_cenas.valida(d)))


class Prompts(unittest.TestCase):
    def test_prompts_md_em_dia_com_o_metodo(self):
        import gera_prompts
        self.assertEqual(open(os.path.join(RAIZ, "PROMPTS.md"), encoding="utf-8").read(), gera_prompts.texto())

    def test_doze_passos_com_prompt(self):
        m = json.load(open(os.path.join(RAIZ, "metodo/metodo.json"), encoding="utf-8"))
        self.assertEqual([p["n"] for p in m["passos"]], list(range(1, 13)))
        for p in m["passos"]:
            self.assertTrue(p["prompts"] and all(x["texto"].strip() for x in p["prompts"]), p["id"])


class Estudio(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import socket
        import time
        import urllib.request
        s = socket.socket(); s.bind(("127.0.0.1", 0)); cls.porta = s.getsockname()[1]; s.close()
        cls.dados = os.path.join(RAIZ, "estudio", "dados")
        cls.havia = os.path.exists(cls.dados)
        cls.proc = subprocess.Popen([sys.executable, os.path.join(RAIZ, "estudio/servidor.py"), str(cls.porta)],
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        cls.url = f"http://127.0.0.1:{cls.porta}"
        for _ in range(50):
            try:
                urllib.request.urlopen(cls.url + "/api/metodo", timeout=1); break
            except Exception:
                time.sleep(0.1)

    @classmethod
    def tearDownClass(cls):
        cls.proc.terminate(); cls.proc.wait()
        if not cls.havia:
            shutil.rmtree(cls.dados, ignore_errors=True)

    def req(self, caminho, dados=None, cab=None):
        import urllib.error
        import urllib.request
        r = urllib.request.Request(self.url + caminho, data=dados, headers=cab or {},
                                   method="POST" if dados is not None else "GET")
        try:
            with urllib.request.urlopen(r, timeout=5) as x:
                return x.status, x.read()
        except urllib.error.HTTPError as e:
            return e.code, e.read()

    def test_pagina_metodo_e_exemplo(self):
        self.assertEqual(self.req("/")[0], 200)
        self.assertEqual(len(json.loads(self.req("/api/metodo")[1])["passos"]), 12)
        self.assertIn("cenas", json.loads(self.req("/api/projeto")[1]))

    def test_nao_entrega_codigo_nem_sai_da_pasta(self):
        self.assertEqual(self.req("/estudio/servidor.py")[0], 404)
        self.assertEqual(self.req("/ferramentas/filme.py")[0], 404)
        self.assertEqual(self.req("/%2e%2e/%2e%2e/etc/passwd")[0], 404)

    def test_video_com_range(self):
        st, corpo = self.req("/prova/maquete-a-ponte.mp4", cab={"Range": "bytes=0-99"})
        self.assertEqual((st, len(corpo)), (206, 100))

    def test_envio_confere_o_conteudo(self):
        png = open(os.path.join(RAIZ, "prova/a-ponte/c1-quadro.png"), "rb").read()
        st, corpo = self.req("/api/arquivo?nome=minha%20foto.png", png)
        self.assertEqual(st, 200)
        cam = json.loads(corpo)["caminho"]
        self.assertTrue(cam.startswith("estudio/dados/arquivos/") and cam.endswith("-minha-foto.png"))
        self.assertEqual(self.req("/" + cam)[0], 200)
        self.assertEqual(self.req("/api/arquivo?nome=x.png", b"nao sou png")[0], 400)
        self.assertEqual(self.req("/api/arquivo?nome=x.exe", b"MZ")[0], 400)

    def test_salva_e_le_o_projeto(self):
        st, _ = self.req("/api/projeto", json.dumps({"titulo": "teste", "cenas": []}).encode(),
                         {"Content-Type": "application/json"})
        self.assertEqual(st, 200)
        self.assertEqual(json.loads(self.req("/api/projeto")[1])["titulo"], "teste")


@unittest.skipUnless(shutil.which("blender"), "sem Blender")
class Maquete(unittest.TestCase):
    def test_blender_gera_quadro_vazio_ficha_e_clipe(self):
        t = tempfile.mkdtemp()
        try:
            cen = {"titulo": "t", "resolucao": [320, 180], "cenas": [{
                "id": "x1", "titulo": "teste", "plano": "aberto", "segundos": 0.5,
                "camera": {"de": [0, -6, 2], "olha": [0, 0, 1], "lente_mm": 35},
                "figurantes": [{"nome": "a", "altura": 1.7, "de": [0, 0], "para": [0, 1]}],
                "cenario": [{"nome": "caixa", "pos": [2, 2, 1], "escala": [1, 1, 1]}]}]}
            json.dump(cen, open(os.path.join(t, "c.json"), "w"))
            r = subprocess.run(["blender", "-b", "--factory-startup", "-P", os.path.join(RAIZ, "blender/maquete.py"),
                                "--", os.path.join(t, "c.json"), os.path.join(t, "s"), "--clipes"],
                               capture_output=True, text=True, timeout=300)
            self.assertIn("MAQUETE OK", r.stdout, r.stderr[-800:])
            for f in ("x1-quadro.png", "x1-vazio.png", "x1.json", "maquete.json"):
                self.assertTrue(os.path.exists(os.path.join(t, "s", f)), f)
            self.assertEqual(len(os.listdir(os.path.join(t, "s", "x1-clipe"))), 12)
            ficha = json.load(open(os.path.join(t, "s", "x1.json")))
            self.assertEqual(ficha["lente_mm"], 35)
        finally:
            shutil.rmtree(t, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
