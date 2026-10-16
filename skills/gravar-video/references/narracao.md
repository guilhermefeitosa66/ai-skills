# Roteiro, voz, marcos e montagem

Mecânica comum aos três modos (web, app e API), com `qv () { python3 $SK/scripts/qa_video.py "$@"; }`.
A fala é gerada **antes** da gravação, porque é ela que dita o ritmo: cada cena dura ao menos a sua
fala.

## Roteiro (`$G/work/video/roteiro.json`)

```json
{
  "titulo": "Reserva de sala pela API",
  "pronuncia": { "API": "A P I", "JSON": "jêison" },
  "cenas": [
    { "id": "abertura", "fala": "Este vídeo mostra, pela API e em ambiente local, a reserva de uma sala de reunião." },
    { "id": "login-req", "fala": "Primeira etapa, o login. À esquerda está a requisição: um POST com o e-mail da pessoa de teste." },
    { "id": "fechamento", "fala": "Resultado: as seis etapas responderam o que era esperado." }
  ]
}
```

- **`id`:** letras, números, `.`, `-` ou `_`. É o nome da cena no `demo.js`.
- **Estrutura:** abertura com o contexto, uma cena por ação visível e fechamento com o resultado.
- **Frases:** curtas, com os rótulos como aparecem na tela.
- **Dado pessoal:** nenhum na fala. O áudio não passa por saneamento e a legenda repete a fala.
- **`pronuncia`:** muda só o que a voz lê (troca exata de texto, com diferença de maiúsculas). A
  legenda mostra o original.

## Voz offline

```bash
qv narrar --roteiro $G/work/video/roteiro.json --saida $G/work/video/narracao   # Kokoro, gera <cena>.wav + duracoes.json
```

Confira antes de gravar, transcrevendo de volta:

```bash
cd $G/work/video/narracao && uv run --quiet --with faster-whisper python - <<'EOF'
from faster_whisper import WhisperModel
import glob
m = WhisperModel("medium", device="cpu", compute_type="int8")
for f in sorted(glob.glob("*.wav")):
    print(f, "::", " ".join(s.text.strip() for s in m.transcribe(f, language="pt")[0]))
EOF
```

Pronúncia medida com a voz padrão, por transcrição:

| Escrito | Sai errado como | Use |
|---|---|---|
| checkout | "CheckCoach", "cheque coach" | `pronuncia`: `"checkout": "tchéquiaute"` |
| API (depois de "pela") | "pela Pay" | `"API": "A P I"` |
| request / response | "requeste", "responsse" | escreva "requisição" e "resposta" |
| headers / body | "redeiras", "bode" | escreva "cabeçalhos" e "corpo" |
| JSON | "som" | `"JSON": "jêison"` |
| status code | | `"status code": "status côudi"` |
| Authorization | "Authorization Level" | `"Authorization": "Autorizêichon"` e troque o verbo: "carrega o token" |

Ok sem ajuste: worker, token, login, POST, status, cupom, PIX.

Nomes de produto, serviço e sigla do projeto costumam sair errados: teste cada um e acrescente ao
`pronuncia` do roteiro.

Mudou fala ou pronúncia: narre de novo. O `montar` recusa áudio velho com legenda nova.

## Marcos, tomada e montagem

O `demo-lib.js` (e o `api-lib.js`) grava sozinho o marco de cada cena e segura a cena pelo tempo da
fala. Em volta dele:

```bash
qv marco --log $G/work/video/marcos.jsonl --tipo inicio      # logo depois de o ffmpeg começar
# ... node demo.js ...
qv marco --log $G/work/video/marcos.jsonl --tipo parar       # logo antes do kill -INT
qv montar --roteiro $G/work/video/roteiro.json --narracao $G/work/video/narracao \
  --bruto $G/work/video/bruto.mp4 --log $G/work/video/marcos.jsonl --saida $G/$ID.mp4 --cauda 3
qv conferir --video $G/$ID.mp4 --saida $G/work/video/revisao
```

- **Marcos:** um `marcos.jsonl` por tomada. Tomada descartada: apague o bruto e os marcos.
- **ffmpeg:** pare sempre com `kill -INT` e espere o processo sair (`kill -9` perde o MP4).
- **Saída:** H.264, AAC e legenda `mov_text` embutida. Avisos do `montar` (fala invadindo a cena
  seguinte, ordem diferente do roteiro) se resolvem antes de entregar.
- **Conferência:** o `conferir` tira um quadro do **início** de cada cena. Para ver o resultado
  (resposta, destaque), extraia também quadros do meio da cena:
  `ffmpeg -ss <s> -i <vídeo> -frames:v 1 q.png`. Transcreva o áudio final e confira a ordem.
- **Mobile:** sem cursor, com `adb emu screenrecord` e marcos em volta dos comandos `an`; ver
  [mobile.md](mobile.md).
