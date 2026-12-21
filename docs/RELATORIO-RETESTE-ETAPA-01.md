# Relatório de correções e reteste — Etapa 01

## Identificação

- Projeto: Homenagem Memorial (`CharlysonFernades/homenagem-tio`).
- Etapa: 01 — Fundação.
- Branch local: `feat/base-fundacao`.
- Escopo desta rodada: correções técnicas pós-auditoria, sem alteração da identidade visual Night aprovada.
- Ambiente usado: Linux x86_64; Node.js 22.16.0; Python 3.13.5; Playwright Python 1.57.0; Chromium 144.0.7559.96; Pillow 12.3.0; WeasyPrint 68.0.
- Data da execução: 21/12/2026.

## Disponibilidade do relatório independente

O arquivo integral do parecer independente mencionado na autorização não estava presente entre os arquivos acessíveis neste workspace/conversa. Este reteste segue os IDs e as descrições de apontamentos transcritos na autorização do responsável: AUD-ET01-002, AUD-ET01-003, AUD-ET01-004 e AUD-ET01-005, além dos testes de teclado e contraste. Não foram presumidos achados adicionais. Caso o relatório integral contenha outros apontamentos, eles deverão ser avaliados separadamente.

## Correções realizadas

1. `main#conteudo` recebeu `tabindex="-1"`, permitindo que o skip link transfira o foco programático para o conteúdo principal sem alterar a identidade visual.
2. Foi criado `scripts/test_http_playwright.py`, que utiliza URL HTTP real, arquivos originais e módulos ES externos. Inclui integração, responsividade, teclado e teste de edição/restauração de `js/content.js`.
3. Foi criado `scripts/test_inline_complement.py`, identificado explicitamente como teste complementar `page.set_content`; não é tratado como prova HTTP.
4. Foi criado `scripts/test_weasyprint_static.py`, com resultado classificado separadamente como renderização estática sem JavaScript.
5. Foram adicionados `requirements-test.txt` e `requirements-weasyprint.txt`, restritos ao ambiente de desenvolvimento/teste.
6. Foi atualizado o README com a árvore documental completa, os scripts e os comandos reproduzíveis.
7. Foi criado este relatório e atualizado o manifesto de entrega.
8. Foi criado `.gitignore` para evitar a inclusão acidental de resultados e ambientes de teste locais.

A paleta, tipografia, CSS de identidade e composição Night não foram modificados.

## Arquivos alterados nesta rodada

- `.gitignore` — novo.
- `index.html` — `tabindex="-1"` no elemento `main#conteudo`.
- `README.md` — árvore atualizada e instruções dos testes.
- `CHANGELOG.md` — registro da rodada de correções.
- `requirements-test.txt` — novas dependências exclusivas de teste.
- `requirements-weasyprint.txt` — dependência opcional de renderização estática.
- `scripts/test_http_playwright.py` — novo teste de integração HTTP real e edição/restauração de token.
- `scripts/test_inline_complement.py` — novo complemento estático de teclado/contraste.
- `scripts/test_weasyprint_static.py` — novo renderizador estático separado.
- `docs/ENTREGA-AUDITORIA-ETAPA-01.md` — manifesto atualizado.
- `docs/RELATORIO-RETESTE-ETAPA-01.md` — este relatório.

`css/style.css`, `js/app.js` e `js/content.js` permaneceram sem alterações nesta rodada.

## Resultados por método — não misturar evidências

### A. Servidor HTTP simples e cliente HTTP (curl)

Comando executado na raiz do projeto:

```bash
python3 -m http.server 8000
```

Respostas obtidas no servidor local por `curl`:

| Recurso | HTTP |
|---|---:|
| `/` (`index.html`) | 200 |
| `/css/style.css` | 200 |
| `/js/app.js` | 200 |
| `/js/content.js` | 200 |

Esses resultados comprovam que o servidor disponibilizou os arquivos estáticos ao cliente HTTP `curl`. Não comprovam que Chromium executou os módulos.

### B. Playwright com URL HTTP real — resultado bloqueado no ambiente

Comando tentado:

```bash
python3 scripts/test_http_playwright.py --browser-executable /usr/bin/chromium
```

Versões: Playwright Python 1.57.0; Chromium 144.0.7559.96.

O servidor respondeu por `curl`, mas o navegador Chromium foi impedido pela política do ambiente ao navegar para `http://localhost:8000/`:

```text
Page.goto: net::ERR_BLOCKED_BY_ADMINISTRATOR at http://localhost:8000/
```

Resultado registrado em `test-results/http/http-playwright-results.json`:

- `status`: `blocked_or_unavailable`.
- `checks`: vazio, porque a navegação foi bloqueada antes de carregar o documento.
- Não houve resposta HTTP observada pelo navegador.
- Não há captura de execução Chromium por URL HTTP nesta rodada.
- A edição temporária do token não foi iniciada; nenhum arquivo de conteúdo foi alterado pelo teste.

**AUD-ET01-002 permanece pendente de comprovação no Chromium via HTTP.** O script completo foi preparado para execução em ambiente autorizado que permita ao Chromium acessar `localhost`; não se substituiu a prova por `page.set_content`.

### C. Playwright `page.set_content` — complemento estático

Comando executado:

```bash
python3 scripts/test_inline_complement.py --browser-executable /usr/bin/chromium
```

Resultado: aprovado como complemento estático, usando o HTML original e o CSS original. O script insere no DOM amostras construídas a partir dos seis tokens lidos do `js/content.js` pelo Node. Este procedimento não carrega `js/app.js` nem `js/content.js` pelo navegador e não comprova integração HTTP.

#### Teclado e âncoras

- 5 links encontrados; todos possuem destino interno existente.
- `Tab`: skip link → marca → Paleta → Tipografia → Atmosfera.
- `Shift+Tab`, a partir de Atmosfera: Tipografia → Paleta → marca → skip link.
- Foco visível verificado por `outline` de pelo menos 2 px.
- `Enter` no skip link: hash `#conteudo` e foco transferido para `main#conteudo`.
- `Enter` nos links: `#topo`, `#paleta`, `#tipografia` e `#atmosfera` ativaram os destinos correspondentes.
- Resultado detalhado: `test-results/inline-complement/inline-complement-results.json`.
- Matriz tabular: `test-results/inline-complement/contrast-matrix.csv` (65 contextos textuais + skip link).
- Captura de estado de foco: `test-results/inline-complement/keyboard-focus-inline-complement.png`.

A execução por URL HTTP de teclado está implementada no script principal, mas permanece pendente pelo bloqueio de navegação local deste ambiente.

#### Matriz de contraste

A matriz inclui 65 amostras de elementos textuais encontrados na fundação. Foi usado o CSS original em Chromium; os textos foram temporariamente ocultados durante a captura para amostrar a superfície renderizada na caixa de cada elemento. Para cada caixa foi selecionado o pixel de maior luminância, de forma conservadora. O relatório JSON contém seletor, texto, cor de primeiro plano, amostra de fundo, razão e tamanho/peso tipográfico.

| Par de texto / contexto | Razão mínima observada |
|---|---:|
| `.type-meta` sobre superfície do painel tipográfico | 4,55:1 |
| `.hero-index span` sobre fundo do hero | 4,69:1 |
| `.section-footnote` sobre o fundo da seção | 4,93:1 |
| `.closing-code` sobre o fundo de encerramento | 4,96:1 |
| `.closing-strip p span` sobre o fundo do encerramento | 5,17:1 |
| `.site-footer span` sobre o fundo do rodapé | 5,36:1 |
| `.light-caption` sobre o estudo de luz | 5,57:1 |
| `.brand-name span` sobre o cabeçalho | 5,75:1 |

- Amostras avaliadas: 65.
- Amostras abaixo de 4,5:1: 0.
- Menor razão em texto normal: 4,55:1.
- Skip link `#050609` sobre `#F4F6FA`: 18,73:1.
- Resultado detalhado: `test-results/inline-complement/inline-complement-results.json`.

Esta é uma medição por captura/renderização no Chromium com `page.set_content`, não uma medição com colorímetro, dispositivo físico, brilho ambiente ou em todos os estados possíveis da luz. Não se declara validação física.

### D. WeasyPrint — renderização estática

Comando executado:

```bash
python3 scripts/test_weasyprint_static.py
```

Versão: WeasyPrint 68.0.

Arquivos produzidos:

- `test-results/weasyprint-static/foundation-static-weasyprint.pdf`.
- `test-results/weasyprint-static/foundation-static-weasyprint.png`.
- `test-results/weasyprint-static/weasyprint-results.json`.

O renderer não executa JavaScript, não carrega módulos ES e não produz as seis amostras dinâmicas de cor. O PDF produzido tem duas páginas; o PNG gerado pelo `pdftoppm -singlefile` representa somente a primeira página. O PDF/PNG é apenas uma referência estática. O conversor PDF→PNG emitiu mensagens repetidas `Syntax Error: Embedded font file may be invalid`, embora tenha produzido os arquivos. Esse resultado não é usado como evidência de funcionamento ou de integração HTTP.

## Teste de edição de tokens — preparado, não executado por HTTP

`test_http_playwright.py` implementa o procedimento completo:

1. Salva os bytes originais de `js/content.js` em um backup temporário dentro de `test-results/http/`.
2. Substitui apenas o primeiro `hex: "#080D1A"` por `hex: "#123456"`.
3. Abre novo contexto Chromium via URL HTTP para evitar cache de módulo entre carregamentos.
4. Confere o texto `#123456` e a cor calculada do swatch (`rgb(18, 52, 86)`).
5. Restaura os bytes originais em `finally`, mesmo que o teste falhe.
6. Abre outro contexto e verifica o valor original `#080D1A` na interface.
7. Compara o SHA-256 de `js/app.js` antes/depois para provar que a lógica não foi modificada.

O procedimento não foi executado neste ambiente porque a navegação Chromium→localhost foi bloqueada no passo inicial. Portanto, **não é declarado aprovado**. A cópia de trabalho foi conferida e `js/content.js` permanece byte a byte igual ao estado de entrada desta rodada.

## Como reproduzir no computador do responsável

1. Extraia/abra o projeto e entre na raiz `homenagem-tio/`.
2. Crie o ambiente de testes e instale as dependências:

```bash
python3 -m venv .venv-test
source .venv-test/bin/activate
python3 -m pip install -r requirements-test.txt
python3 -m playwright install chromium
```

3. No Terminal 1, inicie o servidor:

```bash
python3 -m http.server 8000
```

4. No Terminal 2, execute:

```bash
python3 scripts/test_http_playwright.py
```

5. O resultado esperado de uma execução autorizada é `status: "passed"` em `test-results/http/http-playwright-results.json`, com respostas 200 de index/CSS/app/content, seis tokens, verificação completa de teclado, cinco viewports, capturas reais e resultado do token temporário/restauração. Qualquer bloqueio deve permanecer registrado como bloqueio, não como aprovação.

## Git e histórico

- Branch de trabalho: `feat/base-fundacao`.
- Base histórica: SHA `ec770054c1818035d3c41d7805a515fb19a72110`.
- Esta rodada acrescenta commits locais na branch existente.
- O limite shallow da cópia recebida permanece deliberadamente inalterado.
- Não foi executado fetch, push, PR, merge ou alteração remota.
- A `main` e a branch remota devem ser verificadas novamente somente mediante autorização específica futura.

## Pendências após esta rodada

1. Executar `scripts/test_http_playwright.py` em ambiente no qual Chromium tenha acesso HTTP a `localhost`.
2. Com isso, obter evidência real da execução dos dois módulos ES externos e gerar capturas via URL HTTP.
3. Repetir a edição/restauração do token via HTTP.
4. Reavaliar AUD-ET01-002 com as evidências novas.
5. AUD-ET01-003 permanece pendente, conforme decisão do responsável; não tentar completar o histórico shallow nem alterar referências remotas nesta rodada.
6. A auditoria independente deverá emitir novo parecer; a Etapa 01 não está aprovada por este relatório.

## Fora de escopo e integridade

- Identidade Night aprovada não foi modificada.
- Não foram adicionadas fotos, músicas, lembranças, nomes ou textos pessoais.
- Nenhuma funcionalidade das Etapas 02–07 foi implementada.
- Nenhum player, elemento `<audio>`, workflow GitHub Actions ou dependência de execução do site foi adicionado.
- Nenhum push, PR, merge ou alteração remota foi realizado.
