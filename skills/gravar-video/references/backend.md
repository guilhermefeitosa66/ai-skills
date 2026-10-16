# Passos de backend que refletem no front

Muitos cenários têm passos que não são de tela: montar dados por API, disparar um processamento,
esperar um worker, confirmar um pagamento. Na gravação cada um vira uma **cena falada** sobre a tela
que vai mostrar o efeito, executada dentro do script da tomada (`fetch` no Node, ou `curl` entre marcos
no mobile), nunca encenada.

## Como descobrir o caminho de um passo

1. Ache a tela que mostra o resultado e o endpoint que ela lê. Na tela web, o `page.on('response')` do
   ensaio mostra a chamada exata.
2. Ache no serviço de onde esse endpoint lê (tabela, cache, documento, serviço externo) e **quem grava
   ali**: rota HTTP, worker, consumidor de fila, job agendado, outro serviço.
3. Escolha o ponto de entrada mais alto que um cliente ou integração usaria (a rota HTTP que o app
   chama, a rota de integração que outro serviço chama) em vez de escrever no banco ou na fila.
4. Meça quanto tempo leva para refletir (worker, fila, polling da tela) e ponha a espera no roteiro.
5. Registre a escrita em `efeitos.md` antes de executar, com a reversão.

Token só em variável de ambiente da sessão (`export TOKEN=...` fora do script), nunca no `demo.js`,
no roteiro ou num arquivo da gravação.

## Serviços e autenticação

As URLs base, o formato do token e as rotas vêm da pasta do projeto: documentação, `CLAUDE.md`,
OpenAPI, coleções de requisições e, por fim, o próprio código. Monte uma tabela curta no plano da
gravação (serviço, base local/dev, autenticação) e confirme cada linha no código antes de cada cena: o
que está em documento é ponto de partida, não contrato. Em local, use a massa e os tokens que a
gravação criou no banco dela.

## Assíncrono que muda o que a tela mostra

- **Workers e filas:** em local, o worker da gravação precisa estar de pé com as filas que o cenário
  usa. Sem worker, a tela nunca muda; isso é preparação, não resultado.
- **Mensageria externa** (broker gerenciado, barramento de eventos): em local é dublê ou emulador; em
  dev é o real. Cena que depende da fila espera no `preparo` da cena seguinte, consultando a API até o
  efeito aparecer, com tempo máximo definido. Estourou: o vídeo mostra e o fechamento diz.
- **Pagamento e integrações de terceiros:** em dev, o sandbox configurado lá (confirme qual antes de
  usar); em local, dublê declarado.

## Conferir que o backend fez o que a fala diz

A narração não afirma o que não foi visto. Depois da tomada, confira pela resposta guardada no script,
por um GET de conferência ou pela tela de administração que a chamada respondeu o que a fala supõe.
Para logs em dev, use a ferramenta de leitura que o projeto documentar (por exemplo `kubectl logs`
com o kubeconfig do projeto), só leitura. Se divergir, regrave a fala (e a tomada, se preciso).
