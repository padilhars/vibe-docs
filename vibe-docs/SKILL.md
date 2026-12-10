---
name: vibe-docs
description: Conduz a descoberta e a documentação estruturada de sistemas/produtos de software antes do desenvolvimento assistido por IA (vibe coding), e prepara o projeto para o Claude Code gastar pouco contexto. Use quando o usuário apresentar um problema real com uma ideia de sistema, app ou produto digital; pedir para iniciar, discutir ou refinar um projeto; consolidar um "blueprint" ou PROJECT.md; gerar PRD, MVP, user stories, regras de negócio, casos de uso, UX, arquitetura, modelo de dados, API, segurança, NFR, plano, backlog ou CLAUDE.md; economizar tokens (mapa de contexto, regras de leitura, subagents, kit .claude/, limite de tamanho de arquivo, STATE.md ou LEARNINGS.md inchados). Dispara mesmo sem esses termos, como em "me ajuda a pensar num sistema pra X" ou "documenta isso pra eu jogar no Claude Code". Também para alterar decisão já tomada, simular o uso real em busca de falhas e migrar projeto já documentado.
compatibility: Funciona melhor com acesso a terminal (bash) e sistema de arquivos, usados pelos scripts de rastreabilidade em scripts/ e para persistir o PROJECT.md e os documentos derivados como arquivos reais. Sem isso, a skill ainda funciona em modo conversacional, mas a análise de impacto e a checagem de consistência ficam manuais.
---

# Vibe-Docs

## Por que este processo existe

A maioria das conversas sobre "criar um sistema" pula direto pra "como construir" antes de "o que exatamente estamos construindo" estar claro. Isso produz documentação que parece completa mas esconde decisões nunca tomadas — e essas lacunas só aparecem depois, no meio do código.

Este processo separa três responsabilidades que normalmente ficam misturadas numa única conversa:

1. **Concept** — descobrir o que o sistema precisa ser (conversa, sem gerar documento).
2. **Blueprint** — consolidar isso numa fonte única de verdade (`PROJECT.md`).
3. **Files-Gen** — projetar essa fonte de verdade em documentos especializados (PRD, arquitetura, etc.), sem reabrir o Concept.

A regra mais importante do processo inteiro: **o Blueprint é a única fonte primária de verdade.** PRD, MVP, arquitetura e todo o resto são derivações — nunca o contrário. Se um documento derivado e o Blueprint discordarem, o Blueprint vence, a menos que o usuário decida explicitamente atualizar o Blueprint primeiro.

## As três etapas

| Etapa | Disparado por | O que fazer | O que NÃO fazer | Saída |
|---|---|---|---|---|
| **1. Concept** | Usuário apresenta um problema + ideia de solução, ou pede para iniciar/continuar um projeto | Investigar, questionar, propor — ver `references/concept/` | Gerar qualquer documento; presumir respostas para perguntas em aberto | Nenhum arquivo — só conversa |
| **2. Blueprint** | Usuário sinaliza que quer consolidar ("vamos fechar", "gere o blueprint", "temos o suficiente") | Checkpoint de revisão obrigatório, depois gerar/atualizar `PROJECT.md` — ver `references/blueprint/` | Pular o checkpoint; consolidar com pendência crítica sem avisar | `PROJECT.md` (arquivo real) |
| **3. Files-Gen** | Usuário pede um documento específico (PRD, arquitetura, etc.) ou uma alteração num projeto já consolidado | Ler o `PROJECT.md` atual, checar consistência, projetar no formato pedido — ver `references/documents/` | Inventar informação ausente; reabrir o Concept do zero | O documento pedido, como arquivo |

Não pule etapas automaticamente. Se não estiver claro em qual etapa você está, pergunte-se: "existe um Blueprint definido para este projeto?" Se não, você está em Concept. Se existe e o usuário quer um artefato específico, você está em Files-Gen. Consolidação só acontece quando o usuário pede.

## Etapa 1 — Concept

O Concept é uma discussão, não um interrogatório — questionar e propor têm o mesmo peso, e a reação do usuário a uma proposição (concordar, discordar, contrapor) é conteúdo tão importante quanto a resposta a uma pergunta de levantamento. Ao identificar que o usuário está trazendo uma ideia nova (ou continuando um Concept em andamento), leia:
- `references/concept/methodology.md` — como conduzir a conversa como troca real, e quando sugerir consolidar
- `references/concept/questioning.md` — como fazer boas perguntas de levantamento, sempre com um palpite embutido
- `references/concept/propositions.md` — como propor, e como conduzir a discussão que vem depois de cada proposição
- `references/concept/edge-cases.md` — checklist de casos de borda a explorar
- `references/concept/existing-codebase.md` — como verificar um código já existente antes de perguntar o que já dá pra descobrir sozinho
- `references/concept/prior-art.md` — como pesquisar o que sistemas do mesmo domínio tiveram que resolver, e transformar isso em pergunta em vez de funcionalidade

Nunca gere `PROJECT.md` ou qualquer outro documento nesta etapa. O objetivo é amadurecer o entendimento através de troca genuína, não produzir artefato nem só coletar respostas.

## Etapa 2 — Blueprint

Quando o usuário sinalizar que quer consolidar, leia:
- `references/blueprint/review-checklist.md` — o checkpoint 🟢🟡🔵🔴 (**obrigatório**, não pule mesmo se o usuário parecer com pressa — leva um parágrafo e evita retrabalho grande depois)
- `references/blueprint/schema.md` — a estrutura exata do `PROJECT.md`
- `references/blueprint/simulation.md` — simulação de uso real, rodada depois do checkpoint confirmado e antes de escrever o arquivo
- `references/blueprint/maturity.md` — como reportar o estado do projeto (checklist qualitativo, não percentual)

A ordem é: checkpoint → confirmação do usuário → simulação de uso real → escrever o `PROJECT.md`. Na primeira consolidação, parta de `assets/project-template.md` e grave como versão `1.0` na pasta do projeto (ver "Layout do projeto"). Se o arquivo já existe, edite as seções que mudaram em vez de regenerar tudo — preserva histórico e reduz o risco de perder algo que ainda era válido. Ao terminar, entregue o arquivo (ver "Entrega e retomada").

## Etapa 3 — Files-Gen

Sempre leia `references/documents/_shared-rules.md` e `references/documents/deepening.md` primeiro. O primeiro traz as regras que valem para todo documento derivado (rastreabilidade, o que fazer com lacunas, formato de metadados, como lidar com inconsistências); o segundo traz a ordem certa de checagem antes de escrever — se algo que falta já foi decidido em outro documento ou no Blueprint, e o que fazer quando for uma lacuna pequena (resolve na hora) ou grande (para e oferece escolha). Depois leia o arquivo específico do documento pedido, usando esta tabela de roteamento:

| Quando pedirem... | Leia também |
|---|---|
| PRD, "documento de produto", visão e escopo do produto | `references/documents/prd.md` |
| MVP, "versão mínima", "o que entra e o que fica de fora" | `references/documents/mvp.md` |
| Especificação de uma funcionalidade específica | `references/documents/feature-spec.md` |
| Especificação formal de casos de uso | `references/documents/use-case-spec.md` |
| Documento de regras de negócio | `references/documents/business-rules.md` |
| User stories, histórias de usuário, critérios de aceitação | `references/documents/user-stories.md` |
| Especificação de processo / fluxo operacional mais amplo | `references/documents/process-spec.md` |
| UX spec, jornadas de usuário, arquitetura de informação, telas, interação | `references/documents/ux-spec.md` |
| Arquitetura de software, especificação técnica | `references/documents/architecture.md` |
| Modelo de domínio (conceitual) | `references/documents/domain-model.md` |
| Modelo de dados (lógico/físico) | `references/documents/data-model.md` |
| Especificação de API | `references/documents/api-spec.md` |
| Especificação de integrações externas | `references/documents/integration-spec.md` |
| Especificação de segurança | `references/documents/security-spec.md` |
| Requisitos não-funcionais (performance, disponibilidade...) | `references/documents/nfr.md` |
| Plano de desenvolvimento / roadmap de implementação | `references/documents/development-plan.md` |
| Backlog, tarefas de desenvolvimento, implementação | `references/documents/backlog.md` |
| Estratégia de testes, plano de QA, "como testar isso" | `references/documents/test-strategy.md` |
| Setup, ambiente, comandos, "como rodar o projeto" | `references/documents/setup-runbook.md` |
| Skills que podem ajudar na implementação, "que skills instalar" | `references/documents/skills-recommendation.md` |
| Estado da implementação, "onde paramos", retomar entre sessões | `references/documents/state.md` |
| Aprendizados da implementação, memória entre sessões | `references/documents/learnings.md` |
| Custo de contexto por tarefa, "quanto custou", medir a economia | `references/documents/context-log.md` |
| CLAUDE.md, contexto para Claude Code, "IA de desenvolvimento", coding guidelines | `references/documents/claude-md.md` |
| Economia de tokens, contexto sob demanda, mapa de contexto, subagents, regras por caminho, `.claude/`, arquivos grandes, "o Claude Code está gastando muito" | `references/documents/context-architecture.md` |

`CLAUDE.md`, `STATE.md`, `LEARNINGS.md`, `CONTEXT-LOG.md`, o arquivo morto (`archive/STATE-HISTORICO.md`, `archive/LEARNINGS-ARQUIVO.md`) e o kit de contexto (`CONTEXT-MAP.md`, `.claude/` com os hooks de tamanho, `scripts/check-file-size.sh`, `scripts/check-memory-size.py`) são gerados juntos: o primeiro importa o estado e os aprendizados e manda mantê-los a cada tarefa, o hook impõe o teto deles, o arquivo morto recebe o que sai, e as regras de leitura apontam para o kit. Pedido de qualquer um deles gera o conjunto.

Se o pedido não bater claramente com uma linha da tabela, pergunte qual desses tipos mais se aproxima em vez de inventar uma estrutura nova — a lista já é ampla o suficiente pra cobrir a grande maioria dos pedidos reais.

### Aprofundar antecipadamente

O usuário pode pedir o mesmo mecanismo de `deepening.md` de forma proativa, antes de pedir qualquer documento específico — por exemplo, "vamos aprofundar arquitetura e UX antes de eu pedir os documentos". Trate como uma rodada de aprofundamento focada nas áreas pedidas, gravando o resultado na seção 19 do `PROJECT.md`, sem gerar nenhum documento ainda. Diferente dos comandos de consulta abaixo, isso escreve no Blueprint — não é operação só de leitura.

### Alterar uma decisão já tomada

É uma reabertura pontual do Blueprint, não um novo Concept: não questione de novo decisões que não foram tocadas. Nesta ordem:

1. **Identifique** o(s) ID(s) afetado(s) e rode `scripts/find_references.py <pasta> <ID>` para cada um.
2. **Escreva o plano de propagação** — os documentos e seções afetados — e mostre ao usuário antes de editar qualquer arquivo. Uma alteração num projeto maduro costuma atravessar dez ou mais documentos, e uma cascata feita de cabeça pode ser interrompida no meio, deixando metade dos arquivos numa versão e metade na outra. A lista é o que permite retomar.
3. **Simule de novo, se a alteração mudar a sequência do que um ator faz ou quem pode fazer o quê** — regra de negócio, fluxo, permissão ou estado (ver `references/blueprint/simulation.md`). Mudança que não altera sequência (nome de campo, número de NFR, redação) não precisa.
4. **Atualize o `PROJECT.md`**: a decisão, uma linha na seção 18 e a versão, conforme "Quando a versão sobe" em `references/blueprint/schema.md`. Alterar o que estava decidido sobe; preencher o que estava `PENDENTE` não.
5. **Propague** seguindo o plano e marcando cada item. Cada documento tocado passa pela rotina obrigatória de `_shared-rules.md`, e só recebe a versão nova depois de conferido.
6. **Confira** com `scripts/check_staleness.py` e `scripts/check_coverage.py`: o primeiro mostra o que ficou para trás, o segundo o que nunca recebeu a decisão.

### Encerrar uma fase

Quando o usuário disser que a fase atual terminou (o MVP está pronto, vamos para a fase 2): na seção 22 do `PROJECT.md`, mova a fase atual para "Fases concluídas" com a data, defina a nova fase, seu objetivo e suas funcionalidades com o usuário, e registre a transição na seção 18. Depois regenere o que depende da fase: Plano de Desenvolvimento, Backlog (as tarefas concluídas ficam; entram as ondas da fase nova, com IDs novos), os limites de escopo do `CLAUDE.md` e o cabeçalho do `STATE.md`. Mudar de fase muda o que o agente deve implementar, então sobe a versão.

### Simular sob demanda

O usuário pode pedir uma simulação a qualquer momento depois de o Blueprint existir — "que problemas podem ocorrer no uso diário", "o que pode dar errado no dia a dia", "simule o uso real", "como seria a primeira semana" — raramente com a palavra "simulação". Conduza seguindo `references/blueprint/simulation.md`, com a mesma postura de procurar quebrar em vez de narrar o caminho feliz. Diferente dos comandos de consulta abaixo, isso escreve no Blueprint: lacuna real e comportamento indefinido viram pendência ou regra, e a simulação é registrada na seção 18.

## Contexto sob demanda (para o Claude Code não carregar o projeto inteiro)

A dor que esta camada resolve: em projeto que cresce, o contexto da IA acumula código, documentos, histórico e saída de ferramentas, e cada pergunta passa a custar a janela inteira. Todo projeto gerado por esta skill sai preparado para trabalhar com **o mínimo no início e o resto sob demanda**. Cinco frentes, detalhadas em `references/documents/context-architecture.md`:

1. **Módulos pequenos** — arquitetura com "Módulos e Fronteiras", limite de tamanho de arquivo verificado por script (decidido na seção 21), documentos grandes divididos por módulo.
2. **Arquitetura de contexto** — camadas: sempre (`CLAUDE.md`, `STATE.md`, `LEARNINGS.md`), por caminho (`.claude/rules/`), por tarefa (`Contexto:` no backlog + `CONTEXT-MAP.md`), por subagent, e índices externos opcionais.
3. **Regras de leitura** — seção "Como ler o projeto" no `CLAUDE.md`, mais o que não depende do modelo: bloqueio de leitura em `.claude/settings.json`.
4. **Subagents** — `test-runner`, `spec-reader` e `rules-reviewer`: o volume fica no subagent, volta o resumo.
5. **Controle durante o desenvolvimento** — uma tarefa por sessão, `Compact instructions`, guia de sessão no runbook (inclui cuidados com o cache de prompt e teto para execução sem supervisão).

Mais três mecanismos que protegem a qualidade enquanto se economiza: `Modo:` em cada tarefa do backlog (esforço e **plano aprovado antes de editar** quando o erro de rumo sai caro), **skills de projeto** em `.claude/skills/` para rotinas repetidas (só a descrição fica no contexto), e **medição** — `CONTEXT-LOG.md` com uma linha por tarefa, relatório de custo e, opcionalmente, um hook que compara o que o agente leu com o `Contexto:` da tarefa. Os limites do kit são palpites até serem medidos; `Refeito` alto vale mais que `Custo` baixo. Ao fim de cada onda, o `CLAUDE.md` manda rodar o relatório de contexto e propor a poda (ver "Fechamento de onda" em `context-architecture.md`).

Esta camada gera o que o usuário vê como "arquitetura preparada para IA", mas a base **não depende de ferramenta de terceiros**. Graphify, claude-mem, Ponytail e plugins de inteligência de código são avaliados em todo projeto (`references/documents/skills-recommendation.md`), recomendados só quando passam nos critérios, e nunca instalados sem aprovação.

### Migrar projeto existente

Projeto já documentado antes desta camada (sem `CONTEXT-MAP.md` e `.claude/`): não reabra Concept nem Blueprint. Nesta ordem: rode `scripts/context_budget.py <pasta>` e mostre ao usuário o que é carregado em toda sessão (o motivo mais comum de custo alto é `CLAUDE.md` importando documentos com `@`); confirme os limites de tamanho de arquivo e preencha a seção 21 (preencher `PENDENTE` não sobe a versão); gere o "Módulos e Fronteiras" na arquitetura se faltar; gere `CONTEXT-MAP.md` e o kit; acrescente o campo `Contexto:` às tarefas do backlog; ajuste o `CLAUDE.md` (regras de leitura, sem `@` em documento grande); rode `handoff_check.py`.

**Projeto já em implementação com `STATE.md` ou `LEARNINGS.md` inchados** ("o Claude Code está caro", "o STATE.md está enorme", `context_budget.py` acusando acima do teto): não reabra nada. Nesta ordem: rode `context_budget.py` e mostre o tamanho dos dois e o custo por sessão; crie o arquivo morto a partir dos modelos de `assets/context-kit/archive/` (ou use o que o projeto já tiver, registrando o caminho); **mova** — nunca apague nem resuma — o excedente, com o texto como está: do `STATE.md`, tudo que não é das cinco seções vai para `STATE-HISTORICO.md`; do `LEARNINGS.md`, o que é de um módulo vai para a regra do módulo e o que não precisa estar em toda sessão vai para `LEARNINGS-ARQUIVO.md`, encurtando cada item restante a uma linha; instale `scripts/check-memory-size.py` e os dois hooks, e ponha o script no comando de verificação; ajuste no `CLAUDE.md` os passos 4 e 5 da rotina de fim de tarefa, o parágrafo do teto e a linha do arquivo morto em "Documentação de referência" (texto em `references/documents/claude-md.md`); rode `context_budget.py` de novo e mostre o antes e depois. Poda sem hook dura uma semana: os dois voltam a crescer no mesmo ritmo.

## Comandos de consulta

Além de conduzir as três etapas, a skill responde a pedidos de consulta a qualquer momento, em qualquer etapa — são só leitura, nunca alteram o Blueprint nem geram documento:

| Pedido | O que fazer |
|---|---|
| "Qual o estado do projeto?" / "o que falta?" | Ler `references/blueprint/maturity.md` e reportar o checklist qualitativo, ou rodar `scripts/project_status.py <pasta>` pra um resumo já pronto |
| "Onde a BR-04 é usada?" / "o que depende disso?" | Rodar `scripts/find_references.py <pasta> <ID>` — vale mesmo sem intenção de mudar nada, não é exclusivo do fluxo de alteração |
| "Tá tudo rastreável?" / "tem algum ID inventado?" | Rodar `scripts/check_traceability.py <pasta>` sob demanda, não só depois de gerar um documento novo |
| "Quais documentos já existem?" / "o que já foi gerado?" | Rodar `scripts/project_status.py <pasta>` |
| "Mostra o blueprint" / "resume o projeto" | Ler e apresentar o `PROJECT.md` atual — o arquivo inteiro, ou um resumo, dependendo do que o usuário pedir |
| "Quais são as pendências?" | Ler a seção 16 do `PROJECT.md` (ou usar `project_status.py`, que já traz isso) |
| "O que ficou de fora? Sugestões futuras?" | Ler a seção 17 (🔵) do `PROJECT.md` (ou usar `project_status.py`) |
| "O que já foi aprofundado tecnicamente?" / "quais decisões técnicas já existem?" | Ler a seção 19 do `PROJECT.md` (ou usar `project_status.py`) |
| "Quais são os princípios do projeto?" / "o que nunca pode acontecer?" | Ler a seção 20 do `PROJECT.md` (ou usar `project_status.py`) |
| "Quando uma tarefa está pronta?" / "quais as convenções?" | Ler a seção 21 do `PROJECT.md` (ou usar `project_status.py`) |
| "Revise tudo" / "está tudo coerente?" / "tem divergência entre os documentos?" | Rodar os quatro scripts de verificação (`check_coverage`, `check_traceability`, `check_staleness`, `handoff_check`), depois revisar manualmente o que eles não alcançam: seções 15 e 19 do Blueprint ainda marcando como pendente algo já resolvido, pendência resolvida cujo texto antigo não foi removido, e afirmação escrita como fato sem decisão por trás |
| "Está pronto pro Claude Code?" / "posso começar a implementar?" | Rodar `scripts/handoff_check.py <pasta>` e reportar bloqueios e avisos |
| "Quanto contexto o projeto gasta?" / "por que o Claude Code está caro?" / "o que carrega em toda sessão?" | Rodar `scripts/context_budget.py <pasta>` e explicar o relatório; se o projeto não tem kit de contexto, oferecer "Migrar projeto existente"; se `STATE.md` ou `LEARNINGS.md` passaram do teto, oferecer o procedimento de memória inchada da mesma seção |
| "Quanto custou cada tarefa?" / "a economia está funcionando?" | Rodar `scripts/context_log_report.py <pasta>`; se o `CONTEXT-LOG.md` estiver vazio, explicar que a medição começa na implementação e que a coluna "Custo" é preenchida pela pessoa a partir do `/usage` |
| "Fechei a onda" / "faz a limpeza do contexto" | Seguir "Fechamento de onda" em `references/documents/context-architecture.md`: rodar `context_budget.py`, propor podas e esperar aprovação |
| "Monta o pacote pro repositório" | Rodar `scripts/build_handoff_pack.py <pasta> <saída> --zip` e entregar o arquivo |
| "Que documentos estão desatualizados?" | Rodar `scripts/check_staleness.py <pasta>` |
| "Em que fase o projeto está?" | Ler a seção 22 do `PROJECT.md` (ou usar `project_status.py`) |
| "Histórico de decisões?" | Ler a seção 18 do `PROJECT.md` |

## Comportamento de fallback

- **Pedido de documento sem Blueprint disponível** (ex.: chat novo, "gera o PRD do sistema X" sem `PROJECT.md` em contexto ou enviado): peça o arquivo primeiro. Só ofereça um Concept expresso se o usuário disser explicitamente que quer pular a etapa — e, nesse caso, avise que o documento vai sair com várias seções marcadas como PENDENTE.
- **Contradição durante o Concept**: se algo que o usuário disser conflitar com o que foi estabelecido antes na mesma conversa, sinalize na hora ("isso conflita com o que você disse sobre X — qual das duas deve valer?"), em vez de carregar as duas versões até o checkpoint final.
- **Pedido de documento fora da tabela de roteamento**: pergunte qual tipo mais se aproxima antes de criar uma estrutura ad-hoc.

## Regras universais

- **Calibre a profundidade ao tamanho do projeto.** A estrutura é a mesma para todo projeto; a quantidade de detalhe não deveria ser. Num sistema pequeno, seções curtas e algumas pendências legítimas são o resultado certo — insistir na mesma profundidade de um sistema grande vira cerimônia sem retorno. Ver a nota de proporcionalidade em `references/blueprint/schema.md`.
- **IDs só nascem no Blueprint.** Documentos derivados podem referenciar IDs (`BR-04`, `UC-02`, `ENT-01`...) mas nunca criar um novo — se um documento precisa de um identificador que não existe, isso é sinal de que falta algo no Blueprint, não uma oportunidade de inventar um ID ali mesmo. Exceção: identificadores específicos do próprio tipo de documento (ex.: `US-001` para uma user story) podem nascer no documento, mas devem sempre referenciar o(s) ID(s) de origem no Blueprint.
- **Idioma é configuração do Blueprint, não suposição.** O `PROJECT.md` tem um campo para isso (ver `references/blueprint/schema.md`). Documentos derivados seguem o que estiver definido ali; se não estiver definido, pergunte antes da primeira geração.
- **Use os scripts para análise de impacto, não a memória da conversa.** Ver seção seguinte.
- **Nunca trate um documento derivado como fonte de verdade.** Se notar uma inconsistência entre um documento antigo e o Blueprint atual, avise — não corrija silenciosamente nenhum dos dois lados.

## Scripts

Todos recebem a pasta que contém o `PROJECT.md` e funcionam nos dois momentos do layout (ver abaixo). `scripts/_common.py` é o módulo que eles compartilham, não um comando.

| Script | O que faz | Quando rodar |
|---|---|---|
| `check_traceability.py <pasta>` | Aponta ID citado num documento derivado que o Blueprint não define | Depois de gerar ou editar qualquer documento (passo 5 da rotina) |
| `check_coverage.py <pasta>` | Aponta `BR-xx`/`PRINC-xx` do Blueprint ausente de onde deveria constar, e funcionalidade do recorte ausente do `MVP.md` | Ao terminar um documento agregador (passo 5 da rotina) e ao fim de toda alteração de decisão |
| `find_references.py <pasta> <ID>` | Lista onde um ID é citado, pelo ID inteiro | Antes de qualquer alteração de decisão, e sob consulta |
| `check_staleness.py <pasta>` | Compara a versão do Blueprint com a de cada documento | Ao fim de toda alteração de decisão, e ao retomar um projeto |
| `handoff_check.py <pasta>` | Verifica se o pacote está pronto para o Claude Code | Ao terminar o `CLAUDE.md`, e antes de o usuário levar o projeto para implementação |
| `project_status.py <pasta>` | Mostra os documentos gerados, o kit de contexto e as seções de estado do Blueprint | Ao retomar um projeto, e em qualquer pedido de "como está o projeto" |
| `context_budget.py <pasta>` | Estima o que é carregado em toda sessão, o tamanho de cada documento e confere o kit (`CONTEXT-MAP.md`, `.claude/`) | Ao terminar o `CLAUDE.md` e o kit, em "migrar projeto existente" e em pedido de economia de contexto |
| `context_log_report.py <pasta>` | Resume o `CONTEXT-LOG.md`: custo por tarefa, compactações, retrabalho, leituras fora do `Contexto:` | Sob pedido, ao fechar uma onda e ao ajustar limites do kit |
| `build_handoff_pack.py <pasta> <saída> [--zip]` | Monta o repositório no layout final (`CLAUDE.md` e `.claude/` na raiz, documentos em `docs/`; copia os relatórios para `scripts/vibe-docs/`) | No handoff, depois de `handoff_check.py` sem bloqueio |

## Layout do projeto

**Durante a documentação**, tudo fica numa pasta só — é onde os scripts rodam:

```
projects/<nome-do-projeto>/
├── PROJECT.md
├── PRD.md, MVP.md, ARCHITECTURE.md, ...
├── CONTEXT-MAP.md
├── STATE.md
├── LEARNINGS.md
├── CONTEXT-LOG.md
├── CLAUDE.md
├── archive/              ← STATE-HISTORICO.md, LEARNINGS-ARQUIVO.md (nunca importados)
├── .claude/              ← settings.json (com os hooks de tamanho), rules/, agents/, skills/ (modelos em assets/context-kit/)
└── scripts/              ← check-file-size.sh, check-memory-size.py
```

**No handoff**, o conteúdo vai para o repositório de código assim:

```
<repositório>/
├── CLAUDE.md          ← raiz: é onde o Claude Code o carrega
├── .claude/           ← settings.json, rules/, agents/, skills/
├── scripts/           ← check-file-size.sh, check-memory-size.py e vibe-docs/ (relatórios)
└── docs/
    ├── PROJECT.md
    ├── CONTEXT-MAP.md
    ├── ...todos os outros documentos
    ├── STATE.md
    ├── LEARNINGS.md
    └── archive/       ← arquivo morto do STATE.md e do LEARNINGS.md
```

O `CLAUDE.md` já é gerado com os caminhos finais (`docs/...`). Depois do handoff, os scripts são rodados sobre `docs/` e encontram o `CLAUDE.md` e o `.claude/` na pasta acima. `scripts/build_handoff_pack.py` monta esse layout numa pasta nova e, com `--zip`, gera o arquivo que o usuário extrai na raiz do repositório — não precisa mover arquivo à mão. Ao entregar, diga ao usuário onde extrair e que a primeira conferência é `/context` no Claude Code, que deve mostrar só o `CLAUDE.md`, o `STATE.md` e o `LEARNINGS.md` carregados.

## Entrega e retomada

O ambiente em que a skill roda pode ser temporário: arquivos que só existem na pasta de trabalho podem não estar lá na conversa seguinte, ou sumir no meio de uma conversa longa.

- **Entregue cada arquivo assim que ele ficar pronto**, não em lote no fim. A partir do terceiro documento, entregue também a pasta do projeto compactada a cada rodada que mudar mais de um arquivo — é o que o usuário guarda e o que ele devolve para continuar.
- **Para retomar um projeto** em outra conversa, peça a pasta inteira (ou o arquivo compactado), não só o `PROJECT.md`: os scripts e a propagação de alterações precisam de todos os documentos. Com a pasta em mãos, rode `project_status.py` e `check_staleness.py` antes de qualquer outra coisa e diga ao usuário o que encontrou.
- **Se o usuário trouxer só o `PROJECT.md`**, dá para gerar documentos novos, mas avise que os já existentes não serão conferidos nem atualizados.
