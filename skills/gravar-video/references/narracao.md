# Roteiro, voz, marcos e montagem

Mecânica comum aos três modos (web, app e API), com `qv () { python3 $SK/scripts/qa_video.py "$@"; }`.
A fala é gerada **antes** da gravação, porque é ela que dita o ritmo: cada cena dura ao menos a sua
fala.

## Roteiro (`$G/work/video/roteiro.json`)

```json
{
  "titulo": "Reserva de sala pela API",
  "termos_ok": ["login", "token", "POST"],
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
- **`pronuncia`:** muda só o que a voz lê (palavra inteira, com diferença de maiúsculas; a chave mais
  longa vale primeiro, então `"SLAP Mobile"` e `"SLAP"` convivem). A legenda mostra o original.
- **`termos_ok`:** termos conferidos que a voz pt-BR já fala bem (sem diferença de maiúsculas). Com o
  `pronuncia`, é o que tira um termo de "pendente" no levantamento abaixo.
- **Nomes de personagens/pessoas fictícias:** evite nome curto começado por vogal depois de artigo:
  "a Lia" soa "ali a". Prefira nomes que não grudem no artigo (Lúcia, Davi, Rosa).

## Levantar os termos antes de narrar

A voz é pt-BR e lê tudo como português. No máximo há termos em inglês, que podem ser pronunciados em
inglês; o resto é pt-BR, e a narração tem de ser consistente com isso. Por isso, entre escrever o
roteiro e narrar:

1. **Levantar:** `qv termos --roteiro $G/work/video/roteiro.json`. Para cada termo: idioma provável,
   cenas em que aparece e estado (`pronuncia`, `termos_ok`, `pendente`). Entram siglas em maiúsculas,
   palavras com k/w/y, CamelCase, palavras com dígito, palavras do `/usr/share/dict/american-english`
   que não estão no `/usr/share/dict/brazilian` (`en`) e palavras fora do dicionário pt-BR, que ficam
   como `desconhecido` (conferir) ou `nome próprio` quando começam com maiúscula no meio da frase.
   Flexões que o dicionário não traz (plural, diminutivo, prefixo, ênclise) e palavras com acento
   português não contam; o `/usr/share/dict/portuguese` cobre lacunas do pt-BR. Sem os dicionários
   (pacotes `wbrazilian` e `wamerican`), o comando avisa e segue só com as heurísticas de forma.
2. **Decidir a grafia de cada pendente:** a voz pt-BR já fala bem → `termos_ok`; não fala → `pronuncia`
   com a grafia que faz a voz pt-BR acertar. Termo em inglês que deve soar inglês também vai por grafia
   aportuguesada (`"Wi-Fi": "uai-fai"`, `"status code": "status côudi"`): **nunca troque de voz no meio
   do vídeo**. Na dúvida, teste com `scripts/testar_pronuncia.py` (método abaixo).
3. **Preencher** `pronuncia`/`termos_ok` no roteiro e rodar `termos` de novo até não sobrar pendente.
   A chave do `pronuncia` diferencia maiúsculas: "Campus" no começo da frase precisa da sua.
4. **Narrar.** O `narrar` recusa enquanto houver pendente (`--aceitar-pendentes` contorna, com aviso)
   e recusa voz Kokoro misturada com voz de outro idioma (a 1ª letra do nome é o idioma).
5. **Conferir com a transcrição.** Ela pega troca de idioma e palavra comida, mas é juiz fraco para
   sigla: ouve "swap" para SUAP dito certo.

O levantamento é uma rede, não um juiz: palavra que está no dicionário pt-BR e mesmo assim sai errada
("campus" vira "campús") só aparece na transcrição ou no ouvido, e vai para o `pronuncia` do mesmo jeito.

## Voz offline

```bash
qv narrar --roteiro $G/work/video/roteiro.json --saida $G/work/video/narracao   # Kokoro, gera <cena>.wav + duracoes.json
```

Voz padrão: `pf_dora` **pura**, `--ritmo 1.12` (velocidade natural). A mistura `pf_dora+if_sara` (e
qualquer mistura com voz de outro idioma) puxa o sotaque para Portugal. Kokoro não tem outra voz pt-BR
feminina boa; `pm_alex`/`pm_santa` são as masculinas.

Confira antes de gravar, transcrevendo de volta (o `av` 16+ quebra o faster-whisper: fixe `av<16`):

```bash
cd $G/work/video/narracao && uv run --quiet --with faster-whisper==1.2.1 --with "av<16" python - <<'EOF'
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
| SUAP | "swápy" (ditongo) com "suápe"/"suápi" | `"SUAP": "Suape"` (maiúscula: dá hiato su-Á-pi, `sˌuˈapy`) |
| SLAP | "eslép", terminando em consoante | `"SLAP": "eslépi"` (como "app" = "épi"); `"SLAP Mobile": "eslépi móbil"` |
| campus | "campús" (tônica no fim) | `"campus": "câmpus"` |
| sigla de campus (CAANG, CACOR...) | "cá ânji": duas tônicas, soa estrangeiro | não soletrar: fale "campus Angical"; a tela mostra a sigla |
| iOS / Android / CSV / IFPI | | `"iOS": "ai ôu ési"`, `"Android": "andróide"`, `"CSV": "cê ésse vê"`, `"IFPI": "i éfe pê i"` |
| quem registra (o lote) | "que enregistra" | reescreva: "quem vai registrar" |

Ok sem ajuste: worker, token, login, POST, status, cupom, PIX. Ano por extenso ("dois mil e vinte e
seis"); números grandes por extenso quando a voz tropeça.

### Método para palavra nova (sigla, produto, nome)

A transcrição é um juiz fraco para sigla: devolveu "swap" para SUAP dito certo, e acertou ou errou a
**mesma** sequência de fonemas conforme a frase. Então:

1. Teste as grafias numa frase curta, um áudio por variante, com a voz e o ritmo do vídeo:
   ```bash
   uv run $SK/scripts/testar_pronuncia.py --motor kokoro --frase "O {} mostra o resumo." \
     --variantes SUAP Suape suápi --transcrever --calibrar "O navio chegou ao porto de Suape."
   ```
2. **Calibre o juiz:** `--calibrar` traz uma palavra real de pronúncia conhecida. Se a transcrição dela
   sai errada (ou se dois fonemas iguais transcrevem diferente), a transcrição não decide aquela palavra.
3. **Decida pelo fonema** (impresso ao lado de cada variante; é o que a Kokoro recebe, determinístico).
   Defeito: ditongo onde devia haver hiato (`swˈap` para SUAP), consoante final sem vogal (`ezlˈɛp`),
   duas tônicas numa palavra só (`kˈa ˈɐ̃ŋʒi`), tônica no lugar errado (`kɐ̃mpˈus`). **Não** é defeito o
   `y`/`æ` átono final (`klˈiky` para "clique", `ˈabræ` para "abra"): é o [i]/[a] átono normal da Kokoro.
   Maiúscula muda o fonema ("Suape" ≠ "suápe"); confira na frase inteira, o contexto também muda.
4. Na dúvida entre duas grafias com fonema bom, peça ao usuário para ouvir os áudios da pasta.
5. Acrescente ao `pronuncia` e renarre o vídeo inteiro.

Nomes de produto, serviço e sigla do projeto costumam sair errados: teste cada um e acrescente ao
`pronuncia` do roteiro.

Mudou fala ou pronúncia: narre de novo. O `montar` recusa áudio velho com legenda nova.

**Corrigir a voz depois da tomada, sem regravar** (com bruto, `marcos.jsonl` e roteiro guardados): guarde a
versão anterior (`work/anterior/`), mude `pronuncia`/fala, `narrar`, e compare cada nova duração com a
janela da cena (diferença entre o marco dela e o seguinte em `marcos.jsonl`). Fala que passa da janela
(menos ~0,3 s) se encurta; depois `montar` (e o `crop` se havia). Nenhuma escrita nova no sistema.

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
