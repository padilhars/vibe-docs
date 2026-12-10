# Backlog — Tarefas de Desenvolvimento

## Propósito
Quebrar o Plano de Desenvolvimento (ou, na ausência dele, as User Stories) em itens de trabalho concretos, no nível de granularidade que alguém pega e implementa diretamente. Cobre o que às vezes é pedido separadamente como "backlog", "tarefas de desenvolvimento" ou "especificação de implementação" — são o mesmo tipo de artefato visto de ângulos ligeiramente diferentes.

## Insumos necessários do Blueprint
User Stories (se já geradas) ou funcionalidades diretamente, Plano de Desenvolvimento (se já gerado, para ordenação), arquitetura (para saber a granularidade técnica das tarefas), e a seção 22 (Fase Atual) — é ela que define quais funcionalidades entram neste backlog. Gerar um backlog com tudo que existe no Blueprint, ignorando a fase, entrega ao agente um escopo maior que o combinado.

## Estrutura obrigatória

```markdown
# Backlog — [Nome do Projeto]

## [Onda — do Plano de Desenvolvimento]

- [ ] **TASK-xxx** — [descrição da tarefa, específica o suficiente para implementar sem perguntar de novo]
  - Origem: US-xxx / FUN-xx
  - Componente: [onde no sistema isso se encaixa, se a arquitetura já existe]
  - Critério de pronto: [como verificar que está concluída, de forma isolada — ver "tamanho certo de uma tarefa" abaixo]
  - Contexto: ler [`docs/BUSINESS-RULES.md` BR-04, `docs/API-SPEC.md` API-12 …]; tocar [pasta ou arquivos que a tarefa deve alterar]
  - Modo: esforço [leve | normal | pesado] · plano [sim | não]
```

O campo `Contexto:` é o que faz a tarefa ser o ponto de entrada do agente: lista os trechos exatos a ler (por ID ou título, nunca "o documento inteiro") e onde a mudança acontece. Sem ele o agente explora para descobrir, e é a exploração que enche a janela de contexto.

## O campo `Modo:` — esforço e plano

Economizar não pode custar qualidade, então o gasto é decidido por tarefa, não por hábito:

- **Plano `sim`** quando um erro de rumo sai caro: a tarefa atravessa mais de um módulo, toca regra de negócio (`BR-xx`), princípio (`PRINC-xx`), permissão, pagamento, dado pessoal, migration ou integração externa. O agente apresenta o plano (arquivos que vai tocar, abordagem, riscos) e **espera aprovação antes de editar**. Refazer trabalho errado é o maior desperdício de contexto; o plano custa pouco perto disso.
- **Plano `não`** para tarefa delimitada num módulo, sem regra crítica, com padrão existente a copiar.
- **Esforço `leve`** só para tarefa mecânica e verificável por teste (copiar um padrão estabelecido, ajuste de campo). **`pesado`** para decisão que o Blueprint não resolve, tarefa que cruza módulos ou tarefa com princípio inviolável. `normal` é o padrão. O esforço é recomendação para a pessoa ajustar `/effort` e `/model` antes da sessão; o agente não troca o próprio modelo.
- **Nunca `leve` nem `plano não` numa tarefa que cita `PRINC-xx`.** `handoff_check.py` avisa.

## Tamanho certo de uma tarefa

Uma tarefa boa é implementável e verificável isoladamente — dá pra saber que funcionou sem depender de nenhuma outra tarefa ainda não feita. Compare:

- Grande demais: "Implementar autenticação de usuários" — esconde várias tarefas dentro (cadastro, login, recuperação de senha, sessão), e não dá pra dizer objetivamente quando "está pronta".
- No tamanho certo: "Criar endpoint de cadastro que valida formato de e-mail e recusa e-mail duplicado" — implementável de uma vez, e o critério de pronto é óbvio: cadastra com e-mail válido e único, recusa o resto.

Há um segundo critério, específico de implementação por IA: a tarefa deve caber numa sessão **sem precisar compactar** — em regra, mexe em um módulo e em poucos arquivos. Se o `Contexto:` fica longo, ou a lista de onde tocar atravessa vários módulos, a tarefa é grande: divida por módulo, deixando o contrato entre eles (interface, tipo, endpoint) como a primeira tarefa.

Se, ao escrever o critério de pronto de uma tarefa, você perceber que só dá pra testar depois que 2-3 outras tarefas também existirem, ela é grande demais — quebre antes de listar, não depois.

## Inserir tarefa num backlog existente

Tarefa nova recebe o próximo `TASK-xxx` livre e é posicionada na onda correta do documento — **nunca renumere as existentes para manter a sequência visual**. É tentador achar que a numeração deve refletir a ordem de execução, mas ela não precisa: a ordem vem da posição no documento e da onda, e o ID serve só para referenciar. Renumerar quebra toda referência cruzada que aponta para os números antigos, inclusive em outros documentos (Development Plan, User Stories) que a renumeração não alcança — e o erro é silencioso, porque os números continuam existindo, só apontando para a tarefa errada.

## O backlog é atualizado durante a implementação

A caixa `[ ]` de cada tarefa é o registro de status do projeto: a rotina de fim de tarefa do `CLAUDE.md` manda marcá-la como `[x]` assim que a tarefa passa na verificação. Por isso este documento, diferente dos demais, continua mudando depois do handoff — e é ele, não o `STATE.md`, que vale quando os dois divergem.

Bug encontrado na implementação não vira tarefa nova aqui por padrão: segue o protocolo de bug do `CLAUDE.md`. Só entra no backlog se a correção for grande o bastante para ser uma tarefa.

## Regras específicas
- Uma tarefa deve ser implementável sem que quem a pega precise voltar ao Blueprint para entender o que fazer — se a descrição não é suficiente para isso, é sinal de que a tarefa está grande demais ou a informação de origem ainda é insuficiente.
- **`Contexto:` só com o que existe.** Cite ID e documento (`BR-04` em `BUSINESS-RULES.md`); cite pasta ou arquivo só se a estrutura já foi decidida (Módulos e Fronteiras da arquitetura, estrutura do runbook). Caminho inventado manda o agente procurar o que não existe. Sem a estrutura, escreva o módulo ou componente e deixe o caminho para quando existir.
- **Backlog grande pode ser dividido em partes** (`BACKLOG-<ONDA>.md`) quando passar de ~400 linhas; o `BACKLOG.md` principal vira o índice das ondas e o `STATE.md` aponta a onda corrente.
- Mantenha a rastreabilidade até a origem (`US-xxx` ou `FUN-xx`) em toda tarefa — é o que permite, mais tarde, achar todas as tarefas afetadas quando uma decisão de negócio mudar.
- Ordene pela sequência do Plano de Desenvolvimento quando ele existir; sem ele, ordene pela dependência lógica mais evidente e diga que essa ordenação é provisória.
