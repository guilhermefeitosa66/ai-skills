# ai-skills

Skills para agentes de código (Claude Code, Codex e afins), independentes de projeto. Cada skill
recebe na chamada a pasta do projeto e tira de lá o contexto: instruções, documentação, URLs,
credenciais e identidade. Nada aqui conhece um sistema específico.

| Skill | O que faz |
|---|---|
| [qa-bot](skills/qa-bot/SKILL.md) | QA funcional de pull requests, histórias e retestes, com evidências por passo, relatórios, bugs reproduzíveis e vídeo narrado |
| [gravar-video](skills/gravar-video/SKILL.md) | Executa uma jornada de verdade (web, app Android ou API) e entrega um `.mp4` narrado com legenda |

## Instalar

Copie (ou faça um link) da pasta da skill para onde o seu agente procura skills.

```bash
git clone https://github.com/guilhermefeitosa66/ai-skills.git
cd ai-skills

# Claude Code, para todos os projetos
mkdir -p ~/.claude/skills
ln -s "$PWD/skills/qa-bot" ~/.claude/skills/qa-bot
ln -s "$PWD/skills/gravar-video" ~/.claude/skills/gravar-video

# Claude Code, só num projeto: use <projeto>/.claude/skills/ no lugar de ~/.claude/skills/
# Codex: ~/.agents/skills/
```

Requisitos gerais: Linux com X11, Python 3.10+, Node 18+, `ffmpeg`, Google Chrome ou Chromium. Para o
vídeo: `Xephyr`, `xdotool` e [`uv`](https://docs.astral.sh/uv/) (roda a voz Kokoro offline). Para app:
Android SDK com `adb` e `emulator`. A gravar-video confere e instala o que dá sem sudo:

```bash
skills/gravar-video/scripts/preparar.sh verificar
skills/gravar-video/scripts/preparar.sh instalar
skills/gravar-video/scripts/preparar.sh teste      # ensaio do palco de API com o exemplo, sem câmera
```

## qa-bot

Conduz uma rodada de QA: lê o PR e as histórias vinculadas, monta a cadeia
fonte → regra → caso de teste → passo → prova → bug → reteste, decide se testa em dev (só se ele
comprovadamente tem a mudança) ou numa subida local isolada com dublês das integrações, executa e
entrega relatórios em HTML/PDF.

```text
/qa-bot <pasta-do-projeto> <link-do-PR> [mais links] [pedido]

/qa-bot ~/projetos/meu-app https://github.com/{owner}/{repo}/pull/42
/qa-bot ~/projetos/meu-app https://dev.azure.com/{org}/{projeto}/_git/{repo}/pullrequest/{id} foque no fluxo de estorno
/qa-bot ~/projetos/meu-app reteste do BUG-003 na build nova
```

No Codex, troque `/qa-bot` por `$qa-bot`.

Bom saber:

- Só lê o PR e o board. Comentar, votar, publicar bug ou implantar exige pedido seu; o texto fica
  pronto em `outbox/` dentro da rodada.
- O código é testado numa worktree isolada, sem mexer na sua árvore de trabalho.
- A rodada fica em `<pasta-do-projeto>/qa/runs/<run>/` (ou onde o projeto já guarda QA) e pode ser
  retomada depois pelo `handoff.md` e pelo `run.json`.
- Antes de usar o provedor (GitHub, Azure DevOps, GitLab), confere se a conta ativa é a do projeto. Se
  não for, avisa e não troca nada.

## gravar-video

Grava um vídeo narrado de um cenário descrito em texto livre. A jornada roda de verdade, num display
próprio (Xephyr) ou num emulador sem janela, nunca na sua tela. Três modos:

- **Web:** Chrome descartável, cursor real, cenas no ritmo da narração.
- **App:** emulador Android sem janela, toques visíveis, gravação pelo console do emulador.
- **API:** um "palco" de duas colunas (requisição | resposta) que executa cada chamada no clique, mascara
  segredos e mostra o trecho de log do worker quando há processamento assíncrono.

```text
/gravar-video ~/projetos/meu-app cadastro com convite na tela web, ambiente local, vídeo de evidência
/gravar-video ~/projetos/meu-app pela API: login, criar pedido, worker confirma, consulta final
/gravar-video ~/projetos/meu-app demonstração do app: recuperar senha pelo e-mail
```

O fluxo é sempre: entender o cenário e dizer o plano, ensaiar sem câmera, escrever o roteiro e gerar a
voz, gravar numa tomada só, montar e conferir quadro a quadro. Escritas além do que o cenário descreve
são perguntadas antes, e produção só com pedido explícito.

O exemplo completo do palco de API (uma API de brinquedo de reserva de salas) está em
[`skills/gravar-video/assets/exemplo-api/`](skills/gravar-video/assets/exemplo-api/).
