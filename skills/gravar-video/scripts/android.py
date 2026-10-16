#!/usr/bin/env python3
"""Dirige o app no emulador da gravação por adb, achando os elementos pela árvore do uiautomator.

  tocar     --texto T | --id ID | --desc D | --xy X,Y  [--parcial] [--timeout S]
  digitar   TEXTO                      (o @ e o espaço não se perdem)
  esperar   --texto T | --id ID | --desc D  [--parcial] [--timeout S] [--sumir]
  arrastar  X1,Y1 X2,Y2 [--ms 400]     (rolar a tela)
  tecla     NOME                       (BACK, ENTER, HOME… sem o prefixo KEYCODE_)
  elementos [--filtro T]               (lista texto/id/desc/bounds do que está na tela)
  tela      ARQUIVO.png
  toques    on|off                     (mostra o círculo de cada toque, que no vídeo faz o papel do cursor)
  foco      --pacote PKG               (trava "nada na frente": janela em foco é do app e não há diálogo,
                                        permissão ou teclado por cima; código 1 = tem algo na frente)

O aparelho vem de ANDROID_SERIAL (o emulador da gravação). Saída em JSON; código 1 = não achou.
Nada aqui decide resultado: só age e observa.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET


def adb(*args, texto=True):
    serial = os.environ.get("ANDROID_SERIAL")
    if not serial:
        raise SystemExit(json.dumps({"erro": "defina ANDROID_SERIAL com o emulador da gravação"}))
    r = subprocess.run(["adb", "-s", serial, *args], capture_output=True, text=texto, timeout=60)
    if r.returncode != 0:
        raise RuntimeError((r.stderr or r.stdout or "").strip()[:300])
    return r.stdout


def arvore():
    # dump direto no stdout; repete porque o uiautomator falha às vezes com a tela em animação
    for _ in range(4):
        saida = adb("exec-out", "uiautomator", "dump", "/dev/tty")
        inicio = saida.find("<?xml")
        if inicio >= 0:
            fim = saida.rfind(">") + 1
            return ET.fromstring(saida[inicio:fim])
        time.sleep(0.6)
    raise RuntimeError("uiautomator não devolveu a árvore da tela")


def bounds(no):
    x1, y1, x2, y2 = map(int, re.findall(r"\d+", no.get("bounds", "[0,0][0,0]")))
    return x1, y1, x2, y2


def casa(no, a):
    def igual(valor, alvo):
        valor = valor or ""
        return alvo.lower() in valor.lower() if a.parcial else valor.strip() == alvo
    if a.texto is not None:
        return igual(no.get("text"), a.texto) or igual(no.get("content-desc"), a.texto)
    if a.id is not None:
        rid = no.get("resource-id") or ""
        return rid == a.id or rid.endswith("/" + a.id) or rid.endswith(":id/" + a.id)
    if a.desc is not None:
        return igual(no.get("content-desc"), a.desc)
    return False


def achar(a):
    for no in arvore().iter("node"):
        if casa(no, a):
            x1, y1, x2, y2 = bounds(no)
            if x2 > x1 and y2 > y1:
                return {"texto": no.get("text"), "id": no.get("resource-id"), "desc": no.get("content-desc"),
                        "bounds": [x1, y1, x2, y2], "centro": [(x1 + x2) // 2, (y1 + y2) // 2]}
    return None


def aguardar(a, sumir=False):
    t0 = time.time()
    while time.time() - t0 < a.timeout:
        achado = achar(a)
        if (achado is None) == sumir:
            return achado or {"sumiu": True}
        time.sleep(0.7)
    return None


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for nome in ("tocar", "esperar"):
        s = sub.add_parser(nome)
        g = s.add_mutually_exclusive_group(required=True)
        g.add_argument("--texto"); g.add_argument("--id"); g.add_argument("--desc")
        if nome == "tocar":
            g.add_argument("--xy")
        s.add_argument("--parcial", action="store_true", help="contém, sem diferenciar maiúsculas")
        s.add_argument("--timeout", type=float, default=20)
        if nome == "esperar":
            s.add_argument("--sumir", action="store_true", help="espera o elemento sair da tela")
    d = sub.add_parser("digitar"); d.add_argument("texto")
    r = sub.add_parser("arrastar"); r.add_argument("de"); r.add_argument("para"); r.add_argument("--ms", type=int, default=400)
    k = sub.add_parser("tecla"); k.add_argument("nome")
    e = sub.add_parser("elementos"); e.add_argument("--filtro")
    t = sub.add_parser("tela"); t.add_argument("arquivo")
    o = sub.add_parser("toques"); o.add_argument("estado", choices=["on", "off"])
    f = sub.add_parser("foco"); f.add_argument("--pacote", required=True)
    a = p.parse_args(argv)
    try:
        if a.cmd == "tocar":
            if getattr(a, "xy", None):
                x, y = map(int, a.xy.split(","))
                alvo = {"centro": [x, y]}
            else:
                alvo = aguardar(a)
                if not alvo:
                    print(json.dumps({"erro": "elemento não encontrado", "procurado": a.texto or a.id or a.desc}, ensure_ascii=False))
                    return 1
            adb("shell", "input", "tap", str(alvo["centro"][0]), str(alvo["centro"][1]))
            print(json.dumps({"tocado": alvo}, ensure_ascii=False))
        elif a.cmd == "esperar":
            achado = aguardar(a, a.sumir)
            print(json.dumps({"ok": bool(achado), "elemento": achado}, ensure_ascii=False))
            return 0 if achado else 1
        elif a.cmd == "digitar":
            # input text: espaço vira %s; o resto vai entre aspas simples do lado do aparelho (senão o @ some)
            seguro = a.texto.replace("'", "").replace(" ", "%s")
            adb("shell", f"input text '{seguro}'")
            print(json.dumps({"digitado": len(a.texto)}))
        elif a.cmd == "arrastar":
            x1, y1 = a.de.split(","); x2, y2 = a.para.split(",")
            adb("shell", "input", "swipe", x1, y1, x2, y2, str(a.ms))
            print(json.dumps({"arrastado": [a.de, a.para]}))
        elif a.cmd == "tecla":
            adb("shell", "input", "keyevent", "KEYCODE_" + a.nome.upper())
            print(json.dumps({"tecla": a.nome.upper()}))
        elif a.cmd == "elementos":
            itens = []
            for no in arvore().iter("node"):
                rotulo = " | ".join(v for v in (no.get("text"), no.get("content-desc"), (no.get("resource-id") or "").split("/")[-1]) if v)
                if rotulo and (not a.filtro or a.filtro.lower() in rotulo.lower()):
                    itens.append({"rotulo": rotulo, "bounds": list(bounds(no)), "clicavel": no.get("clickable") == "true"})
            print(json.dumps(itens, ensure_ascii=False, indent=1))
        elif a.cmd == "tela":
            png = adb("exec-out", "screencap", "-p", texto=False)
            open(a.arquivo, "wb").write(png)
            print(json.dumps({"tela": a.arquivo, "bytes": len(png)}))
        elif a.cmd == "foco":
            janelas = adb("shell", "dumpsys", "window")
            foco = re.search(r"mCurrentFocus=Window\{[^ ]+ [^ ]+ ([^}]+)\}", janelas)
            foco = foco.group(1) if foco else ""
            teclado = "mInputShown=true" in adb("shell", "dumpsys", "input_method")
            intrusos = [w for w in ("PermissionController", "permissioncontroller", "Application Not Responding", "isn't responding",
                                    "com.android.systemui/.*Dialog", "Toast") if re.search(w, foco)]
            limpa = foco.startswith(a.pacote) and not intrusos and not teclado
            print(json.dumps({"limpa": limpa, "foco": foco, "teclado_aberto": teclado}, ensure_ascii=False))
            return 0 if limpa else 1
        elif a.cmd == "toques":
            adb("shell", "settings", "put", "system", "show_touches", "1" if a.estado == "on" else "0")
            print(json.dumps({"show_touches": a.estado}))
    except (RuntimeError, subprocess.TimeoutExpired) as exc:
        print(json.dumps({"erro": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
