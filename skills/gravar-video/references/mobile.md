# Cenário mobile: app no emulador

O emulador roda **sem janela** e é filmado pelo console dele (`adb emu screenrecord`): o arquivo nasce
no host, em 1080x2400, sem o teto de 180 s do `screenrecord` do aparelho, e com o relógio do host, então
a montagem alinha as falas com a âncora padrão (`parar`). O AVD padrão se chama `gravar-video`
(pixel_6, Android 35 google_apis x86_64); se não existir, o `emulador-limpo.sh` mostra o comando para
criá-lo. O emulador com janela dentro de um Xephyr **não** serve (a janela fica cinza).

```bash
an () { python3 $SK/scripts/android.py "$@"; }
qv () { python3 $SK/scripts/qa_video.py "$@"; }
$SK/scripts/emulador-limpo.sh subir $G            # grava $G/work/emulador.env
set -a; source $G/work/emulador.env; set +a       # ANDROID_SERIAL
```

`emulador-limpo.sh` já deixa: toques visíveis (o círculo do toque faz o papel do cursor), fuso
`America/Sao_Paulo` (troque com `FUSO=<zona>`), sem barra flutuante do teclado e sem tela de caneta,
tela sempre ligada.

## Instalar e preparar o app (fora da câmera)

- **APK:** vem do build do projeto ou do usuário, conforme a pasta do projeto documentar; não invente
  onde baixar. `adb install -r <apk>` e confirme o pacote com
  `adb shell pm list packages | grep -i <parte-do-nome>`.
- Um app de dev fala com o backend de dev: cenário com backend local só passa pelo app se o build
  apontar para ele.
- **Login e massa** no preparo, com o usuário de teste. Permissões (localização, notificação) aceitas
  no preparo, fora da tomada.
- Deixe o app na tela de partida da jornada e confira a trava: `an foco --pacote <pacote>` tem de sair
  0 (app em foco, sem diálogo, sem teclado), e um print (`an tela $G/work/preparo.png`) olhado antes.

## Dirigir o app

`an elementos [--filtro T]` lista o que está na tela (texto, descrição, id, área): descubra os alvos no
ensaio. Na tomada: `an tocar --texto "Confirmar"` (ou `--id`, `--desc`, `--parcial`), `an digitar`
(não perde `@` nem espaço), `an esperar --texto ... --timeout 30`, `an arrastar` para rolar,
`an tecla BACK`. Tudo devolve JSON; código 1 = não achou (pare a tomada, não improvise coordenada).

## Tomada

```bash
V=$G/work/video
an foco --pacote <pacote>                                          # só grava se sair 0
adb emu screenrecord start --time-limit 900 --bit-rate 4000000 $V/bruto.webm
qv marco --log $V/marcos.jsonl --tipo inicio
qv marco --log $V/marcos.jsonl --tipo cena --cena abertura --narracao $V/narracao
#   ... ações da cena (an tocar / curl de backend) ...
qv aguardar --log $V/marcos.jsonl --narracao $V/narracao --cena abertura
#   ... uma dupla marco/aguardar por cena, um comando por linha ...
qv marco --log $V/marcos.jsonl --tipo parar
adb emu screenrecord stop
an foco --pacote <pacote>                                          # sujou? tomada descartada
qv montar --roteiro $V/roteiro.json --narracao $V/narracao --bruto $V/bruto.webm \
  --log $V/marcos.jsonl --saida $G/$ID.mp4 --cauda 3
```

- A gravação do console sai em `.webm` a ~24 fps com uma faixa de áudio vazia; o `montar` usa só o
  vídeo e põe a narração.
- Espere 2 s depois do `stop` antes do `montar` (o arquivo termina de ser escrito).
- Passo de backend dentro da cena é um `curl` entre o `marco` e o `aguardar` daquela cena; ver
  [backend.md](backend.md).
- Esperas longas (worker, fila, confirmação externa) vão antes do `marco` da cena seguinte, para a
  fala seguinte dizer quanto tempo passou.

Ao fim: `$SK/scripts/emulador-limpo.sh descer $G` (desliga os toques visíveis e o emulador). O AVD fica
para a próxima gravação; desinstale o app só se o usuário pedir.
