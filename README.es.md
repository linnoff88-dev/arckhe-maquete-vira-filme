# maquete-vira-filme — Blender dirige, la IA filma

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

[![maquete-vira-filme](https://linnoff88-dev.github.io/arckhe-maquete-vira-filme/guia/)](https://linnoff88-dev.github.io/arckhe-maquete-vira-filme/guia/es/)

## Qué es

**Quieres una película de IA en la que el personaje tenga el mismo rostro en todas las escenas y la cámara quede donde tú la mandaste.**
Deja de pedirle la película entera al generador de video. En este kit gratuito, el método es **maqueta se vuelve película**: Blender arma una maqueta gris de cada escena (cámara, lugar de cada cosa, tiempo), una ficha guarda el rostro de cada personaje y la IA solo pinta encima. Incluye:

- **`blender/maquete.py`**: transforma un `cenas.json` en la maqueta gris, con una cámara por escena, muñecos de tamaño real, el cuadro de cada escena, el mismo cuadro vacío y el clip gris;
- **`ferramentas/valida_cenas.py`**: revisa las reglas de cine antes de abrir Blender (3 a 6 s por escena, nunca dos planos iguales seguidos, primer plano temprano, salto que pasa el hueco);
- **`ferramentas/filme.py`**: clip a partir de los cuadros, tira de revisión de movimiento, empalmes, montaje y sonido (una pista, un sonido por impacto, −16 LUFS), todo en ffmpeg;
- **el Estudio de la película** (`estudio/`): app en tu computadora para personajes, escenas, cuadros iniciales A/B, clips, lista de cortes y los prompts;
- **los 12 pasos con los prompts listos** en portugués (`PROMPTS.md`), de la ficha del personaje al sonido.

Tú decides y apruebas; quien escribe el código y corre Blender es Claude Code o Codex. Guía completa: https://linnoff88-dev.github.io/arckhe-maquete-vira-filme/guia/es/

## Para empezar: pega este pedido en Claude Code (o en Codex)

```text
Lee el repositorio https://github.com/linnoff88-dev/arckhe-maquete-vira-filme (README, PROMPTS.md, blender/maquete.py y exemplos/a-ponte/cenas.json). Verifica que Blender y ffmpeg estén instalados y dime las versiones. Corre las pruebas (python3 -m unittest discover -s testes). Después pregúntame la historia de mi película en una frase y las escenas, escribe mi cenas.json, corre valida_cenas.py y la maqueta con --escala 0.5, y muéstrame un cuadro de cada escena. ESPERA mi OK antes de generar clips. No instales ni descargues nada sin mi sí.
```

## El proceso, de principio a fin

| # | paso | comando | quién lo hace |
|---|---|---|---|
| 1 | ficha de cada personaje (frente, espalda, rostro), genera varias y fija una | prompt 01 en `PROMPTS.md`, en el generador de imagen | 🧠 tú |
| 2 | escribir las escenas y el `cenas.json` | prompt 03 | 🧠 tú + 🤖 Claude/Codex |
| 3 | revisar las reglas de cine | `python3 ferramentas/valida_cenas.py cenas.json` | ⚙️ script |
| 4 | armar la maqueta gris y aprobar un cuadro por escena | `blender -b --factory-startup -P blender/maquete.py -- cenas.json maquete/ --escala 0.5` | ⚙️ script + 🧠 tú |
| 5 | generar los clips grises (solo después del OK) | el mismo comando con `--clipes`, después `python3 ferramentas/filme.py clipe maquete/c1-clipe maquete/c1.mp4` | ⚙️ script |
| 6 | foto del lugar de cada escena (cuadro vacío → lugar real) | prompt 04, en el generador de imagen | 🧠 tú |
| 7 | cuadro inicial de cada escena, opciones A y B | prompt 05 | 🧠 tú |
| 8 | clips: primer plano por la maqueta, acción por el cuadro inicial | prompts 06 y 07, en el generador de video | 🧠 tú |
| 9 | revisar movimiento y empalmes | `python3 ferramentas/filme.py tira …` y `… pontas …` | ⚙️ script + 🧠 tú |
| 10 | montar | `python3 ferramentas/filme.py junta lista.txt filme-sem-som.mp4` | ⚙️ script |
| 11 | sonido: lista de señales y mezcla en −16 LUFS | prompt 10 + `python3 ferramentas/filme.py som filme-sem-som.mp4 deixas.json filme.mp4` | 🤖 Claude/Codex + ⚙️ script |
| 12 | voz propia y boca sincronizada (opcional) | prompt 11 | 🧠 tú |

Todo esto organizado en una sola pantalla: `python3 estudio/servidor.py` y abre http://127.0.0.1:4870

## Instalación técnica

### Requisitos previos

- **Python 3** (ya viene en Mac y Linux; en Windows, python.org).
- **Blender** (gratis, blender.org). Probado aquí en la 4.0.2; el script también fue escrito para la 5.x. Corre sin ventana y sin tarjeta de video (motor Workbench).
- **ffmpeg** (gratis).
- **Claude Code o Codex**, para escribir el `cenas.json`, correr los comandos y las señales de sonido.
- Un **generador de imagen** que acepte imagen de referencia y un **generador de video** que acepte imagen inicial (ejemplos: el image_gen de ChatGPT/Codex; Kling o Seedance para video). Estos se pagan aparte y quedan fuera del kit.

### Archivos

| archivo | qué es |
|---|---|
| `blender/maquete.py` | `cenas.json` → cuadro, cuadro vacío, ficha JSON y clip gris de cada escena |
| `exemplos/a-ponte/cenas.json` | película de ejemplo: 4 escenas (una repartidora y el perro huyen de la crecida por el puente viejo) |
| `ferramentas/valida_cenas.py` | reglas de cine antes de Blender |
| `ferramentas/filme.py` | `clipe`, `tira`, `pontas`, `junta`, `som` |
| `metodo/metodo.json` | los 12 pasos y los prompts (fuente única) |
| `PROMPTS.md` | los mismos 12 pasos para leer y copiar (generado desde el JSON) |
| `estudio/` | el Estudio de la película: `servidor.py` (solo biblioteca estándar, escucha solo en tu computadora) + `index.html` |
| `prova/` | la maqueta real del ejemplo: cuadros, cuadros vacíos, fichas y `maquete-a-ponte.mp4` |
| `LIMITES.md` | lo que este kit no hace y lo que no se probó aquí |
| `testes/` | 17 pruebas |

### Prueba rápida (1 minuto)

```bash
python3 -m unittest discover -s testes
python3 ferramentas/valida_cenas.py exemplos/a-ponte/cenas.json
blender -b --factory-startup -P blender/maquete.py -- exemplos/a-ponte/cenas.json /tmp/maquete --escala 0.5
```

Medido aquí (Blender 4.0.2, solo CPU): las 4 escenas del ejemplo, con clips, en 57 s y menos de 0,5 GB de memoria.

## Por qué la maqueta gris

- **La cámara queda tuya.** El generador de video inventa ángulos cuando no tiene referencia. La maqueta fija lente, altura y hacia dónde mira.
- **El rostro no cambia.** La ficha va en cada pedido; el cuadro inicial junta ficha + lugar + cámara en una sola imagen.
- **Equivocarse cuesta poco.** Corregir una cámara en la maqueta toma segundos y no gasta nada; corregir en un clip pagado cuesta otro clip.
- **Muñeco sin piernas.** El generador copia todo movimiento que ve: una pierna rígida en la maqueta se vuelve una carrera rígida en la película. Por eso los muñecos solo se deslizan, y en acción grande el clip empieza por el cuadro inicial, sin la maqueta.

## Otros kits de película del ARCKHÉ AI

| kit | cuándo usar |
|---|---|
| [filme-blender-claude](https://github.com/linnoff88-dev/arckhe-filme-blender-claude) | toda la película sale de Blender, en 3D, sin generador de video |
| **maquete-vira-filme** (este) | película con aspecto de filmación real: Blender solo planifica, la IA da el visual |

## Licencia

MIT. Los prompts, el código, el ejemplo y la prueba son del ARCKHÉ AI.
