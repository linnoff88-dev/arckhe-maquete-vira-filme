# maquete-vira-filme — o Blender dirige, a IA filma

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

[![maquete-vira-filme](capa/capa.png)](https://linnoff88-dev.github.io/arckhe-maquete-vira-filme/guia/)

## O que é

**Você quer um filme de IA em que o personagem tenha o mesmo rosto em todas as cenas e a câmera fique onde você mandou.**
Pare de pedir o filme inteiro para o gerador de vídeo. Neste kit gratuito, o método é **maquete vira filme**: o Blender monta uma maquete cinza de cada cena (câmera, lugar de cada coisa, tempo), uma ficha guarda o rosto de cada personagem e a IA só pinta por cima. Ele traz:

- **`blender/maquete.py`**: transforma um `cenas.json` na maquete cinza, com uma câmera por cena, bonecos no tamanho real, o quadro de cada cena, o mesmo quadro vazio e o clipe cinza;
- **`ferramentas/valida_cenas.py`**: confere as regras de carckhe antes de abrir o Blender (3 a 6 s por cena, nunca dois planos iguais em seguida, close cedo, salto que passa o buraco);
- **`ferramentas/filme.py`**: clipe a partir dos quadros, tira de conferência de movimento, emendas, montagem e som (uma trilha, um som por impacto, −16 LUFS), tudo no ffmpeg;
- **o Estúdio do filme** (`estudio/`): app no seu computador para personagens, cenas, quadros iniciais A/B, clipes, lista de cortes e os prompts;
- **os 12 passos com os prompts prontos** em português (`PROMPTS.md`), da ficha do personagem ao som.

Você decide e aprova; quem escreve o código e roda o Blender é o Claude Code ou o Codex. Guia completo: https://linnoff88-dev.github.io/arckhe-maquete-vira-filme/guia/

## Para começar: cole este pedido no Claude Code (ou no Codex)

```text
Leia o repositório https://github.com/linnoff88-dev/arckhe-maquete-vira-filme (README, PROMPTS.md, blender/maquete.py e exemplos/a-ponte/cenas.json). Confira se o Blender e o ffmpeg estão instalados e me diga as versões. Rode os testes (python3 -m unittest discover -s testes). Depois me pergunte a história do meu filme em uma frase e as cenas, escreva o meu cenas.json, rode o valida_cenas.py e a maquete com --escala 0.5, e me mostre um quadro de cada cena. ESPERE o meu OK antes de gerar clipes. Não instale nem baixe nada sem o meu sim.
```

## O processo, do início ao fim

| # | passo | comando | quem faz |
|---|---|---|---|
| 1 | ficha de cada personagem (frente, costas, rosto), gere várias e trave uma | prompt 01 em `PROMPTS.md`, no gerador de imagem | 🧠 você |
| 2 | escrever as cenas e o `cenas.json` | prompt 03 | 🧠 você + 🤖 Claude/Codex |
| 3 | conferir as regras de carckhe | `python3 ferramentas/valida_cenas.py cenas.json` | ⚙️ script |
| 4 | montar a maquete cinza e aprovar um quadro por cena | `blender -b --factory-startup -P blender/maquete.py -- cenas.json maquete/ --escala 0.5` | ⚙️ script + 🧠 você |
| 5 | gerar os clipes cinzas (só depois do OK) | o mesmo comando com `--clipes`, depois `python3 ferramentas/filme.py clipe maquete/c1-clipe maquete/c1.mp4` | ⚙️ script |
| 6 | foto do lugar de cada cena (quadro vazio → lugar real) | prompt 04, no gerador de imagem | 🧠 você |
| 7 | quadro inicial de cada cena, opções A e B | prompt 05 | 🧠 você |
| 8 | clipes: close pela maquete, ação pelo quadro inicial | prompts 06 e 07, no gerador de vídeo | 🧠 você |
| 9 | conferir movimento e emendas | `python3 ferramentas/filme.py tira …` e `… pontas …` | ⚙️ script + 🧠 você |
| 10 | montar | `python3 ferramentas/filme.py junta lista.txt filme-sem-som.mp4` | ⚙️ script |
| 11 | som: lista de deixas e mixagem em −16 LUFS | prompt 10 + `python3 ferramentas/filme.py som filme-sem-som.mp4 deixas.json filme.mp4` | 🤖 Claude/Codex + ⚙️ script |
| 12 | voz própria e boca sincronizada (opcional) | prompt 11 | 🧠 você |

Tudo isso organizado numa tela: `python3 estudio/servidor.py` e abra http://127.0.0.1:4870

## Instalação técnica

### Pré-requisitos

- **Python 3** (já vem no Mac e no Linux; no Windows, python.org).
- **Blender** (grátis, blender.org). Testado aqui no 4.0.2; o script também foi escrito para o 5.x. Roda sem janela e sem placa de vídeo (motor Workbench).
- **ffmpeg** (grátis).
- **Claude Code ou Codex**, para escrever o `cenas.json`, rodar os comandos e as deixas de som.
- Um **gerador de imagem** que aceite imagem de referência e um **gerador de vídeo** que aceite imagem inicial (exemplos: o image_gen do ChatGPT/Codex; Kling ou Seedance para vídeo). Esses são pagos à parte e ficam fora do kit.

### Arquivos

| arquivo | o que é |
|---|---|
| `blender/maquete.py` | `cenas.json` → quadro, quadro vazio, ficha JSON e clipe cinza de cada cena |
| `exemplos/a-ponte/cenas.json` | filme de exemplo: 4 cenas (uma entregadora e o cachorro fogem da cheia pela ponte velha) |
| `ferramentas/valida_cenas.py` | regras de carckhe antes do Blender |
| `ferramentas/filme.py` | `clipe`, `tira`, `pontas`, `junta`, `som` |
| `metodo/metodo.json` | os 12 passos e os prompts (fonte única) |
| `PROMPTS.md` | os mesmos 12 passos para ler e copiar (gerado do JSON) |
| `estudio/` | o Estúdio do filme: `servidor.py` (só biblioteca padrão, escuta só no seu computador) + `index.html` |
| `prova/` | a maquete do exemplo de verdade: quadros, quadros vazios, fichas e `maquete-a-ponte.mp4` |
| `LIMITES.md` | o que este kit não faz e o que não foi testado aqui |
| `testes/` | 17 testes |

### Teste rápido (1 minuto)

```bash
python3 -m unittest discover -s testes
python3 ferramentas/valida_cenas.py exemplos/a-ponte/cenas.json
blender -b --factory-startup -P blender/maquete.py -- exemplos/a-ponte/cenas.json /tmp/maquete --escala 0.5
```

Medido aqui (Blender 4.0.2, só CPU): as 4 cenas do exemplo, com clipes, em 57 s e menos de 0,5 GB de memória.

## Por que a maquete cinza

- **A câmera fica sua.** O gerador de vídeo inventa ângulo quando não tem referência. A maquete fixa lente, altura e para onde olha.
- **O rosto não muda.** A ficha vai em todo pedido; o quadro inicial junta ficha + lugar + câmera numa imagem só.
- **Errar custa pouco.** Corrigir uma câmera na maquete leva segundos e não gasta nada; corrigir num clipe pago custa outro clipe.
- **Boneco sem perna.** O gerador copia todo movimento que vê: perna dura na maquete vira corrida dura no filme. Por isso os bonecos só deslizam, e em ação grande o clipe começa pelo quadro inicial, sem a maquete.

## Outros kits de filme do ARCKHÉ AI

| kit | quando usar |
|---|---|
| [filme-blender-claude](https://github.com/linnoff88-dev/arckhe-filme-blender-claude) | o filme inteiro sai do Blender, em 3D, sem gerador de vídeo |
| **maquete-vira-filme** (este) | filme com cara de filmagem real: o Blender só planeja, a IA dá o visual |

## Licença

MIT. Os prompts, o código, o exemplo e a prova são do ARCKHÉ AI.
