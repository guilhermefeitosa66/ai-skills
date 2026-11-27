---
name: gravar-video
description: >-
  Grava um vídeo narrado (voz sintetizada offline) de um cenário descrito pelo usuário, executando a
  jornada de verdade em qualquer projeto: numa tela web, num app Android no emulador ou, para cenário só
  de backend, num palco de API de duas colunas (request | response, etapas no topo, trecho de log de
  fila ou worker) que executa cada chamada real. Entrega um único .mp4 com narração e legenda embutidas,
  gravado num display ou emulador isolado, sem nada por cima da tela. Pode ser usada pela qa-bot para o
  vídeo da rodada. Use quando o usuário pedir "grava um vídeo", "gravar-video", "faz um vídeo
  mostrando…", "executa o cenário X e grava", "vídeo da API/do endpoint", ou descrever uma jornada para
  virar vídeo.
argument-hint: 'pasta do projeto e cenário em texto livre: tela ou API, jornada, ambiente (local/dev) e se é demonstração ou evidência'
---

# Gravar vídeo narrado de um cenário

O foco é **um vídeo**: executar a jornada pedida de verdade e entregar um `.mp4` narrado que outra
pessoa assiste e entende. Não é rodada de QA (sem CTs, relatório nem bug): se o usuário quiser veredito
e provas, a skill é a `qa-bot`. Tudo em pt-BR.

A skill não conhece nenhum projeto. Tudo o que ela sabe do sistema (URLs, serviços, autenticação,
massa, portas, onde ficam os logs) vem da **pasta do projeto** informada na chamada: leia o
`CLAUDE.md`/`AGENTS.md`, o README e a documentação dela antes de planejar, e use só a identidade e as
credenciais daquele projeto.

Três modos, conforme o que mostra o resultado:

| Modo | Quando | Referência |
|---|---|---|
| **Web** | o efeito aparece numa tela web | [web.md](references/web.md) |
| **App** | a jornada é num app Android, no emulador | [mobile.md](references/mobile.md) |
| **API** | só backend: endpoint, sequência de chamadas, fila, worker, job | [api.md](references/api.md) |

Cenário misto (API que reflete numa tela): o passo de backend vira cena falada sobre a tela que mostra
o efeito ([backend.md](references/backend.md)). Cenário sem nenhuma tela grava no **palco de API**: a
request à esquerda, a response à direita, as etapas no topo e o log do processo quando há fila ou
worker.

## Instalação e utilitários

Tudo o que a gravação usa está nesta pasta. `SK` é o diretório base da skill (o caminho que aparece ao
carregá-la).

```bash
SK=<diretório base da skill>
$SK/scripts/preparar.sh verificar      # o que falta (ffmpeg, Xephyr, xdotool, Chrome, Node 18+, Python 3.10+, uv, vozes)
$SK/scripts/preparar.sh instalar       # baixa as vozes do Kokoro (sem sudo) e mostra o apt do resto
$SK/scripts/preparar.sh teste          # ensaio do palco de API com o exemplo, sem câmera
qv () { python3 $SK/scripts/qa_video.py "$@"; }    # função, não variável: o zsh não divide $VAR em palavras
an () { python3 $SK/scripts/android.py "$@"; }
```

| Script | Para quê |
|---|---|
| `scripts/preparar.sh` | conferir e instalar dependências; `pasta <work>` instala o `playwright-core` da gravação |
| `scripts/qa_video.py` | `termos` (levanta os termos e o idioma de cada um), `narrar` (voz offline), `marco`, `aguardar`, `montar`, `conferir` |
| `scripts/chrome-limpo.sh` | `subir`/`descer`: Xephyr próprio + Chrome descartável por CDP |
| `scripts/tela-limpa.js` | trava "nada na frente" antes e depois da tomada |
| `scripts/demo-lib.js` | cenas no ritmo das falas, com cursor real (`clicar`, `digitar`, `apontar`) |
| `scripts/palco-api/` | `servidor.js` (executa as etapas, mascara segredos, lê logs), `pagina/` e `api-lib.js` (tomada) |
| `scripts/testar_pronuncia.py` | grafias candidatas numa frase curta: fonemas da Kokoro, áudio por variante, transcrição e calibração (`uv run`) |
| `scripts/emulador-limpo.sh`, `scripts/android.py` | emulador sem janela e comandos do app |
| `assets/exemplo-api/` | cenário de API completo para copiar: alvo de brinquedo, `cenario.json`, `roteiro.json`, `demo.js` |

Para levar a outra máquina, copie esta pasta e rode `preparar.sh instalar`.

Mecânica do roteiro, voz, marcos e montagem: [narracao.md](references/narracao.md).

## Regras que não mudam

- **Onde grava:** só num display ou emulador que a gravação criou (Xephyr próprio; emulador sem
  janela). **Nunca** a tela da sessão do usuário: ela pode mostrar material de outros projetos e
  clientes.
- **Navegador:** sempre o do `chrome-limpo.sh` (perfil descartável, sem extensões, sem tradução, sem
  "salvar senha"). Nunca o Chrome do usuário. Vale também para o palco de API.
- **Nada na frente:** `tela-limpa.js` (web e API) ou `an foco` + print (app) antes de gravar e depois
  de cada tomada. Balão, diálogo do sistema ou teclado indevido por cima = tomada descartada.
- **Dados na tela:** a massa é de teste (local ou dev) e aparece como está, sem desfoque.
  - Nunca aparece credencial: senha, token e API key só em variável de ambiente; login fora da câmera
    ou, no palco, mascarado pelo servidor.
  - Nunca aparece cartão completo, CVV ou documento pessoal real: só dado de teste, mascarado pela
    própria tela.
  - No palco, o que é segredo vai em `segredos` do cenário. Antes de entregar, confira com `grep` que
    nenhum valor de segredo ficou no `trocas.jsonl`.
- **Ambiente:** local isolado ou dev. **Produção só com pedido explícito** daquela gravação, e aí sem
  escrita além da que o pedido nomeia.
- **Escrita:** o pedido autoriza as escritas que o próprio cenário descreve, com massa descartável.
  Escrita além disso (outro registro, feature flag, configuração compartilhada de dev) se pergunta
  antes. Toda escrita vai para `efeitos.md` da gravação, com a reversão, e é revertida no fim quando o
  cenário permitir.
- **Local isolado:** portas livres, nomes próprios para containers e bancos, sem parar nem
  reconfigurar o que já estava rodando, sem usar arquivos `.env` versionados que apontem para dev ou
  produção. Siga as regras de ambiente local que a pasta do projeto documentar.
- **Execução real:** o vídeo mostra o sistema funcionando de verdade, nunca encenação.
  - Não se injeta tela, mensagem ou resultado para a câmera, nem se escreve direto no banco para
    "fazer aparecer".
  - No palco, a chamada sai do servidor no clique do Enviar, e o log é o do processo real. Quando quem
    executa é um harness (aplicação dentro do framework de testes, dublês, filas), a etapa `captura`
    mostra o tráfego que ele gravou naquela execução. A abertura do vídeo diz isso, e a captura nunca é
    editada à mão.
  - Se a jornada não chega ao resultado esperado, **o vídeo continua sendo entregue** mostrando o que
    aconteceu, e o fechamento diz isso. Não se regrava até "dar certo".

## Fluxo

### 1. Entender o cenário (antes de qualquer tela)

Leia as instruções e a documentação da pasta do projeto. Transforme o pedido numa lista de passos com:
- ambiente, persona/login e massa necessária;
- **o que é tela e o que é backend**, e a tela (ou etapa do palco) que mostra cada resultado;
- os processos assíncronos (fila, worker, job) e de onde vem o log deles;
- as escritas que vão acontecer.

Para cada passo de backend, leia o código do serviço ([backend.md](references/backend.md)): rota,
payload, autenticação, quem consome e quanto tempo leva para refletir.

Pergunte só o que muda a gravação: qual ambiente, qual massa, demonstração ou evidência, URL ou APK
quando a pasta não disser. Diga em poucas linhas o plano e as escritas antes de executar.

Tipo de vídeo (o usuário escolhe; na dúvida, evidência, porque o público costuma ser o time):

- **evidência**: narra o que se espera, o que foi feito (inclusive o passo de backend e a resposta
  dele) e o que voltou, para anexar a uma task ou PR;
- **demonstração**: apresenta a funcionalidade a quem usa, em segunda pessoa, sem jargão técnico.

### 2. Pasta da gravação

Use a pasta onde o projeto já guarda vídeos ou QA; na falta, `<pasta-do-projeto>/qa/videos/`.

```bash
ID=<slug-curto>-<aaaammdd>                # ex.: cadastro-com-convite-20261016
G=<pasta-do-projeto>/qa/videos/$ID && mkdir -p $G/work/video
$SK/scripts/preparar.sh pasta $G/work
```

A pasta guarda:
- `efeitos.md`: escritas e processos, com a reversão;
- `work/`: roteiro, falas, scripts, `cenario.json`, logs e gravação bruta;
- o vídeo final, `$G/<ID>.mp4`.

Nada de credencial, token, documento pessoal ou cartão em arquivo da pasta.

### 3. Ensaio sem câmera

Suba o ambiente ([web.md](references/web.md), [mobile.md](references/mobile.md) ou
[api.md](references/api.md)), faça o login e percorra a jornada **até antes da escrita principal**,
descobrindo seletores, tempos e telas intermediárias. No palco, o ensaio é o `servidor.js ensaio`.

A escrita principal acontece uma vez, na tomada. Se o ensaio mostrar que a jornada não fecha (erro,
massa ausente, dev sem a mudança), pare e conte ao usuário antes de gravar.

### 4. Roteiro e voz

`work/video/roteiro.json`, com uma cena por ação visível ([narracao.md](references/narracao.md)).

- **Passo de backend:** vira cena falada sobre a tela que vai refletir o resultado. No palco, vira o
  par `<etapa>-req` e `<etapa>-res`.
- **Esperas reais** (worker, fila, confirmação de pagamento, e-mail): entram no `preparo` da cena
  seguinte ou no `esperar` da etapa de log, e a fala diz quanto tempo passou.

Entre escrever o roteiro e narrar, **levante os termos**: a voz é pt-BR e lê tudo como português.
No máximo há termos em inglês, que podem soar em inglês; o resto é pt-BR, e a narração inteira fica
numa voz só.

```bash
qv termos --roteiro $G/work/video/roteiro.json    # termo, idioma provável, cenas, estado
qv narrar --roteiro $G/work/video/roteiro.json --saida $G/work/video/narracao   # Kokoro, offline
```

1. `termos` lista o que a voz pode errar: siglas, palavras com k/w/y, CamelCase, palavra com dígito,
   palavra do dicionário inglês que não é do pt-BR e palavra fora do dicionário pt-BR, com o idioma
   provável (`en`, `sigla`, `nome próprio`, `desconhecido`) e o estado (`pronuncia`, `termos_ok`,
   `pendente`).
2. Decida cada pendente: a voz pt-BR já fala bem → `"termos_ok"`; não fala → `"pronuncia"` com a grafia
   que a voz pt-BR lê certo, inclusive para soar inglês (`"Wi-Fi": "uai-fai"`). Na dúvida,
   `scripts/testar_pronuncia.py`. Nunca troque de voz no meio do vídeo.
3. `narrar` recusa enquanto houver pendente (`--aceitar-pendentes` passa, com aviso) e recusa mistura
   Kokoro com voz de outro idioma.
4. Narre e confira pela transcrição (abaixo).

Voz padrão: `pf_dora` pura, ritmo 1.12 (a mistura com voz de outro idioma soa português de Portugal).
Confira a fala por transcrição (`faster_whisper` `medium`) antes de gravar. A transcrição **erra siglas
mesmo quando a voz acerta** (ouve "swap" para SUAP): palavra suspeita se testa em frase curta com
`scripts/testar_pronuncia.py`, que mostra os fonemas da Kokoro (a prova objetiva) e gera um áudio por
grafia. O termo que a voz erra se reescreve ou vai em `pronuncia`; o método e a tabela medida estão em
[narracao.md](references/narracao.md).

### 5. Gravar (uma tomada contínua)

1. Trava "nada na frente".
2. `ffmpeg x11grab` do display da gravação (ou `adb emu screenrecord`).
3. `qv marco --tipo inicio`.
4. Script da jornada, com as cenas no ritmo das falas.
5. `qv marco --tipo parar`.
6. Parar a gravação.
7. Trava de novo.

Os comandos completos estão em [web.md](references/web.md) (vale também para o palco de API) e em
[mobile.md](references/mobile.md). Tomada que falhou no meio se apaga (bruto e marcos) e se refaz do
zero; se a refação exigir nova escrita, pergunte.

### 6. Montar, conferir, entregar

```bash
qv montar --roteiro $G/work/video/roteiro.json --narracao $G/work/video/narracao \
  --bruto $G/work/video/bruto.mp4 --log $G/work/video/marcos.jsonl --saida $G/$ID.mp4 --cauda 3
qv conferir --video $G/$ID.mp4 --saida $G/work/video/revisao
```

Antes de entregar:
- abrir os quadros do `conferir` e alguns do meio das cenas;
- confirmar tela certa, nada por cima, dados legíveis, nenhuma credencial nem cartão completo à vista,
  cursor ou toque não escondendo o que a fala cita;
- transcrever o áudio final e conferir a ordem;
- no palco, conferir o `trocas.jsonl` contra a fala.

Defeito visual que não muda o entendimento se declara. Se muda, refaz (perguntando, se exigir nova
escrita).

Encerrar:
- reverter as escritas que o cenário permite;
- derrubar emulador, Xephyr, Chrome, servidor do palco e o que subiu em local (compose da gravação,
  APIs, workers, dublês);
- apagar a gravação bruta e as falas;
- fechar `efeitos.md`.

Responder ao usuário em poucas linhas: caminho do vídeo, duração, o que ele mostra, o que ficou fora ou
deu diferente, e o estado da massa.
