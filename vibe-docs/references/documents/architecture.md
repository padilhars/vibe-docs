# Software Architecture / Technical Specification

## Propósito
Descrever como o sistema será construído a partir dos requisitos e do domínio já definidos — a primeira vez, no pipeline, que decisões de tecnologia entram em jogo.

## Insumos necessários do Blueprint
Funcionalidades, entidades, fluxos, requisitos técnicos iniciais já declarados (seção 13), riscos (seção 14, especialmente qualquer nota sobre dado sensível — isso normalmente vira requisito de arquitetura).

## Estrutura obrigatória

```markdown
# Arquitetura — [Nome do Projeto]

## Visão Arquitetural
[resumo de alto nível — estilo de arquitetura, principais componentes]

## Componentes e Responsabilidades
[cada componente/serviço e o que ele faz]

## Comunicação entre Componentes
[como os componentes conversam entre si]

## Fluxos de Dados
[como a informação se move pelo sistema nos fluxos principais — remeta aos fluxos do Blueprint]

## Persistência
[o que precisa ser armazenado e onde — nível conceitual; detalhe fica em `data-model.md`]

## Autenticação e Autorização
[como o sistema identifica quem é quem e aplica as permissões da seção 12 do Blueprint]

## Integrações Externas
[remeta a `integration-spec.md` se houver mais de uma integração relevante]

## Processamento Assíncrono / Eventos
[se aplicável — o que dispara o quê]

## Observabilidade
[o que precisa ser logado/monitorado, no nível que já for possível definir]

## Módulos e Fronteiras
[a divisão do sistema em módulos que uma pessoa — ou um agente de IA — consegue entender e alterar lendo uma pasta só. Tabela:]

| Módulo | Responsabilidade (uma frase) | Pasta | Interface pública | Depende de | Origem (FUN / ENT / BR) |
|---|---|---|---|---|---|

[+ as regras de fronteira: dependência entre módulos só pela interface pública, sem ciclos, e o limite de tamanho de arquivo decidido na seção 21 do Blueprint]

## Decisões Arquiteturais
[cada decisão relevante, com alternativas consideradas quando fizer sentido]

## Requisitos Não-Funcionais Relevantes
[remeta a `nfr.md` para o detalhamento completo]
```

## Regras específicas
- Não escolha tecnologia arbitrariamente. Quando uma tecnologia específica for necessária e o Blueprint não tiver essa decisão registrada, apresente 2-3 alternativas com trade-offs e marque como pendência de decisão — a menos que o Blueprint já tenha uma preferência declarada (seção 13), caso em que essa é a decisão a seguir.
- "Decisões Arquiteturais" deve registrar o porquê, não só o quê — isso é o que evita a mesma discussão se repetir quando o projeto crescer.
- **"Módulos e Fronteiras" é a seção de que o contexto sob demanda depende**: o `CONTEXT-MAP.md`, as regras por caminho (`.claude/rules/`) e o campo `Contexto:` das tarefas saem dela (ver `context-architecture.md`). Sem módulos com fronteira, o agente precisa varrer o código para saber onde mexer.
- Quando o Blueprint não declarar preferência de organização, apresente como alternativa, com trade-offs, **módulos por domínio** (cada um com sua pasta e interface pública; a tarefa típica toca uma pasta) contra **camadas técnicas** (controllers, serviços, repositórios; a tarefa típica atravessa todas). Não decida pelo usuário, mas explique o efeito no custo de contexto: em camadas, uma mudança pequena espalha leitura por várias pastas.
- A coluna "Pasta" precisa bater com a estrutura de pastas do `SETUP-RUNBOOK.md`; divergência é inconsistência a sinalizar. Se a estrutura ainda não foi decidida, deixe `PENDENTE` — nunca invente caminho.
- Se o usuário pedir "especificação técnica" em vez de "arquitetura", use a mesma estrutura — são o mesmo documento neste processo, só com nomes diferentes pelo mesmo conteúdo.
