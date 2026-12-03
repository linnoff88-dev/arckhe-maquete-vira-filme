# CLAUDE.md — maquete-vira-filme

Kit "maquete vira filme": o Blender monta a maquete cinza (câmera e lugar de cada coisa), a ficha guarda o rosto, o gerador de imagem/vídeo só pinta por cima. Autor dos commits: `linnoff88-dev <linnoff88-dev@gmail.com>`.

- Prompts: edite só `metodo/metodo.json` e rode `python3 ferramentas/gera_prompts.py` (o teste barra PROMPTS.md desatualizado).
- Antes de abrir o Blender: `python3 ferramentas/valida_cenas.py cenas.json`. Quadros aprovados antes de `--clipes`.
- Nunca baixe modelos nem instale nada sem o sim de quem pediu. Gerador de imagem/vídeo pago só com o OK dele.
- Sem fonte de terceiros (autor, curso, comunidade, marca de serviço, link de desconto) em nada do repo.
- Testes: `python3 -m unittest discover -s testes` (17). Guia em `guia/` (PT/EN/ES); mudou o PT, retraduza.

## Self-learning

When I correct you, or you catch yourself making a mistake: before continuing, add the lesson as a one-line rule under ## Lessons, so it never happens again.

## Lessons
