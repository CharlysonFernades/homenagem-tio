# Registro de entrega e testes — Etapa 01: Fundação

## Identificação

- Projeto: Homenagem Memorial (`CharlysonFernades/homenagem-tio`)
- Etapa: 01 — Fundação
- Branch autorizada: `feat/base-fundacao`
- Base remota: `main` — commit `ec770054c1818035d3c41d7805a515fb19a72110`
- Manuais de referência: Manual Mestre de Criação v1.0 e Manual Mestre de Auditoria v1.0, ambos de 21/12/2026
- Escopo: fundação visual, arquitetura inicial, responsividade e documentação

## Escopo efetivamente incluído

- Documento HTML semântico em português brasileiro (`lang="pt-BR"`).
- Prévia da identidade Night em formato de guia visual, e não como cena narrativa.
- Estudo abstrato de iluminação feito em CSS, sem imagens externas.
- Amostras da paleta construídas a partir de dados separados em `js/content.js`.
- Hierarquia tipográfica com fontes de sistema, superfícies, bordas e amostras de foco.
- Layout responsivo para celular retrato/paisagem e notebook.
- README, changelog e guia de edição.
- Diretórios reservados para assets que serão fornecidos e aprovados pelo responsável.

## Itens deliberadamente não implementados

Abertura, túnel, galeria, navegação de memórias, player, elemento de áudio, caixa, envelope, carta, encerramento, assets pessoais, GitHub Actions e dependências de CI. A arquitetura do mecanismo de áudio compartilhado será planejada na Etapa 02, preservando um único elemento HTML `<audio>` quando implementada. A interface completa do player permanece reservada à Etapa 05.

## Resultado dos testes executados

Ambiente de navegador: Chromium 144.0.7559.96, controlado por Playwright 1.57.0; Node.js v22.16.0; Linux x86_64. A navegação do navegador para URLs locais foi bloqueada pela política do ambiente. Para não deixar a inspeção visual sem evidência, o HTML, o CSS e a lógica JavaScript foram carregados em um documento inline do Playwright; o módulo de dados `content.js` foi convertido em objeto inline equivalente para a execução isolada. Os arquivos originais também foram verificados separadamente com Node.js. Nenhum recurso externo foi solicitado.

| Verificação | Procedimento | Resultado observado |
|---|---|---|
| HTML semântico e idioma | Inspeção no DOM do Chromium | Aprovado — título presente e `lang="pt-BR"` |
| Sintaxe JavaScript | `node --check js/content.js` e `node --check js/app.js` | Aprovado — ambos sem erro |
| Módulo de conteúdo | Importação de `content.js` no Node.js | Aprovado — seis tokens carregados |
| Integridade dos arquivos e referências | Verificação dos arquivos esperados, caminhos CSS/JS e âncoras | Aprovado — 14 arquivos/itens versionados na entrega e referências esperadas presentes |
| Diff | `git diff --check` e `git diff --cached --check` no workspace de validação | Aprovado — nenhuma ocorrência de whitespace inválido, incluindo o diff entre a árvore-base verificada (`3c26fc4dee8a6f7a1fd9023cbf3c43942f74fbd4`) e o HEAD local |
| Console do navegador | Console e `pageerror` durante renderização inline Playwright | Aprovado — zero erros de console e zero exceções de página |
| Celular retrato | Viewport 390 × 844 px | Aprovado — sem overflow horizontal; layout em coluna; 6 amostras de cor |
| Celular retrato estreito | Viewport 320 × 740 px | Aprovado — sem overflow horizontal; conteúdo e navegação permanecem dentro da largura |
| Celular paisagem | Viewport 844 × 390 px | Aprovado — sem overflow horizontal; layout em linha; 6 amostras de cor |
| Celular paisagem compacto | Viewport 667 × 375 px | Aprovado — sem overflow horizontal; navegação e composição em linha |
| Notebook | Viewport 1366 × 768 px | Aprovado — sem overflow horizontal; composição em duas colunas |
| Redimensionamento | Sequência 1366 × 768 → 390 × 844 → 844 × 390 → 1280 × 800 px | Aprovado — orientação/layout adaptados, sem overflow horizontal |
| Contraste das principais cores de texto | Cálculo WCAG de pares de texto e fundo sólido | Aprovado para os pares medidos — menor razão verificada: 4,84:1 (`#718097` sobre `#080D1A`); texto principal `#F4F6FA` sobre `#080D1A`: 17,92:1 |
| Foco e teclado | Primeiro `Tab` após carregamento | Aprovado — link “Pular para o conteúdo” recebe foco, com contorno sólido de 2 px |
| Movimento reduzido | Emulação `prefers-reduced-motion: reduce` | Aprovado — preferência detectada e rolagem suave desativada |
| Escopo | Inspeção do DOM | Aprovado — nenhum elemento `<audio>` ou estrutura de cenas futuras na Etapa 01 |

### Evidências visuais

As capturas completas foram geradas nas dimensões CSS indicadas:

- `portrait.png` — 390 × 844 px, celular em retrato.
- `landscape.png` — 844 × 390 px, celular em paisagem.
- `notebook.png` — 1366 × 768 px, notebook.
- `small_portrait.png` — 320 × 740 px, celular retrato estreito.
- `compact_landscape.png` — 667 × 375 px, celular paisagem compacto.

As imagens são capturas de página completa; por isso, a altura final é maior que a altura do viewport e representa a rolagem vertical normal do guia visual.

### Observação sobre `git diff --check`

O comando foi executado em um workspace Git temporário contendo o conjunto de arquivos preparado para a entrega; o diff staged também foi verificado. O repositório remoto não recebeu commits nem push. A branch remota autorizada foi criada e permanece apontando para o commit-base, aguardando uma operação local de commit/push em um clone autenticado. Não foi feito push por respeitar o limite expresso desta autorização.

## Ambiente e limitações de validação

- O servidor HTTP simples respondeu `200 OK` ao `curl` local. A navegação de Chromium para `localhost` e `file://` foi bloqueada pelo ambiente, então o console e as capturas foram coletados via Playwright `page.set_content`, com os recursos locais incorporados ao documento de teste.
- A execução de módulos ES externos pelo navegador não foi validada via URL local; sintaxe dos arquivos, importação dos dados no Node.js e execução da lógica de montagem no contexto Chromium foram verificadas separadamente.
- A prévia representa a direção visual Night aprovada expressamente pelo responsável, incluindo paleta, tipografia, iluminação, contrastes e composição. Essa identidade deve ser preservada; mudanças futuras dependem de autorização expressa.
- Não há teste funcional de áudio ou das futuras transições porque esses componentes não pertencem à Etapa 01.
- A validação visual automatizada por CI não está configurada; GitHub Actions aguarda decisão específica.
- A inspeção do Chromium foi realizada com Playwright `page.set_content`, porque a navegação do navegador para `localhost`/`file://` foi bloqueada neste ambiente. O servidor estático e os módulos ES não foram validados conjuntamente no Chromium por URL local.
- A auditoria independente ainda não foi realizada.

## Limitações conhecidas

- A página é um guia de identidade, não uma cena da narrativa memorial.
- Os diretórios de assets estão vazios, exceto pelos arquivos `.gitkeep`.
- Não há hospedagem, domínio, frameworks, dependências externas ou automação de CI.

## Histórico Git e autorização

- Repositório privado: `CharlysonFernades/homenagem-tio`.
- Branch local de trabalho: `feat/base-fundacao`.
- Base remota autorizada: `main` — `ec770054c1818035d3c41d7805a515fb19a72110`.
- A branch remota `feat/base-fundacao` foi criada a partir desse mesmo commit.
- O primeiro commit local da Etapa 01 registra `ec770054c1818035d3c41d7805a515fb19a72110` como seu pai no próprio objeto Git.
- Como o objeto-base não está presente no workspace e o transporte Git direto está indisponível, a cópia local é deliberadamente shallow nesse primeiro commit. O arquivo `.git/shallow` marca esse limite; o histórico completo da `main` não foi copiado para esta pasta de trabalho.
- A árvore do commit-base remoto foi conferida pela API do GitHub. O README inicial e a árvore-base correspondem ao estado inicial inspecionado.
- A limitação shallow está registrada para evitar que esta cópia seja confundida com um clone completo. Antes de qualquer futura operação de push, deve-se obter o objeto-base e completar/validar o histórico por `git fetch` em ambiente com transporte Git disponível. Nenhum push está autorizado nesta entrega.
- A `main` remota permanece inalterada. A branch remota `feat/base-fundacao` também permanece apontando para `ec770054c1818035d3c41d7805a515fb19a72110`.
- Nenhum push foi realizado, nenhum PR foi aberto e nenhum merge foi feito.
- Os commits locais e seus SHAs estão registrados no manifesto de entrega e no histórico Git desta branch.
