# Cenário web

Qualquer front web que mostre o efeito do cenário: painel administrativo, portal, área do cliente,
checkout. As URLs de local e de dev vêm da pasta do projeto; se não estiverem documentadas, pergunte.

- Se o projeto usa hostnames locais (`/etc/hosts`) e eles não existem na máquina, peça ao usuário em
  vez de editar o arquivo.
- Front de dev costuma falar com backend de dev: para mostrar código local pela tela, só os fronts que
  sobem localmente apontando para o backend da gravação.

## Subir, logar e preparar (fora da câmera)

```bash
$SK/scripts/chrome-limpo.sh subir $G "$URL_INICIAL"
set -a; source $G/work/navegador.env; set +a       # QA_DISPLAY, CDP, GEOMETRIA (1440x900)
cd $G/work && npm i --silent --no-audit --no-fund playwright-core@1
```

- Login pelo formulário, por script, com o usuário de teste do ambiente; credencial em variável de
  ambiente. Descubra os seletores do formulário no ensaio.
- Navegação que recarrega a página perde instrumentação de `page.evaluate`: use
  `context.addInitScript` uma vez, na conexão do script da tomada.
- Antes da tomada: `document.fonts.ready`, recarregar e olhar um print.
- No ensaio, ligue `page.on('response')` para ver quais chamadas a tela faz: elas dizem o que a fala
  pode afirmar sobre o backend.

## Tomada

```bash
cd $G/work
node $SK/scripts/tela-limpa.js $G/work/tela-limpa                       # só grava se sair 0
ffmpeg -y -loglevel error -f x11grab -framerate 30 -video_size $GEOMETRIA -i $QA_DISPLAY -c:v libx264 -preset ultrafast -pix_fmt yuv420p $G/work/video/bruto.mp4 > /dev/null 2>&1 &
echo $! > $G/work/video/rec.pid
qv marco --log $G/work/video/marcos.jsonl --tipo inicio
V=$G/work/video node demo.js                                    # cenas com $SK/scripts/demo-lib.js
qv marco --log $G/work/video/marcos.jsonl --tipo parar
kill -INT $(cat $G/work/video/rec.pid)
while kill -0 $(cat $G/work/video/rec.pid) 2>/dev/null; do sleep 0.3; done
node $SK/scripts/tela-limpa.js $G/work/tela-limpa                       # sujou? tomada descartada
```

`demo.js` usa `demo.iniciar({ video, display: QA_DISPLAY, cdp: CDP })` e `d.cena(id, ações, preparo)`.
Cursor que para sobre um número citado na fala: `d.apontar(alvo, { dx: -28, dy: 22 })`.

Passo de backend dentro de uma cena, com a tela que mostra o efeito já aberta:

```js
await d.cena('processar', async () => {
  const r = await fetch(`${process.env.API}/<rota>`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${process.env.TOKEN}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({ /* payload do cenário */ })
  })
  if (!r.ok) throw new Error(`a rota respondeu ${r.status}`)
  await d.page.reload()
})
```

Resposta diferente da esperada para a tomada com erro: o roteiro não fala o que não aconteceu. Decida
com o usuário se o vídeo mostra a falha (evidência) ou se a preparação estava errada.

Ao fim: `$SK/scripts/chrome-limpo.sh descer $G`.
