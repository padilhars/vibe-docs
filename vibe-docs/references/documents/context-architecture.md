# Arquitetura de Contexto — CONTEXT-MAP.md e o kit `.claude/`

## Propósito

Em projeto que cresce, o custo do Claude Code deixa de ser o que ele escreve e passa a ser o que ele **carrega**: o `CLAUDE.md`, os documentos importados com `@`, cada arquivo lido, cada saída de teste e o histórico que vai junto em toda requisição seguinte. Depois de algumas horas, uma pergunta de uma linha custa o contexto inteiro.

Este passo transforma o pacote de documentação numa arquitetura de **contexto sob demanda**: o agente começa cada tarefa com o mínimo e busca o resto só quando a tarefa mandar. Gera:

| Artefato | Onde vai no repositório | Carregado quando |
|---|---|---|
| `CONTEXT-MAP.md` | `docs/CONTEXT-MAP.md` | Só quando o agente abre (nunca com `@`) |
| Seção "Como ler o projeto" e "Compact instructions" no `CLAUDE.md` | raiz | Toda sessão (por isso curtas) |
| `.claude/settings.json` (bloqueio de leitura) | `.claude/` | Aplicado pelo Claude Code, sem depender do modelo |
| `.claude/rules/<módulo>.md` (regras por caminho) | `.claude/rules/` | Só quando o agente lê arquivo do módulo |
| `.claude/agents/*.md` (subagents) | `.claude/agents/` | Contexto próprio; só o resumo volta |
| `check-file-size.sh` | `scripts/` | Na verificação de cada tarefa |
| `check-memory-size.py` (teto do `STATE.md` e do `LEARNINGS.md`) | `scripts/`, ligado como hook em `.claude/settings.json` | A cada edição desses dois arquivos, ao fim de cada resposta e na verificação |
| Arquivo morto `STATE-HISTORICO.md` e `LEARNINGS-ARQUIVO.md` | `docs/archive/` | Nunca; consultado com busca |
| Campos `Contexto:` e `Modo:` em cada tarefa do `BACKLOG.md` | `docs/BACKLOG.md` | Quando o agente abre a tarefa |
| `.claude/skills/<rotina>/SKILL.md` (rotinas que se repetem) | `.claude/skills/` | Só a descrição fica no contexto; o corpo carrega ao usar |
| `CONTEXT-LOG.md` (medição por tarefa) | `docs/CONTEXT-LOG.md` | Só para acrescentar uma linha e para o relatório (ver `context-log.md`) |
| `scripts/vibe-docs/` (relatórios) | `scripts/vibe-docs/` | Quando alguém roda |

A regra de projeto: **a arquitetura funciona sem nenhuma ferramenta de terceiros.** Graphify, claude-mem e afins (ver `skills-recommendation.md`) são aceleradores opcionais por cima desta base; se mudarem ou sumirem, nada aqui quebra.

## As camadas de contexto

| Camada | O que carrega | Quando | Orçamento |
|---|---|---|---|
| 0 — Sempre | `CLAUDE.md`, `STATE.md`, `LEARNINGS.md`, regras sem `paths` | Início de toda sessão | ≤ ~6 mil tokens somados; `STATE.md` ≤ 3 KB e `LEARNINGS.md` ≤ 6 KB, por hook |
| 1 — Por caminho | `.claude/rules/<módulo>.md` | O agente lê um arquivo do módulo | ≤ 60 linhas cada |
| 2 — Por tarefa | Trechos de documento listados em `Contexto:` + `CONTEXT-MAP.md` | Início da tarefa | Só o trecho, nunca o documento inteiro |
| 3 — Por subagent | Busca ampla, leitura de especificação, suíte de testes, revisão | Quando a tarefa exige volume | Contexto isolado; volta resumo |
| 4 — Índice externo (opcional) | Grafo do código, memória entre sessões | Consulta | Ver `skills-recommendation.md` |

Uma instrução no `CLAUDE.md` é pedido, não garantia: o agente pode deixar de segui-la com o contexto cheio. Por isso o que pode ser imposto vira configuração (`permissions.deny`, verificação de tamanho, subagent com ferramentas restritas) e só o resto fica como instrução.

Duas consequências da forma como o Claude Code carrega arquivos (confirme na documentação atual, que muda):
- `@arquivo` dentro do `CLAUDE.md` expande o arquivo inteiro em toda sessão; organiza, não economiza. Só `STATE.md` e `LEARNINGS.md` entram assim.
- `CLAUDE.md` da raiz sobrevive à compactação; regra com `paths:` volta só quando o arquivo correspondente é lido de novo. Por isso **princípios invioláveis ficam no `CLAUDE.md` da raiz e nunca em regra por caminho.**

## Insumos necessários

Gere por último na cadeia, junto com o `CLAUDE.md`. Precisa de:
- `ARCHITECTURE.md` com a seção "Módulos e Fronteiras" (ver `architecture.md`) — é dela que saem o mapa e as regras por módulo.
- `SETUP-RUNBOOK.md` com a estrutura de pastas e `TEST-STRATEGY.md` com o comando de verificação — os caminhos e comandos entram nos arquivos do kit. **Nunca invente caminho nem comando**: o que ainda não existe fica `PENDENTE` e o artefato correspondente não é gerado (ver "Regras específicas").
- Seção 21 do Blueprint com os limites de tamanho (próxima seção).

Se o projeto parte de código existente, leia também "Arquivos grandes" em `concept/existing-codebase.md`.

## Frente 1 — Módulos pequenos

### Código

Arquivo grande custa duas vezes: lê-lo inteiro para mudar três linhas, e a degradação de atenção do modelo dentro dele. A prevenção é de projeto, não de disciplina.

**Limites, decididos com o usuário e gravados na seção 21 do Blueprint ("Convenções de código")**, com palpite embutido como sempre: *"proponho alvo de 300 linhas por arquivo de código e teto de 500, com exceção só para código gerado e migrations — serve?"*. O valor exato importa menos que existir e ser verificado. Sem a decisão, a seção 21 tem item `PENDENTE` e o handoff já bloqueia.

**Verificação determinística:** `assets/context-kit/scripts/check-file-size.sh` vai para `scripts/` do repositório e entra no comando de verificação (`TEST-STRATEGY.md`). Acima do alvo avisa; acima do teto falha — o agente não consegue concluir a tarefa sem dividir. Ajuste extensões e pastas excluídas (variáveis no topo do script) à stack real.

**Organização por módulo de domínio, não por camada técnica**, quando o Blueprint não declarar outra preferência: cada módulo com a sua pasta e uma interface pública (`index`), e dependência entre módulos só pela interface. A tarefa típica passa a tocar uma pasta, e o agente lê uma pasta. Apresente isso como alternativa com trade-off ao propor a arquitetura (ver `architecture.md`), não como decisão sua.

**Código legado grande** (projeto que parte de repositório existente): o script aceita `.size-allowlist` — arquivo e tamanho atual, com catraca: o legado listado não pode crescer, e dividi-lo é tarefa de backlog (Onda 0 do `development-plan.md`), não pré-requisito para tudo.

### Documentos

- Cada documento tem **títulos estáveis e IDs** (`BR-04`, `API-12`) como âncora: o agente acha o trecho com busca e lê só ele.
- Documento passou de ~400 linhas: divida por módulo em partes na mesma pasta — `DATA-MODEL.md` vira índice (visão geral, relacionamentos entre módulos, links) e `DATA-MODEL-<MODULO>.md` traz o detalhe. Vale para `BUSINESS-RULES`, `DATA-MODEL`, `API-SPEC`, `TEST-STRATEGY` e `BACKLOG`. Os scripts tratam as partes como o mesmo documento (`check_coverage.py`).
- O `PROJECT.md` nunca é dividido (é a fonte de verdade), mas também nunca é lido inteiro pelo agente: consulta por ID ou seção, quando dois documentos discordam.
- `context_budget.py` mostra o tamanho de cada documento e aponta os que passaram do limite.

## Frente 2 — CONTEXT-MAP.md

Índice de roteamento: diz ao agente **o que abrir para cada tipo de tarefa**, para que ele não precise explorar. Máximo ~150 linhas, com frontmatter padrão (é carregado sob demanda, então o custo dos metadados é baixo, e ele precisa entrar no controle de versão como derivado do Blueprint). Nunca importado com `@`.

```markdown
---
document_type: "context-map"
project: "[nome]"
version: "[versão do PROJECT.md contra a qual foi conferido]"
status: "[rascunho | completo | completo com pendências]"
source: "PROJECT.md"
generated_at: "[data]"
---
# Mapa de Contexto — [Nome do Projeto]

Abra este arquivo para decidir o que ler antes de uma tarefa. Não abra documento inteiro: ache o trecho (busca pelo ID ou título) e leia só ele.

## Por tipo de tarefa

| Ao... | Leia | Não precisa ler |
|---|---|---|
| Criar ou alterar endpoint | `docs/API-SPEC.md` (o `API-xx` da tarefa), `docs/BUSINESS-RULES.md` (as `BR-xx` da tarefa) | `docs/DATA-MODEL.md` inteiro |
| Criar ou alterar tabela/campo | `docs/DATA-MODEL.md` (a `ENT-xx`) | `docs/API-SPEC.md` |
| [outros tipos reais deste projeto: integração, tela, job, migração...] | | |

## Por módulo

| Módulo | Pasta | Interface pública | Regras e princípios | Entidades | Regra de caminho |
|---|---|---|---|---|---|

## Documentos: para que serve cada um

| Documento | Abra quando | Como achar o trecho |
|---|---|---|

## Subagents do projeto

| Subagent | Use quando | Devolve |
|---|---|---|

## Nunca abrir

[o que o `.claude/settings.json` bloqueia — build, lockfiles, gerados, `.env`]
```

Regras do mapa:
- Linhas de "Por tipo de tarefa" nascem dos tipos reais de tarefa do `BACKLOG.md` e da "Onda", não de uma lista genérica.
- Nenhuma contagem de linhas ou número de linha no mapa: eles envelhecem na primeira edição. Quem mede é `scripts/context_budget.py`.
- Toda referência a documento ou ID precisa existir (`check_traceability.py` e `handoff_check.py` conferem).

## Frente 3 — Regras para não ler o projeto inteiro

Entram no `CLAUDE.md` (ver `claude-md.md`, seção "Como ler o projeto") e se apoiam em três mecanismos que não dependem do modelo:

1. **`.claude/settings.json` com `permissions.deny` de `Read`** para build, dependências versionadas, lockfiles, gerados, `.env`. Base em `assets/context-kit/settings.json`; remova o que não se aplica à stack e acrescente o que é específico. Os padrões de caminho e o que a regra cobre (ferramentas de arquivo, e comandos de arquivo reconhecidos no shell) estão na documentação de permissões do Claude Code — confira antes de ajustar.
2. **Regras por caminho** (`.claude/rules/<módulo>.md`) para convenção de módulo que só importa quando se mexe nele. Uma por módulo, ≤ 60 linhas: responsabilidade, fronteira, `BR`/`ENT` do módulo com o documento onde estão, arquivo de referência, armadilhas. Só o campo `paths` do cabeçalho é lido; use `assets/context-kit/rules/_module.md`. Preferimos regra central a `CLAUDE.md` por pasta porque, ao documentar, a pasta do módulo ainda não existe; quando existir e o dono do módulo preferir, migrar é trivial.
3. **`Contexto:` em cada tarefa do backlog** (ver `backlog.md`): a lista exata do que ler e onde tocar. A tarefa vira o ponto de entrada, e o agente não precisa decidir sozinho o que explorar.

## Frente 4 — Subagents

Um subagent roda em contexto próprio e devolve só o resumo; serve para o que produz volume que não será reusado. Não serve para tarefa curta ou que precisa de vai e vem com o usuário, e cada um consome uso próprio — por isso poucos, e só os que se pagam.

O kit traz três em `assets/context-kit/agents/`, todos de leitura ou verificação (nenhum edita código):

| Subagent | Para que | Modelo | Por que se paga |
|---|---|---|---|
| `test-runner` | Rodar a suíte e devolver só as falhas | haiku | Saída de teste é o maior gerador de contexto descartável |
| `spec-reader` | Extrair de `docs/` só o trecho que a tarefa precisa | haiku | Substitui abrir documento grande no contexto principal |
| `rules-reviewer` | Conferir o diff contra `BR-xx` e `PRINC-xx` | sonnet | Lê vários documentos e o diff num contexto separado e devolve só as violações |

Preencha os marcadores `[[...]]` (comando de verificação, caminhos) a partir do `TEST-STRATEGY.md` e do `SETUP-RUNBOOK.md`; `handoff_check.py` bloqueia se sobrar algum. Para busca ampla no código o Claude Code já traz o subagent Explore — o `CLAUDE.md` manda usá-lo; não crie um duplicado.

Não gere por padrão um subagent que **escreve** código. Implementação paralela em worktrees (`isolation: worktree`) só se justifica quando o backlog tem tarefas independentes em módulos diferentes; consome bem mais uso, então proponha ao usuário em vez de instalar. Nunca instale subagent em `~/.claude/`: o kit é do projeto, versionado.

## Frente 5 — Controle de contexto durante o desenvolvimento

O que vai no `CLAUDE.md` (curto) e o que vai para o `SETUP-RUNBOOK.md` (guia para a pessoa, nunca carregado):

- **Uma tarefa por sessão.** Terminou (verificação passou, backlog marcado, `STATE.md` e `LEARNINGS.md` gravados, commit feito), `/clear`. Nada se perde: o estado está em arquivo.
- **`Compact instructions` no `CLAUDE.md`**: o que preservar ao compactar (tarefa atual e critério de pronto, arquivos alterados, última falha de teste, decisões e dúvidas em aberto) e o que descartar (leituras de documentos, resultados de busca).
- **Sinais para a pessoa** (guia do runbook): `/context` para ver o que ocupa a janela, `/usage` para ver o que consome o plano, a barra de status com o uso do contexto. Heurística nossa, não do produto: passou de metade da janela, termine a tarefa em curso, grave o estado e abra sessão nova.
- **Modelo e esforço por tarefa**: tarefa bem delimitada com `Contexto:` pede menos modelo e menos esforço que decisão de arquitetura. O guia registra a regra.
- **Plano antes de tarefa grande**: plano em arquivo sobrevive à compactação; tarefa que cruza módulos vira plano primeiro.
- **Gasto por tarefa**: `Modo:` no backlog (esforço e plano), medido no `CONTEXT-LOG.md`.
- **Cache de prompt**: editar o `CLAUDE.md` no meio da sessão não tem efeito até `/clear`, e pausa longa faz a primeira mensagem reprocessar tudo; o guia do runbook diz para gravar o estado e abrir sessão nova em vez de retomar conversa grande.
- **Filtrar saída** (opcional): hook que corta a saída do comando de teste. `assets/context-kit/scripts/filter-test-output.sh` é o modelo; o formato do hook e a variável do diretório do projeto mudam, então confira a documentação de hooks atual antes de ligar, e ajuste o padrão ao comando real. Com o `test-runner`, costuma ser dispensável.

## Frente 6 — Memória com teto

`STATE.md` e `LEARNINGS.md` são a única parte da camada 0 que o agente escreve, e escreve a cada tarefa. Tudo o mais na camada 0 só muda quando alguém decide; esses dois crescem sozinhos. No primeiro projeto que chegou longe na implementação, o que carregava em toda sessão chegou a 665 KB e foi podado à mão; uma semana depois, só esses dois somavam 212 KB de novo, cerca de 55 mil tokens em toda sessão — com as regras "cabe numa tela" e "até 60 linhas" escritas no topo de cada um.

As quatro causas, e o que responde a cada uma:

| Causa | Resposta |
|---|---|
| O limite era só instrução, conferida no fim da onda e sem impedir nada | Hook que recusa na hora da escrita |
| A medida era linhas, e uma linha pode ter mil caracteres | Teto em bytes: `STATE.md` ≤ 3 KB, `LEARNINGS.md` ≤ 6 KB |
| "Sobrescreva" sem dizer para onde vai o detalhe: o agente guardava a narrativa no estado para não perdê-la | Arquivo morto desde a primeira sessão e destino definido para cada coisa (relato → commit; resumo da tarefa → `STATE-HISTORICO.md`; aprendizado de módulo → regra do módulo) |
| Acrescentar era automático e podar pedia aprovação | Mover para o arquivo morto faz parte da rotina, sem aprovação; aprovação só para apagar e para promover |

**O que gerar:**

1. `scripts/check-memory-size.py`, copiado de `assets/context-kit/scripts/`. Só biblioteca padrão do Python 3.8+. Os tetos são variáveis de ambiente com os padrões acima; mude-os só com motivo, e repita a mudança em `MEMORY_MAX_BYTES` de `scripts/_common.py` se o projeto usar os relatórios.
2. Os dois hooks em `.claude/settings.json`, já no modelo `assets/context-kit/settings.json`:
   - `PostToolUse` com matcher `Write|Edit|MultiEdit`: se o arquivo editado for um dos dois e passar do teto, sai com código 2 e a mensagem volta ao agente, dizendo o que mover e para onde;
   - `Stop`: impede o agente de encerrar com um dos dois acima do teto — pega o que foi escrito por fora das ferramentas de edição. Respeita `stop_hook_active` para não entrar em laço.
   
   Confira o formato de hooks na documentação atual antes de ajustar (eventos, código de saída 2, `${CLAUDE_PROJECT_DIR}`).
3. `python3 scripts/check-memory-size.py` no comando de verificação (`TEST-STRATEGY.md`) e, portanto, no CI: vale mesmo com os hooks desligados.
4. `docs/archive/STATE-HISTORICO.md` e `docs/archive/LEARNINGS-ARQUIVO.md`, a partir dos modelos em `assets/context-kit/archive/`, com as regras no topo. Nunca importados com `@`; o `CLAUDE.md` os lista em "Documentação de referência" com a instrução de buscar, não abrir.

`context_budget.py` e `handoff_check.py` bloqueiam se um dos dois passar do teto, se o hook `PostToolUse` não estiver ligado ou se o script não existir; `build_handoff_pack.py` completa o arquivo morto e o script a partir dos modelos quando faltarem.

## Skills do projeto: rotinas que se repetem

Instruções de rotina que só valem para um tipo de tarefa (criar endpoint, criar migration, integrar com o gateway) não pertencem ao `CLAUDE.md`, que as carregaria em toda sessão. Viram skills de projeto em `.claude/skills/<rotina>/SKILL.md`: só a descrição fica no contexto; o corpo carrega quando a rotina é usada. Modelo em `assets/context-kit/skills/task-skill.template.md` (copie para `.claude/skills/<rotina>/SKILL.md`).

- **Gere uma skill só para tipo de tarefa que aparece ao menos 3 vezes no backlog** e que tem um arquivo-exemplo real (Onda 1). Antes disso a skill descreveria uma rotina que ninguém executou.
- **No máximo 5 por projeto.** Cada descrição entra no contexto em todo turno; muitas descrições viram o problema que a skill devia resolver.
- **Descrição curta, começando pelo que o pedido conteria** ("criar ou alterar endpoint da API"), para o agente achar a skill pelo pedido; o corpo ≤ ~120 linhas (a documentação recomenda < 500).
- **A skill aponta o exemplo do projeto e os trechos de documento por ID**; nunca repete o conteúdo do `CLAUDE.md`, de regra de negócio nem de documento.
- Skill de projeto é código do projeto: vai versionada. Nunca instale em `~/.claude/`.

## Medição e feedback

Os limites do kit são palpites; a medição diz se estão certos.

1. **`CONTEXT-LOG.md`**: uma linha por tarefa (modo, subagents, se compactou, se foi refeita, custo lido pela pessoa no `/usage`). Ver `context-log.md`. `scripts/context_log_report.py` resume.
2. **Leituras fora do `Contexto:` (opcional)**: o hook `assets/context-kit/hooks/log-reads.sh` registra os arquivos lidos e `python scripts/vibe-docs/reads_report.py TASK-xxx --reset` compara com o `Contexto:` da tarefa ao fim dela. Muita leitura fora do contexto significa backlog mal escrito, e o conserto é reescrever o `Contexto:`. Depende de `jq` e `python3`; o hook roda assíncrono e **não vem ligado**: acrescente o trecho de `assets/context-kit/settings.reads-log.json` a `.claude/settings.json` só se o usuário quiser, e confirme com uma leitura de teste que o log recebe linhas (o nome do campo do caminho na entrada do hook deve ser conferido na documentação atual). Ponha `.claude/logs/` no `.gitignore`.
3. **Regra de leitura dos dados**: `Refeito` alto vale mais que `Custo` baixo. Economia que aumenta o retrabalho não é economia; antes de cortar mais contexto, reveja `Modo:` (mais plano, mais esforço).

## Fechamento de onda (higiene)

Contexto só encolhe se alguém o poda. Quando a última tarefa de uma onda termina, o `CLAUDE.md` manda rodar `python scripts/vibe-docs/context_budget.py docs` e propor ao usuário, sem executar sozinho:
- promover para `Convenções` o que virou regra do projeto e apagar do arquivo morto o que deixou de valer de vez (a poda do dia a dia não espera a onda: o hook a impõe a cada tarefa);
- apagar regra de `.claude/rules/` que o modelo cumpre sozinho ou que a arquitetura já impõe (revisar também depois de troca de modelo);
- dividir documento que passou de ~400 linhas e arquivo que está perto do teto;
- resumir as linhas da onda no `CONTEXT-LOG.md` em uma só;
- conferir o `CONTEXT-MAP.md` contra o que existe (módulo novo, caminho que mudou).

## Execução sem supervisão

Rodada automática (agendamento, CI, lote de tarefas) sem alguém acompanhando precisa de teto: número máximo de turnos e gasto máximo por execução (opções `--max-turns` e `--max-budget-usd`; confira os nomes atuais). Os subagents do kit já levam `maxTurns`. O guia do runbook registra a regra para a pessoa.

## Verificação obrigatória ao terminar

1. `scripts/context_budget.py <pasta>` — leia o relatório com o usuário (o que é carregado sempre, documentos acima do limite).
2. `scripts/handoff_check.py <pasta>` — bloqueia sem `CONTEXT-MAP.md`, sem a seção "Como ler o projeto" no `CLAUDE.md`, com marcador `[[...]]` sobrando no kit, com JSON inválido, sem o hook de tamanho da memória ou com `STATE.md`/`LEARNINGS.md` acima do teto.
3. `scripts/check_traceability.py <pasta>` — IDs do mapa e das regras por módulo existem no Blueprint.
4. `scripts/build_handoff_pack.py <pasta> <saída>` — monta o repositório no layout final (`CLAUDE.md` e `.claude/` na raiz, documentos em `docs/`) para o usuário extrair.

## Regras específicas

- **Nunca invente caminho de módulo, comando ou limite.** Se a estrutura de pastas ainda não foi decidida, gere o `CONTEXT-MAP.md` só com módulos e documentos (sem coluna de pasta), não gere `.claude/rules/` e registre a pendência; o kit é completado quando a Onda 1 criar o módulo de referência.
- **Cada linha do `CLAUDE.md` e de cada regra por caminho concorre por contexto.** Antes de acrescentar, pergunte se a linha muda uma decisão do agente; se não, corte.
- **Subagent e regra de caminho nunca contradizem o `CLAUDE.md`.** Em conflito, o `CLAUDE.md` vence — e o conflito é um defeito a corrigir.
- **Nada deste passo instala software.** Ferramentas de terceiros são recomendadas por `skills-recommendation.md` e instaladas só com aprovação do usuário.
- **Projeto já documentado antes deste passo:** rode "Migrar projeto existente" do `SKILL.md`; ele gera o kit sem tocar no Blueprint.
