# Contexto sob demanda

Em projeto que cresce, o custo do Claude Code deixa de ser o que ele escreve e passa a ser o que ele **carrega**: o `CLAUDE.md`, documentos importados com `@`, cada arquivo lido, cada saída de teste, e o histórico inteiro reenviado a cada passo. Depois de algumas horas, uma pergunta de uma linha custa a janela toda.

A Vibe-Docs entrega, em todo projeto, uma arquitetura em que o agente **começa com o mínimo e busca o resto só quando a tarefa mandar**. Ela não depende de nenhuma ferramenta de terceiros: o que é imposto vira configuração, e o que é pedido vira instrução curta.

## As camadas

| Camada | O que carrega | Quando |
|---|---|---|
| 0 — Sempre | `CLAUDE.md`, `STATE.md`, `LEARNINGS.md` | Início de toda sessão (orçamento de ~6 mil tokens somados; `STATE.md` ≤ 3 KB e `LEARNINGS.md` ≤ 6 KB, impostos por hook) |
| 1 — Por caminho | `.claude/rules/<módulo>.md` | Só quando o agente lê um arquivo do módulo |
| 2 — Por tarefa | O `Contexto:` da tarefa e o `CONTEXT-MAP.md` | Início da tarefa; só o trecho, nunca o documento inteiro |
| 3 — Por subagent | Busca ampla, leitura de especificação, suíte de testes, revisão | Quando a tarefa exige volume; volta só o resumo |
| 4 — Índice externo (opcional) | Grafo do código, memória entre sessões | Consulta; ferramentas de terceiros, só com aprovação |

## As seis frentes

1. **Módulos pequenos.** A arquitetura ganha a seção "Módulos e Fronteiras". O limite de tamanho de arquivo (palpite: alvo de 300 linhas, teto de 500) é decidido com você, gravado na seção 21 do Blueprint e **verificado por script** (`check-file-size.sh`) em toda tarefa. Código legado grande entra num `.size-allowlist` que não deixa crescer. Documento acima de ~400 linhas se divide por módulo.
2. **Arquitetura de contexto.** `CONTEXT-MAP.md` diz o que abrir para cada tipo de tarefa. Cada tarefa do backlog traz `Contexto:` (o que ler e onde tocar) e `Modo:` (esforço e plano).
3. **Regras de leitura.** A seção "Como ler o projeto" do `CLAUDE.md` manda achar o trecho antes de abrir, nunca abrir o `PROJECT.md` inteiro e delegar volume. O que não pode depender do modelo vai para `.claude/settings.json`: bloqueio de leitura de build, lockfiles, gerados e `.env`.
4. **Subagents.** `test-runner`, `spec-reader` e `rules-reviewer`: rodam em contexto próprio e devolvem só o resumo. Nenhum deles edita código, e todos têm `maxTurns`.
5. **Controle durante o desenvolvimento.** Uma tarefa por sessão (`/clear` ao terminar, o estado está em arquivo), `Compact instructions` no `CLAUDE.md`, e um guia de sessão no runbook (cache de prompt, `/context`, `/usage`).
6. **Memória com teto.** `STATE.md` e `LEARNINGS.md` têm teto em bytes imposto por hook, e o que sai deles vai para um arquivo morto que nunca é carregado. Veja abaixo.

## Memória com teto

`STATE.md` e `LEARNINGS.md` são a única parte do que carrega em toda sessão que o agente escreve sozinho, e ele escreve a cada tarefa. Sem trava, crescem sem parar. No primeiro projeto que chegou longe na implementação, só os dois chegaram a 212 KB, cerca de 55 mil tokens antes da primeira pergunta, uma semana depois de uma poda manual. Os limites estavam escritos no topo de cada arquivo e não seguraram nada.

| O que falhava | O que a skill faz agora |
|---|---|
| Limite só como instrução, conferido no fim da onda | `scripts/check-memory-size.py` como hook: recusa a escrita acima do teto e diz ao agente o que mover e para onde |
| Limite em linhas, e uma linha chegava a 2 mil caracteres | Teto em bytes: `STATE.md` até 3 KB, `LEARNINGS.md` até 6 KB, item de até ~200 caracteres |
| Nenhum lugar para o detalhe, então ele ficava no estado | Relato na mensagem de commit; resumo da tarefa em `docs/archive/STATE-HISTORICO.md`; aprendizado de módulo na regra do módulo; o resto em `docs/archive/LEARNINGS-ARQUIVO.md` |
| Acrescentar era automático, podar pedia aprovação | Mover para o arquivo morto faz parte da rotina; aprovação só para apagar e para promover |

São dois hooks em `.claude/settings.json`: `PostToolUse`, a cada edição de um dos dois arquivos, e `Stop`, que impede o agente de encerrar com um deles acima do teto. O mesmo script roda no comando de verificação e no CI, para valer mesmo com os hooks desligados. O arquivo morto nunca é importado: quando precisar do detalhe de uma tarefa antiga, o agente busca pelo `TASK-xxx`.

**Projeto já em implementação com os dois inchados:** peça *"o STATE.md e o LEARNINGS.md estão enormes, contenha isso"*. A skill mede, cria o arquivo morto, **move** o excedente com o texto como está (nada é apagado nem resumido), instala o script e os hooks, ajusta a rotina do `CLAUDE.md` e mede de novo. Podar sem instalar a trava resolve por uma semana.

## O que protege a qualidade

Economizar contexto não pode custar acerto. Por isso:

- **`Modo:` em cada tarefa.** Com `plano sim`, o agente apresenta o plano e espera sua aprovação antes de editar. Vale para tarefa que cruza módulos ou toca regra de negócio, princípio inviolável, permissão, pagamento, dado pessoal, migration ou integração externa. `handoff_check.py` avisa se uma tarefa assim está marcada como leve ou sem plano.
- **`rules-reviewer`** confere o diff contra `BR-xx` e `PRINC-xx` em contexto separado, antes de dar a tarefa por concluída.
- **`spec-reader` devolve o texto original**, nunca paráfrase: regra de negócio reescrita é regra alterada.
- **Princípios invioláveis ficam no `CLAUDE.md` da raiz**, que sobrevive à compactação; nunca em regra por caminho.

## Medir, não adivinhar

Os limites do kit são palpites até serem medidos. O `CONTEXT-LOG.md` guarda uma linha por tarefa: modo, subagents usados, se compactou, se foi refeita e o custo (que você cola do `/usage`). `context_log_report.py` resume. **Tarefa refeita pesa mais que custo baixo**: se muitas voltam, corte menos contexto, não mais.

Opcionalmente, um hook registra os arquivos lidos e `reads_report.py` compara com o `Contexto:` da tarefa; muita leitura fora dele quer dizer backlog mal escrito. O hook não vem ligado (precisa de `jq` e `python3`).

Ao fim de cada onda, o `CLAUDE.md` manda rodar `context_budget.py` e **propor**: promover aprendizados a convenção, apagar regras que o modelo já cumpre sozinho, dividir documentos que cresceram. Nada é apagado nem promovido sem a sua aprovação. A poda do dia a dia do `STATE.md` e do `LEARNINGS.md` não espera a onda: o hook a impõe a cada tarefa.

## Skills de projeto

Rotina que só vale para um tipo de tarefa (novo endpoint, migration, integração) não deve ocupar o `CLAUDE.md`. Vira skill em `.claude/skills/`: só a descrição fica no contexto; o corpo carrega ao usar. A skill gera uma só para tipo de tarefa que aparece pelo menos 3 vezes no backlog, no máximo 5 por projeto.

## Ferramentas de terceiros

`SKILLS-RECOMENDADAS.md` avalia em todo projeto quatro candidatas: Graphify (grafo do código), claude-mem (memória entre sessões), Ponytail (menor mudança que atende ao pedido) e plugins de inteligência de código da stack. "Avaliada" não é "recomendada": cada uma passa pelos critérios, a pesquisa é feita na hora e nada é instalado sem aprovação. Casos em que a skill não recomenda por padrão: claude-mem em projeto com dado pessoal ou sensível (a saída de ferramenta pode conter esse dado e passa por um modelo de compressão); Ponytail no modo agressivo, que contesta partes do pedido e briga com os limites de escopo.

## Projeto que já existe

Projeto documentado antes desta camada não precisa de novo Concept. Peça *"migrar para contexto sob demanda"*: a skill roda `context_budget.py`, mostra o que carrega em toda sessão (a causa mais comum de custo alto é `CLAUDE.md` importando documentos com `@`), confirma os limites de tamanho, gera o mapa e o kit, acrescenta `Contexto:` e `Modo:` às tarefas e ajusta o `CLAUDE.md`, sem tocar no Blueprint.

## Montando o repositório

`build_handoff_pack.py <pasta> <saída> --zip` monta o layout final e gera o arquivo para extrair na raiz do repositório. A primeira conferência é `/context` no Claude Code: só `CLAUDE.md`, `STATE.md` e `LEARNINGS.md` devem aparecer carregados.

```
meu-sistema/
├── CLAUDE.md
├── .claude/        settings.json · rules/ · agents/ · skills/
├── scripts/        check-file-size.sh · check-memory-size.py · vibe-docs/ (relatórios)
└── docs/           PROJECT.md · CONTEXT-MAP.md · CONTEXT-LOG.md · demais documentos
    └── archive/    STATE-HISTORICO.md · LEARNINGS-ARQUIVO.md (nunca carregados)
```

Detalhes técnicos: [Scripts](scripts.md) e [Arquitetura da skill](arquitetura-da-skill.md).
