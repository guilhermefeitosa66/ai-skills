#!/usr/bin/env bash
# Sobe o emulador Android da gravação SEM JANELA (não aparece em display nenhum, nem na tela do usuário)
# e deixa o aparelho pronto para filmar: toques visíveis, fuso America/Sao_Paulo (ou FUSO), sem barra flutuante do
# teclado nem tela de caneta. A gravação é pelo console do emulador (arquivo no host, sem o teto de
# 180 s do screenrecord do aparelho).
#
#   emulador-limpo.sh subir  <pasta-da-gravação> [AVD]     (padrão: gravar-video)
#   emulador-limpo.sh descer <pasta-da-gravação>
#
# `subir` grava <pasta>/work/emulador.env (ANDROID_SERIAL, EMU_PID) e só retorna com o boot completo.
# AVD validado: gravar-video = pixel_6, system-images;android-35;google_apis;x86_64 (boot ~25 s).
# A imagem android-37 *ps16k* (páginas de 16 KB) pode não subir em hosts x86_64: fica "offline" para sempre.
set -euo pipefail

acao=${1:?uso: emulador-limpo.sh subir|descer <pasta> [AVD]}
dir=$(realpath "${2:?informe a pasta da gravação}")/work
envf=$dir/emulador.env
mkdir -p "$dir"

if [[ $acao == descer ]]; then
  [[ -f $envf ]] || { echo "nada a descer: $envf não existe"; exit 0; }
  source "$envf"
  adb -s "$ANDROID_SERIAL" shell settings put system show_touches 0 >/dev/null 2>&1 || true
  adb -s "$ANDROID_SERIAL" emu kill >/dev/null 2>&1 || true
  for _ in $(seq 30); do kill -0 "$EMU_PID" 2>/dev/null || break; sleep 1; done
  kill "$EMU_PID" 2>/dev/null || true
  rm -f "$envf"
  echo "{\"descido\": \"$ANDROID_SERIAL\"}"
  exit 0
fi

avd=${3:-gravar-video}
[[ -f $envf ]] && { echo "já existe emulador desta gravação ($envf): rode 'descer' antes" >&2; exit 1; }
emulator -list-avds | grep -qx "$avd" || { echo "AVD '$avd' não existe. Crie com: echo no | avdmanager create avd -n $avd -k 'system-images;android-35;google_apis;x86_64' -d pixel_6" >&2; exit 1; }

# porta de console livre (par); a porta do adb é a seguinte
porta=5580; while adb devices | grep -q "emulator-$porta" || ss -ltn | grep -q ":$porta "; do porta=$((porta + 2)); done
serial=emulator-$porta

emulator -avd "$avd" -no-window -no-snapshot-save -no-boot-anim -no-audio -gpu swiftshader_indirect \
  -port "$porta" > "$dir/emulador.log" 2>&1 &
pid=$!

for _ in $(seq 120); do
  [[ "$(adb -s "$serial" shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')" == 1 ]] && break
  kill -0 $pid 2>/dev/null || { echo "emulador saiu; veja $dir/emulador.log" >&2; exit 1; }
  sleep 3
done
[[ "$(adb -s "$serial" shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')" == 1 ]] || { kill $pid; echo "boot não terminou em 6 min" >&2; exit 1; }

s () { adb -s "$serial" shell "$@" >/dev/null 2>&1 || true; }
s settings put system show_touches 1
s settings put secure show_ime_with_hard_keyboard 0
s settings put secure stylus_handwriting_enabled 0
s settings put global stay_on_while_plugged_in 7
s setprop persist.sys.timezone "${FUSO:-America/Sao_Paulo}"
s cmd uimode night no
s input keyevent KEYCODE_WAKEUP
s wm dismiss-keyguard

cat > "$envf" <<EOF
ANDROID_SERIAL=$serial
EMU_PID=$pid
AVD=$avd
EOF
echo "{\"serial\": \"$serial\", \"avd\": \"$avd\", \"env\": \"$envf\"}"
