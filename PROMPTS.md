# Os 12 passos e os prompts prontos

> Gerado de `metodo/metodo.json` por `ferramentas/gera_prompts.py`. Não edite à mão: edite o JSON.

**A ideia:** O Blender decide a câmera e o lugar de cada coisa. A ficha decide quem aparece. A foto do lugar decide como o mundo é. O gerador de vídeo só junta as três.

Preencha o que está entre [colchetes]. Mantenha o resto.

- [01 · Faça a ficha de cada personagem](#01-ficha)
- [02 · Pegue modelos 3D grátis (só se precisar)](#02-modelos)
- [03 · Monte a maquete cinza no Blender](#03-maquete)
- [04 · Transforme o quadro vazio na foto do lugar](#04-lugar)
- [05 · Faça o quadro inicial de cada cena](#05-inicio)
- [06 · Clipe de close: a maquete dá a câmera](#06-close)
- [07 · Clipe de ação: comece pelo quadro inicial](#07-acao)
- [08 · Confira o movimento com a tira de quadros](#08-conferir)
- [09 · Monte o filme](#09-montagem)
- [10 · Uma trilha só e um som em cada impacto](#10-som)
- [11 · Voz de verdade e boca sincronizada](#11-voz)
- [12 · Render fora do computador (opcional)](#12-render)

<a id="01-ficha"></a>
## 01 · Faça a ficha de cada personagem

**Por quê:** O gerador de vídeo esquece o rosto de uma cena para outra. A ficha é UMA imagem com o personagem de frente, de costas e o rosto em close, e vai junto em todo pedido. Gere umas 8, escolha a mais parecida e trave: a partir daí, só essa.

**Onde roda:** Gerador de imagem que aceita fotos de referência (exemplo: o image_gen do ChatGPT/Codex). Formato 16:9, a maior qualidade que ele tiver.

### Ficha de pessoa (com as suas fotos)

```text
Ficha de referência fotográfica da MESMA pessoa das fotos anexadas. [Foto 1: rosto de frente]. [Foto 2: outro ângulo do rosto]. [Foto 3: corpo inteiro]. [Fotos 4 e 5: close de pinta, cicatriz ou tatuagem, se houver].
Três vistas da mesma pessoa num fundo liso cinza-claro de estúdio, luz suave e uniforme:
(1) ESQUERDA: corpo inteiro, de frente, da cabeça aos pés, rosto neutro, braços soltos um pouco afastados do corpo.
(2) MEIO: corpo inteiro, de costas, mesma pose e mesma escala.
(3) DIREITA: close grande da cabeça e dos ombros, de frente, olhando para a câmera, ocupando o terço direito.
Rosto e cabeça iguais à foto 1: [pele, olhos, cabelo, barba, óculos ou boné].
Corpo: [idade, altura, porte, em palavras fortes].
Roupa: [peça por peça].
Marcas, copiadas das fotos 4 e 5: [onde fica cada uma e como é]. Nenhuma outra marca.
Foco nítido, muito detalhe, pele natural. Sem texto, sem rótulos, sem bordas, sem outras vistas.
```

### Ficha de bicho de estimação

```text
Ficha de referência fotográfica de UM [espécie e raça], o MESMO animal das fotos anexadas, mostrado três vezes num fundo liso cinza-claro, luz suave: (1) corpo inteiro de lado, parado, com o rabo inteiro no quadro; (2) corpo inteiro de frente; (3) close grande do focinho. Igual às fotos: [cores da pelagem, manchas, orelhas, rabo, coleira]. Idêntico nas três vistas. Foco nítido. Sem texto, sem rótulos, sem objetos.
```

### Ficha de produto ou mascote da marca

```text
Ficha de referência fotográfica do MESMO [produto ou mascote] das fotos anexadas, mostrado quatro vezes lado a lado no mesmo tamanho, num fundo liso cinza-claro de estúdio, luz suave: de frente, três-quartos, de lado e de trás. Igual às fotos: [formato, cores exatas, materiais, rótulo ou detalhes que não podem mudar]. Idêntico nas quatro vistas. Foco nítido. Sem texto novo, sem outros objetos.
```

### Ficha de criatura inventada

```text
Ficha de design de criatura, fotográfica: a MESMA [criatura] mostrada quatro vezes lado a lado, mesmo tamanho, espaçadas por igual, corpo e cauda inteiros no quadro. Da esquerda para a direita: de frente, três-quartos, perfil virado para a esquerda, de costas. [Pele ou escamas, cores, olhos, chifres, asas, cauda, em detalhe]. Design idêntico nas quatro vistas. Fundo liso cinza-médio de estúdio, luz suave sem sombra dura, foco nítido. Sem texto, sem rótulos, sem fogo, sem objetos.
```

**Confira:** Use fotos suas, do seu bicho ou de personagem inventado. Nunca faça ficha de outra pessoa real. Nada escrito na ficha: texto e rótulo confundem o gerador.

<a id="02-modelos"></a>
## 02 · Pegue modelos 3D grátis (só se precisar)

**Por quê:** Para planejar a câmera, a maquete só precisa de formas simples. Modelo pronto economiza horas quando você quer uma foto parada bonita do mundo. Para o filme, a maquete continua cinza.

**Onde roda:** Claude Code ou Codex, na pasta do projeto. Acervos com licença livre (exemplo: Poly Haven, licença CC0).

### Buscar modelos livres

```text
Procure modelos 3D grátis que eu possa usar como marcação no Blender: [o que eu preciso: árvores, pedras, ponte, casas]. Só acervos com licença CC0 ou CC-BY (exemplo: Poly Haven). Para cada um, me dê o nome, o link, a licença e o que ele substitui na cena. Baixe só depois do meu OK, para a pasta modelos/, e anote a licença de cada um em modelos/LICENCAS.md.
```

**Confira:** Leia a licença de cada modelo antes de usar em trabalho pago.

<a id="03-maquete"></a>
## 03 · Monte a maquete cinza no Blender

**Por quê:** Você escreve as cenas; a IA escreve o cenas.json; o maquete.py monta tudo: cenário cinza liso, bonecos coloridos no tamanho real e uma câmera por cena. Corrigir aqui custa quase nada; corrigir depois custa um clipe pago.

**Onde roda:** Claude Code ou Codex + Blender (grátis). Roda sem janela, sem placa de vídeo.

### Do roteiro ao cenas.json

```text
Leia blender/maquete.py e exemplos/a-ponte/cenas.json deste kit. Escreva o cenas.json do MEU filme no mesmo formato.
A história: [uma frase].
As cenas, de 3 a 6 segundos cada:
1. [lugar]. [o que acontece]. Câmera: [lente, altura, movimento]. Plano: [close, médio, aberto].
2. [...]
Regras:
- Cenário todo cinza liso. Fogo, fumaça, água e árvore viram formas simples.
- Personagens são bonecos nas cores reais da roupa e no tamanho real: [personagem: cor, altura].
- Nada de braço ou perna mexendo: o boneco desliza e só muda de lugar. Quem dá vida é o gerador de vídeo.
- Um close no rosto nas 2 primeiras cenas. Corte novo a cada 3 a 5 s. Nunca dois planos iguais em seguida.
- Física clara: salto tem 'arco' e passa o buraco com folga.
Depois rode: python3 ferramentas/valida_cenas.py cenas.json, corrija o que ele apontar, e rode: blender -b --factory-startup -P blender/maquete.py -- cenas.json maquete/ --escala 0.5
Me mostre um quadro de cada cena (maquete/<id>-quadro.png) e ESPERE o meu OK antes de gerar os clipes (--clipes).
```

**Confira:** Cinza e quadrado é o certo. Confira a câmera, o tamanho das pessoas no quadro e a ordem dos planos.

<a id="04-lugar"></a>
## 04 · Transforme o quadro vazio na foto do lugar

**Por quê:** O quadro vazio (<id>-vazio.png) fixa a câmera e as formas grandes. A foto do lugar diz ao gerador de vídeo como o mundo é: pedra, luz, clima. Uma por cena. Sem ela, o castelo continua um bloco cinza.

**Onde roda:** Gerador de imagem que aceita imagem de referência. Imagem 1 = o quadro vazio. Imagem 2 (opcional) = uma foto do tipo de lugar. Imagem 3 (opcional) = uma foto com a cor que você quer.

### Foto do lugar

```text
A imagem 1 é uma maquete cinza feita no Blender. Transforme numa foto de filme realista, de carckhe. Mantenha exatamente a câmera ([lente], [altura da câmera], [para onde olha]) e a disposição da imagem 1. Tire qualquer figura: SEM pessoas, SEM animais. O lugar: [o lugar], parecido com a imagem 2, [3 a 5 coisas dele: materiais, objetos, clima]. [a luz e o clima], com a cor da imagem 3. Hiper-realista, sem texto.
```

### Trocar o estilo do filme inteiro

```text
Mesma foto do lugar, outro estilo: troque só a última frase por uma destas e gere de novo.
- Carckhe: 'pintura de cenário de filme épico, luz dourada de amanhecer, raios de luz na névoa, contraste profundo'.
- Animação desenhada: 'fundo pintado à mão de longa de animação, guache e aquarela, cores vivas, contorno fino'.
- Massinha: 'maquete de stop-motion em massinha, marcas de dedo, luz de estúdio quente, profundidade de campo curta'.
- Neon: 'arte conceitual neon à noite na chuva, bordas com luz magenta e ciano, névoa azul-petróleo'.
```

**Confira:** Peça SEM pessoas e SEM animais: os personagens entram no passo seguinte.

<a id="05-inicio"></a>
## 05 · Faça o quadro inicial de cada cena

**Por quê:** O quadro inicial é a foto do momento congelado: a câmera da maquete + as fichas + o lugar. Em cena de ação grande, começar o clipe por ele funciona melhor do que pela maquete. Faça duas opções (A e B) e escolha uma.

**Onde roda:** Gerador de imagem. Imagem 1 = o quadro da maquete. Imagem 2 = a ficha do herói. Imagem 3 = a ficha do bicho (se tiver).

### Quadro inicial

```text
Foto de filme realista, de carckhe, de um [gênero]. A imagem 1 é uma maquete cinza do Blender: mantenha exatamente a câmera ([lente], [onde a câmera está], [para onde olha]) e a disposição. As figuras cinzas são bonecos de marcação: não copie a forma nem a cor deles. A imagem 2 é o herói: a mesma pessoa da ficha, mesmo rosto, mesmo cabelo, mesma roupa ([a roupa]). A imagem 3 é [o bicho]: o mesmo animal da ficha. O lugar: [o lugar e a luz]. O momento: [a ação congelada no meio do movimento, com peso real]. Hiper-realista, borrão de movimento de verdade, grão fino de filme, sem texto.
```

**Confira:** Aprove todo quadro inicial com pessoa antes de gerar o clipe.

<a id="06-close"></a>
## 06 · Clipe de close: a maquete dá a câmera

**Por quê:** Em plano fechado, o clipe cinza da maquete vai como vídeo de referência só da câmera, do enquadramento e do tempo. O movimento de verdade você escreve em palavras: pés, braços, respiração, rosto, roupa.

**Onde roda:** Gerador de vídeo que aceita vídeo e imagens de referência (exemplos: Kling, Seedance). Teste antes os 4 a 6 s mais difíceis.

### Clipe de close

```text
Uma tomada de um filme de [gênero] com atores reais, filmada numa câmera de carckhe de verdade. Hiper-realista. Nada de animação ou cara de videogame.
O QUE É CADA REFERÊNCIA
- Vídeo 1: uma maquete cinza. Use SÓ para a câmera, o enquadramento e o tempo: [lente, movimento da câmera, quem está onde]. As figuras cinzas são bonecos parados de marcação: não copie o jeito deles nem mostre corpo duro, deslizando ou congelado.
- Imagem 1: o rosto do herói. Imagem 2: o corpo e a roupa do herói. Imagem 3: [o bicho].
- Imagem 4: o lugar e o visual. Monte [o lugar] igual à imagem 4: [3 a 5 detalhes].
A ATUAÇÃO
[o que fazem, movimento por movimento, com peso real: pés, braços, respiração, rosto, roupa]. Aos [N] segundos, [o grande momento].
O HERÓI: [idade, porte, cabelo, roupa]. O BICHO: [raça e marcas], o animal da imagem 3.
CÂMERA: [lente], [profundidade de campo], [tremor], borrão de movimento real, grão fino.
SOM: [os sons do lugar e da ação]. Sem música. Sem fala. Sem texto na tela.
```

**Confira:** Escreva 'sem música' em todo clipe: a trilha é uma só, no passo 10.

<a id="07-acao"></a>
## 07 · Clipe de ação: comece pelo quadro inicial

**Por quê:** Salto, queda e corrida copiam o boneco duro da maquete. Nessas tomadas, deixe o clipe cinza de fora: o quadro inicial vira o primeiro quadro do clipe e a ação vai em palavras.

**Onde roda:** Gerador de vídeo, modo imagem para vídeo (primeiro quadro).

### Clipe de ação

```text
Uma tomada de um filme de [gênero] com atores reais, filmada numa câmera de carckhe de verdade. Hiper-realista. Nada de animação ou cara de videogame. O vídeo começa na imagem inicial e continua dela. A imagem 1 é o rosto do herói. A imagem 2 é [o bicho]. [A imagem 3 é a vista onde a tomada termina.]
[a ação, movimento por movimento, com peso e velocidade reais]. Aos [N] segundos, [o grande momento].
CÂMERA: [lente e movimento: começo, meio, fim]. Borrão de movimento real, grão fino.
SOM: [os sons]. Sem música. Sem fala. Sem texto na tela.
```

**Confira:** Ação começa no quadro 1. Mostre onde está o perigo em toda tomada.

<a id="08-conferir"></a>
## 08 · Confira o movimento com a tira de quadros

**Por quê:** Uma foto parada esconde movimento ruim. A tira põe 12 quadros do mesmo segundo da maquete em cima e do filme embaixo. Se as poses batem quadro a quadro, o filme copiou o boneco: refaça.

**Onde roda:** Seu computador, com o ffmpeg (grátis). Não gasta nada.

### Pedir a conferência

```text
Rode: python3 ferramentas/filme.py tira maquete/[cena].mp4 clipes/[cena].mp4 conferir/[cena]-tira.png --de [segundo]
Me mostre a imagem e diga: as poses de baixo batem quadro a quadro com as de cima? Se baterem, o clipe copiou o boneco duro e reprova.
Depois rode: python3 ferramentas/filme.py pontas clipes/c1.mp4 clipes/c2.mp4 [...] conferir/emendas.png e me mostre se as cenas emendam. Não toque nenhum som.
```

**Confira:** Assista cada clipe inteiro antes de mostrar a alguém.

<a id="09-montagem"></a>
## 09 · Monte o filme

**Por quê:** Câmera lenta tira a ação: acelere. Corte de plano aberto para fechado. Dois planos iguais lado a lado parecem erro.

**Onde roda:** Seu computador, com o ffmpeg.

### Juntar na ordem

```text
Escreva clipes/lista.txt com os clipes aprovados na ordem do filme (um por linha) e rode: python3 ferramentas/filme.py junta clipes/lista.txt filme-sem-som.mp4
Antes, confira na lista: nenhum par de planos iguais em seguida, nenhuma cena com mais de 6 s, nenhuma em câmera lenta.
```

**Confira:** Assista o filme inteiro sem som uma vez: o ritmo aparece.

<a id="10-som"></a>
## 10 · Uma trilha só e um som em cada impacto

**Por quê:** Cada clipe de IA vem com um som que não combina com o do lado. O filme ganha UMA trilha e uma lista de deixas: um som para cada fogo, batida, aterrissagem ou grito, com o tempo, o volume e o porquê.

**Onde roda:** Seu computador, com o ffmpeg. Só sons que você tem direito de usar (banco de sons que você assina, ou os seus).

### Lista de deixas e mixagem

```text
Este é o meu filme: filme-sem-som.mp4, cenas: [nome da cena, segundo em que começa]. Escreva deixas.json no formato da ajuda de ferramentas/filme.py: para cada impacto da imagem (fogo, batida, aterrissagem, grito, corte) um som: arquivo, segundo, volume em dB e por_que. Use só sons da pasta [minha pasta de sons]. Me mostre a lista primeiro. Depois rode: python3 ferramentas/filme.py som filme-sem-som.mp4 deixas.json filme.mp4 (trilha até [o grande corte], som dos clipes baixo, deixas por cima, tudo em -16 LUFS). Não toque o som em voz alta: eu escuto.
```

**Confira:** Dá para medir o volume; o sentimento só ouvindo o filme inteiro.

<a id="11-voz"></a>
## 11 · Voz de verdade e boca sincronizada

**Por quê:** Voz de IA ainda soa chapada. Grave a fala você mesmo (até 7 s), gere um close de frente para a câmera e sincronize a boca com a gravação. Depois, faça a voz de estúdio soar como o lugar.

**Onde roda:** Gravador do celular + gerador de vídeo com sincronia labial. A voz tem que ser de quem aparece, com permissão.

### Filtro para a voz caber no lugar (ffmpeg)

```text
ffmpeg -i voz.wav -af "highpass=f=140,lowpass=f=8000,equalizer=f=250:t=q:w=1:g=-4,equalizer=f=3000:t=q:w=1.2:g=2,aecho=0.85:0.6:45|95:0.15|0.07" voz-no-lugar.wav
```

### Close para a fala

```text
Close de [N] segundos, rosto de frente para a câmera, a mesma pessoa da ficha, no lugar da imagem [N]. A boca vai ser sincronizada com a gravação depois: rosto parado de frente, sem virar a cabeça. Deixe meio segundo de silêncio antes da fala.
```

**Confira:** Sincronia em cabeça virada fica errada: rosto de frente.

<a id="12-render"></a>
## 12 · Render fora do computador (opcional)

**Por quê:** A maquete cinza roda em qualquer computador, sem placa de vídeo. Render bonito do mundo (Cycles, alta resolução) pede placa de vídeo: alugue uma por hora e desligue quando acabar.

**Onde roda:** Servidor com placa de vídeo, cobrado por tempo ligado.

### Notas antes do código do Blender

```text
Antes de escrever código do Blender para um servidor alugado: (1) teste o script no seu computador primeiro, com a maquete pequena (--escala 0.25); (2) render longo vai em segundo plano, com o log num arquivo; (3) use o denoiser OpenImageDenoise se o OptiX falhar; (4) marcador de câmera na linha do tempo passa por cima da câmera da cena: limpe com scene.timeline_markers.clear(); (5) compacte os arquivos num zip para baixar; (6) desligue o servidor assim que o render acabar.
```

**Confira:** Servidor ligado cobra mesmo parado.
