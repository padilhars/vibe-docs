# SKILLS-RECOMENDADAS.md — Skills que podem ajudar na implementação

## Propósito
Indicar um conjunto pequeno de skills de uso livre e gratuito que ajudariam a implementar **este** projeto — por causa da stack escolhida, do tipo de interface, das integrações — e deixar pronto o pedido de instalação para o usuário aprovar.

É um documento opcional. Só vale gerar depois que a Arquitetura existe, porque a recomendação depende da stack.

## O que este documento não é

Não é um catálogo. Catálogos comunitários listam dezenas de milhares de skills de qualidade muito desigual; copiar uma lista longa transfere ao usuário o trabalho de triagem, que é justamente o que ele pediu para não fazer. O valor está em poucas indicações, cada uma com o motivo de servir a este projeto.

## Pesquise agora, nunca de memória

Skills, repositórios e comandos de instalação mudam rápido, e uma skill lembrada de memória pode ter sido renomeada, abandonada ou nunca ter existido com aquele nome. Recomendar de memória é a forma mais provável de este documento mandar instalar algo que não existe.

- **Com busca disponível**: pesquise, abra a página de cada candidata e confirme que existe, o que faz e como se instala. Registre a data da verificação.
- **Sem busca disponível**: não gere o documento. Diga ao usuário que a recomendação exige pesquisa e ofereça gerar quando houver busca, ou a partir de links que ele trouxer.

## Onde procurar, nesta ordem

1. **Fontes oficiais da Anthropic** — o repositório oficial de skills e o marketplace oficial de plugins do Claude Code. Confirme os nomes atuais na documentação antes de citar.
2. **Projetos de código aberto estabelecidos** — repositório público, licença declarada, manutenção recente, uso amplo.
3. **Catálogos comunitários** — só como forma de achar candidatas; a avaliação é feita na página do repositório de origem, não no catálogo.

## Camada de contexto: candidatas fixas

Todo projeto gerado por esta skill tem a mesma dor de crescimento — o contexto do agente enche de código, documentos e histórico — e a base contra isso já existe sem ferramenta alguma (ver `context-architecture.md`). Algumas ferramentas externas aceleram essa base. Por isso estas candidatas são **sempre avaliadas** em todo projeto, nesta ordem. "Avaliada" não quer dizer "recomendada": cada uma passa pelos critérios abaixo e entra em "Recomendadas" ou em "Avaliadas e não recomendadas", com o motivo.

O que se sabia em 2026-12-09, **para você confirmar na origem antes de escrever** (comando, licença e comportamento mudam; recopie o comando da origem):

| Candidata | O que faz | Quando faz sentido | Cuidados verificados |
|---|---|---|---|
| **Graphify** (`graphify`; pacote PyPI `graphifyy`) | Constrói um grafo de conhecimento do repositório (código e documentos) e o agente consulta o grafo em vez de varrer arquivos | Repositório com código suficiente para varrer custar caro — normalmente **depois da Onda 1**, não antes; antes disso o grafo seria só dos documentos | Código é analisado localmente; documentos, PDFs e imagens passam pelo modelo para extração. O instalador do Claude Code registra um hook e pode alterar o `CLAUDE.md`: confira o diff e rode `handoff_check.py` depois. Licença Apache-2.0/MIT na página. Números de ganho de tokens são do próprio projeto |
| **claude-mem** (plugin) | Captura o que acontece em cada sessão, comprime e injeta contexto relevante nas sessões seguintes | Projeto longo, com muitas sessões, em que o `LEARNINGS.md` (60 linhas) já não basta | Registra hooks em vários eventos e **injeta contexto no início de toda sessão** — gasta tokens para poupar tokens. A compressão usa um modelo (sessão do Claude Code, chave própria ou serviço hospedado); a página descreve etiqueta `<private>` para excluir trechos e sincronização opcional em nuvem. Licença Apache-2.0 na página. **Se o projeto tem dado pessoal ou sensível (seção 14) ou um princípio proibindo envio de dado a modelo externo, não recomende por padrão**: saída de ferramenta pode conter esse dado. Lista em "Avaliadas e não recomendadas" com o motivo |
| **Ponytail** (plugin; o usuário pode escrever "polytail") | Faz o agente escolher a menor mudança que atende ao pedido: reaproveitar o que o repositório e a linguagem já oferecem antes de escrever código novo | Qualquer projeto; reduz **código gerado** e saída, não o contexto carregado | Licença MIT na página. Ganho medido por teste independente da JetBrains: bem menor que o anunciado pelo projeto (cerca de 14% menos tokens de saída contra 45%) — não prometa o número alto. O modo mais agressivo contesta partes do pedido, o que briga com "não refatore o que a tarefa não pediu" e com os limites de escopo do `CLAUDE.md`: recomende o modo leve. Não aceitar patch que remova validação, tratamento de erro ou verificação no servidor |
| **Plugin de inteligência de código** (marketplace oficial; por linguagem) | Navegação por símbolo via servidor de linguagem: ir à definição e achar referências sem ler vários arquivos | Linguagem tipada com servidor de linguagem disponível (TypeScript, Python, Go, Rust...) | Oficial; precisa do binário do servidor de linguagem instalado na máquina de cada pessoa. Confirme o nome do plugin da stack na documentação atual |

Regras desta camada:

- **A base funciona sem elas.** Se a ferramenta mudar, sumir ou for recusada, nada do kit quebra. Diga isso ao usuário.
- **Duas fontes de verdade para a mesma coisa é bug.** Memória de ferramenta (claude-mem) nunca vence `STATE.md`, `LEARNINGS.md` nem os documentos; em conflito, os arquivos versionados mandam. Se a ferramenta for instalada, escreva essa precedência no documento.
- **Ferramenta que mexe no `CLAUDE.md` passa de novo pelo `handoff_check.py`** (tamanho, imports com `@`). O que ela escrever lá concorre com o limite de ~200 linhas.
- **O `CLAUDE.md` nunca manda instalar.** Depois que o usuário instalar, uma linha de uso por ferramenta entra na seção "Ferramentas de contexto instaladas" do `CLAUDE.md` (ver `claude-md.md`); gere essas linhas prontas no bloco "Depois de instalar" abaixo, para o usuário colar.
- Elas contam no limite de cinco. As quatro fixas já ocupam quase tudo; sobra espaço para uma skill específica da stack só se justificar o lugar.

## Critérios para entrar na lista

Uma skill entra se **todas** as condições valem:

- É gratuita e tem licença que permite o uso (anote qual).
- Você abriu a origem e confirmou o que ela faz.
- Ela resolve uma necessidade concreta deste projeto, que você consegue nomear (a stack, um tipo de tarefa do backlog, uma integração).
- Você sabe dizer o que ela acessa ou executa.

Uma skill fica de fora se pede acesso amplo sem necessidade aparente, se a origem não é clara, ou se você não conseguiu confirmar o comando de instalação.

No máximo cinco, contando as da camada de contexto. Se só duas passarem nos critérios, o documento tem duas.

## Segurança: o que dizer ao usuário

Uma skill de terceiro é instrução e, às vezes, código que roda com as permissões do agente. Uma skill pode conceder a si mesma acesso a ferramentas, então vale ler o arquivo `SKILL.md` e os scripts antes de instalar — principalmente os que executam comandos. Escreva isso no documento em uma frase, sem alarmismo, e nunca apresente uma skill de terceiro como auditada por você: você leu a descrição, não fez auditoria.

## Conflito com o contrato do projeto

Algumas skills trazem método próprio de trabalho — como planejar, como testar, quando fazer commit. Isso pode colidir com as rotinas do `CLAUDE.md` deste projeto (fim de tarefa, protocolo de bug, Definition of Done). Para cada skill desse tipo, diga onde há sobreposição e qual das duas o usuário deveria deixar mandar. Duas instruções conflitantes sobre o mesmo momento produzem um agente que segue ora uma, ora outra.

## Estrutura obrigatória

```markdown
# Skills recomendadas — [Nome do Projeto]

Verificado em [data]. Nenhuma destas é instalada automaticamente: instale só as que você aprovar. Skills de terceiros rodam com as permissões do agente — vale ler o SKILL.md e os scripts de cada uma antes.

## Recomendadas

### [Nome da skill]
- **O que faz:** [uma frase]
- **Por que ajuda neste projeto:** [a necessidade concreta — stack, onda do backlog, integração]
- **Origem:** [link do repositório ou do marketplace] · **Licença:** [qual]
- **O que acessa ou executa:** [ferramentas, comandos, rede — o que você verificou]
- **Sobreposição com o CLAUDE.md:** [nenhuma | onde, e qual deve mandar]
- **Instalação:** `[comando exato, como consta na origem]`

## Avaliadas e não recomendadas
[opcional: candidatas que pareciam servir e por que ficaram de fora — evita que sejam reavaliadas]

## Pedido de instalação

Depois de escolher, cole no Claude Code, mantendo só as que aprovou:

> Instale as skills abaixo, uma por vez. Antes de cada uma, mostre o que será instalado e de onde, e espere minha confirmação. Depois de instalar, confirme que foi carregada.
> - [nome] — `[comando]`

## Depois de instalar

Cole no `CLAUDE.md`, na seção "Ferramentas de contexto instaladas", só as linhas das ferramentas que você instalou. Depois rode `scripts/handoff_check.py` e `scripts/context_budget.py` para conferir que o `CLAUDE.md` continua enxuto.

- [nome] — [uma linha imperativa de uso, ex.: "Para perguntas de estrutura do código, consulte o grafo antes de varrer arquivos."]
```

## Onde isto aparece nos outros documentos

- No `SETUP-RUNBOOK.md`, como passo **opcional** depois da instalação do ambiente, apontando para este arquivo.
- No `CLAUDE.md`, como uma linha da documentação de referência, com a instrução de instalar só o que o usuário aprovar. O `CLAUDE.md` nunca manda instalar.

## Regras específicas

- **Nunca instale nada ao gerar este documento.** Ele recomenda; quem decide é o usuário. Ter ferramentas "fixas" nesta skill não dispensa a aprovação de cada uma: elas rodam com as permissões do agente, e algumas registram hooks.
- **Copie o comando de instalação da origem, exatamente.** Não reconstrua de memória nem por analogia com outra skill.
- **Este documento não tem IDs do Blueprint a cobrir** e não entra na verificação de cobertura. Leva o frontmatter padrão, com a versão do Blueprint contra a qual a stack foi lida.
- **Envelhece rápido.** Se o projeto for retomado meses depois, reverifique antes de confiar — a data no topo existe para isso.
