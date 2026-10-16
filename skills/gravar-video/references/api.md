# Cenário de API: o palco de duas colunas

Para cenário sem tela (só API, fila, worker, integração), o vídeo é gravado sobre o **palco de API**: uma
página local servida pela skill, aberta no Chrome limpo do Xephyr.

- **No topo:** o título e a descrição do cenário, o ambiente e as etapas (`1 Login · 2 Salas · 3 Reserva ·
  4 Conflito · 5 Worker`). Cada etapa mostra ✓ ou ✗ e o status depois de executada.
- **Faixa da nota:** o esperado da etapa, com a fonte da regra.
- **Coluna da esquerda:** a request (método, URL, query, headers e body em JSON formatado, estilo
  editor) e o botão **Enviar**.
- **Coluna da direita:** a response (status, tempo, tamanho, headers e body), com os selos de
  conferência "esperado × obtido".
- **Etapa de log:** a esquerda mostra a fonte (arquivo ou comando), o filtro e a espera; a direita
  mostra o trecho do log, com as linhas que interessam destacadas.

A chamada é **executada de verdade** pelo servidor do palco (`scripts/palco-api/servidor.js`, Node 18+,
sem dependências) no momento em que o cursor clica em Enviar. A página só mostra o que voltou. Não há
encenação: o que aparece é a resposta real, com os segredos mascarados.

Exemplo completo e testado: `assets/exemplo-api/` (alvo de brinquedo, `cenario.json`, `roteiro.json`,
`demo.js`). `scripts/preparar.sh teste` roda esse exemplo sem câmera.

## cenario.json

```json
{
  "titulo": "Pedido em dois estoques",
  "descricao": "A API aceita o pedido; o worker reserva o estoque e confirma.",
  "ambiente": "local",
  "variaveis": { "API": "http://127.0.0.1:18000", "ESTOQUE": "{{ESTOQUE_URL}}" },
  "segredos": ["TOKEN", "ESTOQUE_API_KEY"],
  "mascarar": ["document"],
  "fontes_log": {
    "worker": { "descricao": "worker da API", "arquivo": "{{G}}/work/logs/worker.log" },
    "estoque": { "descricao": "serviço de estoque em dev",
                 "comando": ["kubectl", "--kubeconfig", "{{KUBECONFIG}}", "-n", "<namespace>", "logs", "deploy/<deployment>", "--since=5m"] }
  },
  "grupos": { "CT-01": { "titulo": "Pedido com itens de dois estoques", "esperado": "pedido CONFIRMADO e estoque reservado (DOC-03 §5)" } },
  "etapas": [
    { "id": "login", "rotulo": "Login", "grupo": "CT-01",
      "request": { "method": "POST", "url": "{{API}}/api/login", "body": { "email": "qa@example.com", "password": "{{SENHA}}" } },
      "capturar": { "TOKEN": "body.token" },
      "esperado": { "status": 200 } },
    { "id": "pedido", "rotulo": "Criar pedido", "grupo": "CT-01", "nota": "Esperado: 201 e PENDENTE (DOC-03 §4)",
      "request": { "method": "POST", "url": "{{API}}/api/pedidos", "headers": { "Authorization": "Bearer {{TOKEN}}" },
                   "query": { "expand": "itens" }, "body": { "itens": [ { "sku": "A-1", "quantidade": 2 } ] } },
      "capturar": { "PEDIDO": "body.id" },
      "esperado": { "status": 201, "campos": { "body.status": "PENDENTE" } } },
    { "id": "worker", "rotulo": "Estoque processa", "grupo": "CT-01", "tipo": "log", "fonte": "estoque",
      "filtro": "{{PEDIDO}}", "esperar": { "regex": "CONFIRMADO", "timeout_s": 90 }, "destacar": "reserva|CONFIRMADO",
      "esperado": { "contem": "CONFIRMADO" } }
  ]
}
```

- **`{{NOME}}`** é resolvido na hora de executar, nesta ordem: valor capturado numa etapa anterior,
  `variaveis` e ambiente do processo do servidor. Variável sem valor quebra a etapa com a mensagem do
  que falta.
- **`segredos`** são nomes cujo valor nunca aparece: nem na página, nem no `trocas.jsonl`, nem no log
  exibido. Exporte no shell que sobe o servidor (`export TOKEN=...` fora de arquivo da gravação). Os
  nomes capturados (`TOKEN` do login) também entram na lista.
- **Mascarados sempre**, além dos `segredos`:
  - headers e chaves de JSON com nome sensível: Authorization, Cookie, `x-api-key`, merchant key,
    password/senha, token, cvv, número de cartão;
  - no log: padrões de credencial e de cartão.

  `mascarar` acrescenta chaves e `mascarar_log` acrescenta regex.
- **`capturar`** guarda um valor da response (`body.a.b[0]`, `headers.location`, `status`) para as
  etapas seguintes.
- **`esperado`** gera os selos na tela e o `confere` no `trocas.jsonl`:
  - `status`: número ou lista;
  - `campos`: caminho e valor exato;
  - `existe`: lista de caminhos que precisam vir preenchidos (ex.: `body.itens[0].id`);
  - `contem`: regex, só em etapa de log.

  Etapa sem `esperado` fica neutra (•), sem ✓ nem ✗: use isso para mostrar contexto, como uma
  publicação ou um log, sem dar a impressão de que algo foi aprovado.

  É o esperado escrito antes, como na `qa-bot`.
- **`grupos`:** etapas com `grupo` (o CT, por exemplo) mostram no topo só as etapas do grupo atual, com
  "CT-01 · título 1/24". O `esperado` do grupo aparece na faixa da nota quando a etapa não tem `nota`.
- **`timeout_s`** vale por etapa ou no cenário (padrão 30 s). Uma resposta que não chega aparece como
  "sem resposta", em vermelho.

## Etapa de captura: quando quem executa é um harness

Às vezes a chamada não pode sair do palco. Exemplos: a aplicação roda dentro do framework de testes
com as tasks em linha, a mensagem é publicada pelo próprio código testado, ou a integração está atrás
de um dublê iniciado pelo CT. Nesses casos quem executa é o harness, e ele grava cada troca. O palco
mostra essas trocas com `"tipo": "captura"`:

```json
{ "id": "ct06-evento", "rotulo": "Evento publicado", "grupo": "CT-06",
  "arquivo": "{{CASES}}/CT-06/attempt-02/trocas.json", "troca": "fila-0",
  "esperado": { "campos": { "response.body.status": "INCOMPLETO" } } }
```

O `trocas.json` é um objeto com uma troca por nome:

```json
{ "fila-0": { "titulos": ["API publica na fila", "Primeiro evento devolvido pelo consumidor"],
              "origem": "fila-enviados.json[0]", "em": "2026-10-14T15:20:01-03:00",
              "request": { "method": "PUBLICA", "url": "fila://emulador/qa-eventos", "headers": {}, "body": {} },
              "response": { "status": 202, "statusText": "evento INCOMPLETO", "headers": {}, "body": {} } } }
```

- `status` é opcional: sem ele, o selo mostra o `statusText`.
- `titulos` troca o nome das colunas.
- O botão vira "Ver resposta" e, no lugar do tempo de resposta, aparece "capturado HH:MM:SS".
- O `esperado` confere a response como nas outras etapas.
- O mascaramento é o mesmo.
- O conversor do harness para esse formato é da rodada, não da skill (um script pequeno na pasta da
  rodada que lê o que o harness gravou e escreve o `trocas.json`).

**Diga isso no vídeo.** A abertura informa que a execução foi feita pelo harness, quando e em qual
build, e que o palco mostra o tráfego capturado dela. A captura nunca é escrita à mão nem editada: o
arquivo sai da execução, e o vídeo é a apresentação dela. Se algum valor precisar de outra forma,
mude o conversor e gere de novo.

## Log de processos assíncronos

Fila, worker, job: o vídeo não inventa o que aconteceu dentro do processo. Ele **coleta o log real** e
mostra o trecho que interessa.

| Onde | Fonte | Observação |
|---|---|---|
| Local | `"arquivo"`: o log que o processo da gravação escreve (redirecione a saída do worker para `$G/work/logs/<nome>.log`) | só aparecem as linhas escritas depois que o servidor do palco subiu |
| Dev | `"comando"`: a CLI de leitura de logs que o projeto usa (ex.: `kubectl --kubeconfig <kubeconfig de dev> -n <ns> logs deploy/<nome> --since=5m`) | só leitura; confira namespace e recurso antes |
| Produção | só com pedido explícito; ferramenta de observabilidade fora da câmera | |

- `filtro` (regex, sem diferenciar maiúsculas) recorta as linhas do pedido ou da sessão do cenário.
  Normalmente é o id capturado: `"filtro": "{{PEDIDO}}"`.
- `esperar.regex` e `timeout_s`: o servidor relê a fonte a cada segundo até a linha aparecer. Na
  tela, o botão fica "aguardando". Estourou o tempo: a tela diz que o trecho não apareceu, e a fala
  também.
- `destacar` (regex) marca as linhas que a narração vai explicar. Na tomada,
  `a.destacar('log:<regex>')` move o destaque linha a linha, enquanto a voz conta "nesse momento o
  worker recebeu a tarefa…".
- O comando roda sem shell (`execFile`), com 30 s de limite. Use só comandos de leitura.

## Subir, ensaiar e gravar

```bash
export SENHA=... TOKEN=...                        # segredos só no shell, nunca em arquivo
export G KUBECONFIG=<kubeconfig de dev>           # usados em fontes_log, se houver
node $SK/scripts/palco-api/servidor.js ensaio --cenario $G/work/cenario.json --pasta $G/work/ensaio   # sem câmera
node $SK/scripts/palco-api/servidor.js subir  --cenario $G/work/cenario.json --pasta $G/work/api --porta <livre> > $G/work/palco.out 2>&1 &
echo $! > $G/work/palco.pid                       # imprime {"url": ...} em palco.out
$SK/scripts/chrome-limpo.sh subir $G "<url do palco>"
set -a; source $G/work/navegador.env; set +a
$SK/scripts/preparar.sh pasta $G/work
```

- **Ensaio:** executa tudo e imprime etapa, status e divergências; sai com 1 se algo divergir. Também
  escreve. Use-o quando a massa for descartável e registre o que ele cria em `efeitos.md`. Quando a
  escrita só pode acontecer uma vez, ensaie com `--ate <última etapa de leitura>` e escreva a fala da
  escrita a partir do esperado; depois da tomada, confira no `trocas.jsonl` se ela bateu.
- **O servidor guarda estado:** resultados e valores capturados. Antes da tomada, derrube e suba de
  novo, na mesma porta, e recarregue a página.
- A geometria padrão do Chrome limpo (1440x900) é a que o layout espera.

Tomada (`demo.js` em `$G/work`; modelo em `assets/exemplo-api/demo.js`):

```js
const path = require('path')
const api = require(path.join(process.env.SK, 'scripts/palco-api/api-lib.js'))
;(async () => {
  const a = await api.iniciar({ video: process.env.V, display: process.env.QA_DISPLAY, cdp: process.env.CDP })
  await a.cena('abertura', async () => { await a.apontar('#etapas') })
  await a.cena('pedido-req', async () => { await a.destacar('req.body.itens') }, async () => { await a.mostrar('pedido') })
  await a.cena('pedido-res', async () => { await a.enviar(); await a.destacar('res.status'); await a.pausa(1500); await a.destacar('res.body.status') })
  await a.cena('worker', async () => { await a.enviar(); await a.destacar('log:reserva'); await a.pausa(2500); await a.destacar('log:CONFIRMADO') }, async () => { await a.mostrar('worker') })
  await a.fim()
})().catch(e => { console.error(e); process.exit(1) })
```

- `mostrar(etapa)` troca a etapa na tela. Ponha no `preparo` da cena, para a fala começar com a request
  já visível.
- `enviar()` move o cursor real até o Enviar, clica, espera a resposta (ou o log) e devolve o resultado.
- `destacar(caminho, { manter })` acende a linha e leva o cursor para o lado dela. Caminhos aceitos:
  `req.url`, `req.headers.<nome>`, `req.query.<chave>`, `req.body.<a.b[0]>`, `res.status`,
  `res.headers.<nome>`, `res.body.<...>` e `log:<regex>`. Caminho sem nada para destacar quebra a
  tomada: é sinal de que a resposta não é a que a fala supõe.
- Também estão disponíveis `apontar`, `clicar`, `pausa` e `limpar()`, os mesmos do `demo-lib.js`.

Depois a sequência é a de sempre: trava, ffmpeg, marcos, demo, parar, trava, montar e conferir (em
[web.md](web.md), seção Tomada). A única diferença é rodar o demo com `SK=$SK V=$G/work/video node demo.js`.

## Roteiro sobre o palco

- Abertura: o cenário e o que vai ser provado, apontando para as etapas do topo.
- **Por etapa, duas cenas:**
  - `<etapa>-req`: o que a request leva e por quê (destaque no campo que importa);
  - `<etapa>-res`: o que voltou, comparado com o esperado (destaque no status e no campo que prova a
    regra).

  Etapa simples cabe numa cena só.
- Na etapa de log, a fala conta o processo linha a linha: "a tarefa foi recebida… o estoque foi
  reservado… o pedido foi confirmado".
- No fechamento, o resultado com o denominador ("cinco de seis etapas como esperado; a quarta veio
  404, aberta como bug").
- Diga as palavras em português ("requisição", "resposta", "cabeçalho", "corpo") e veja a tabela de
  pronúncia em [narracao.md](narracao.md).

## Depois da tomada

- `$G/work/api/trocas.jsonl` tem cada troca mascarada, com o `confere`. Confira se a fala bate com o
  que voltou; se não bater, refaça a fala (e a tomada).
- `grep` dos valores dos segredos no `trocas.jsonl` e no vídeo transcrito tem que dar zero.
- Derrube o servidor (`kill $(cat $G/work/palco.pid)`) junto com o Chrome limpo.
