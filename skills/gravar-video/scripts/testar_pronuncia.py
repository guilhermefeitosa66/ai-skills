# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "kokoro-onnx",
#   "soundfile",
#   "edge-tts==7.3.1",
#   "faster-whisper==1.2.1",
#   "av<16",
# ]
# ///
"""Testa grafias de uma palavra antes de narrar o vídeo inteiro.

Cada variante entra numa frase-suporte curta ({} marca o lugar da palavra) e vira um áudio, com a mesma voz
e o mesmo ritmo do vídeo. Na Kokoro, mostra também os fonemas que a voz vai receber, que são a prova
objetiva (a transcrição erra siglas mesmo quando a voz acerta). Ouça os áudios antes de escolher.

    uv run testar_pronuncia.py --motor kokoro --frase "O {} mostra o resumo." --variantes SUAP Suape suápi
    uv run testar_pronuncia.py --motor edge --voz pt-BR-FranciscaNeural --voz pt-BR-AntonioNeural \\
        --frase "Importe do {}." --variantes eslépi esláp --transcrever --calibrar "o porto de Suape"

--calibrar: frase com palavra real de pronúncia conhecida. Se a transcrição dela também sair errada, a
transcrição não serve para julgar aquela palavra: decida pelo fonema (Kokoro) ou de ouvido.
"""

import argparse
import asyncio
import os
import re
from pathlib import Path


def pasta_kokoro():
    escolhida = os.environ.get("QA_BOT_VOZES")
    base = Path(escolhida).expanduser() if escolhida else Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
    return base / "kokoro"


def nome_de_arquivo(texto):
    return re.sub(r"[^\w-]+", "_", texto).strip("_")[:40] or "x"


def kokoro(casos, voz, ritmo, saida):
    import soundfile as sf
    from kokoro_onnx import Kokoro
    from kokoro_onnx.tokenizer import Tokenizer

    pasta = pasta_kokoro()
    k = Kokoro(str(pasta / "kokoro-v1.0.onnx"), str(pasta / "voices-v1.0.bin"))
    tok = Tokenizer()
    estilo = k.get_voice_style(voz)
    arquivos = []
    for rotulo, frase in casos:
        print(f"{rotulo:24s} {tok.phonemize(frase, 'pt-br')}")
        audio, sr = k.create(frase, voice=estilo, speed=round(1 / ritmo, 3), lang="pt-br")
        alvo = saida / f"kokoro_{nome_de_arquivo(rotulo)}.wav"
        sf.write(alvo, audio, sr)
        arquivos.append(alvo)
    return arquivos


def edge(casos, vozes, velocidade, saida):
    import edge_tts

    async def gerar():
        arquivos = []
        for voz in vozes:
            for rotulo, frase in casos:
                alvo = saida / f"{voz.split('-')[2].replace('Neural', '')}_{nome_de_arquivo(rotulo)}.mp3"
                await edge_tts.Communicate(frase, voz, rate=velocidade).save(str(alvo))
                arquivos.append(alvo)
        return arquivos

    return asyncio.run(gerar())


def transcrever(arquivos):
    from faster_whisper import WhisperModel

    modelo = WhisperModel("medium", device="cpu", compute_type="int8")
    for f in arquivos:
        segmentos, _ = modelo.transcribe(str(f), language="pt", beam_size=5)
        print(f"{f.name:40s} ouviu: {' '.join(s.text.strip() for s in segmentos)}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--motor", choices=["kokoro", "edge"], required=True)
    p.add_argument("--frase", required=True, help="frase-suporte com {} no lugar da palavra")
    p.add_argument("--variantes", nargs="+", required=True, help="grafias a testar")
    p.add_argument("--voz", action="append", help="kokoro: uma voz (padrão pf_dora); edge: uma ou mais")
    p.add_argument("--ritmo", type=float, default=1.12, help="kokoro: maior = mais devagar (padrão 1.12)")
    p.add_argument("--velocidade", default="+8%", help="edge: rate (padrão +8%%)")
    p.add_argument("--calibrar", help="frase com palavra real de pronúncia conhecida, para medir a transcrição")
    p.add_argument("--transcrever", action="store_true", help="transcrever cada áudio com faster-whisper medium")
    p.add_argument("--saida", default="pronuncia-teste", help="pasta dos áudios (padrão ./pronuncia-teste)")
    a = p.parse_args()
    if "{}" not in a.frase:
        p.error("--frase precisa conter {}")
    saida = Path(a.saida)
    saida.mkdir(parents=True, exist_ok=True)
    casos = [(v, a.frase.replace("{}", v)) for v in a.variantes]
    if a.calibrar:
        casos.append(("calibrar", a.calibrar))
    if a.motor == "kokoro":
        arquivos = kokoro(casos, (a.voz or ["pf_dora"])[0], a.ritmo, saida)
    else:
        arquivos = edge(casos, a.voz or ["pt-BR-FranciscaNeural"], a.velocidade, saida)
    print(f"áudios em {saida.resolve()}")
    if a.transcrever:
        transcrever(arquivos)


if __name__ == "__main__":
    main()
