# CONTEXT-LOG.md — Registro de custo de contexto por tarefa

## Propósito
Os limites do kit de contexto (tamanho de arquivo, orçamento de tokens, tamanho das regras) são palpites até serem medidos. Este arquivo é a medição: uma linha por tarefa concluída, mantida pelo agente, que permite responder com dados "o kit está funcionando?" e "qual tarefa custou 10 vezes mais que as outras?". Sem ele, otimizar contexto é adivinhar.

## O que torna este documento diferente
Como `STATE.md` e `LEARNINGS.md`, é mantido pelo agente de implementação; a skill gera a versão inicial. Diferente deles, **nunca é importado com `@` nem lido por padrão**: só é aberto para acrescentar uma linha (ao fim de cada tarefa) e quando a pessoa pede o relatório. Não leva frontmatter nem versão.

## Estrutura obrigatória

```markdown
# Registro de contexto — [Nome do Projeto]

<!-- Regras (para quem mantém):
- Uma linha por tarefa concluída, ao fim dela, antes do commit. Não abra este arquivo antes disso.
- Preencha tudo que você sabe. "Custo" é da pessoa: ela cola o que o /usage mostrou; deixe em branco.
- "Leituras": o que `reads_report.py` imprimiu, se o hook de leituras estiver ligado; senão "—".
- Limite: 200 linhas. No fechamento de onda, resuma as linhas da onda em uma só e apague as demais.
-->

| Tarefa | Modo | Leituras | Subagents | Compactou | Refeito | Custo | Obs |
|---|---|---|---|---|---|---|---|
```

- **Modo:** o `Modo:` da tarefa no backlog, como foi executada (ex.: `normal · plano`).
- **Subagents:** quais foram usados (`test-runner`, `spec-reader`...), ou "—".
- **Compactou:** sim/não — a conversa foi compactada durante a tarefa? É sinal de tarefa grande ou `Contexto:` inchado.
- **Refeito:** sim/não — a tarefa foi desfeita ou refeita depois de dada como pronta? É o sinal de que a economia custou qualidade.
- **Custo:** valor que a pessoa leu no `/usage` (qualquer unidade, desde que constante). Vazio é aceitável; o relatório avisa.

## Como usar
`scripts/context_log_report.py <pasta>` (ou a cópia em `scripts/vibe-docs/` no repositório) resume: custo médio e mediano, tarefas mais caras, quantas compactaram, quantas foram refeitas, quais leram muito fora do `Contexto:`. Duas regras de leitura do relatório:
- **Refeito alto anula a economia.** Se mais de ~1 em 5 tarefas é refeita, a economia está custando qualidade: reveja o `Modo:` (mais plano, mais esforço) antes de cortar mais contexto.
- **Compactou ou leu fora do Contexto em muitas tarefas** aponta para o backlog (tarefa grande, `Contexto:` incompleto), não para o agente.

## Regras específicas
- **Gere junto com `CLAUDE.md`, `STATE.md` e `LEARNINGS.md`**; a rotina de fim de tarefa do `CLAUDE.md` manda acrescentar a linha.
- **Nunca registre aqui decisão, aprendizado ou estado**: vão para o Blueprint, `LEARNINGS.md` e `STATE.md`.
- **Não invente custo.** Número que o agente não leu fica em branco.
