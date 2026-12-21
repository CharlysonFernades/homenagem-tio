# Homenagem-Tio

Experiência memorial web em HTML, CSS e JavaScript puro. A narrativa conduz a pessoa pela abertura, túnel de luz, fotografias, caixa, envelope, carta e encerramento. A identidade Night aprovada na Etapa 01 permanece a referência visual principal; o acabamento Vintage é localizado na caixa, no envelope e na carta.

O projeto está em desenvolvimento. Os textos pessoais, fotografias, músicas, capas e carta que ainda não foram fornecidos aparecem como placeholders claramente identificados. Nenhum conteúdo pessoal foi inventado.

## Executar localmente

Requer Python 3 e um navegador moderno. Não há build, framework ou instalação de dependências para executar o site.

Na raiz do projeto:

```bash
python3 -m http.server 8000
```

Abra `http://localhost:8000/`. Não abra `index.html` por `file://`, porque os módulos JavaScript são módulos ES externos e precisam ser servidos por HTTP.

## Personalizar a homenagem

O arquivo central de conteúdo é [`js/content.js`](js/content.js). Para fazer alterações simples, edite somente os dados desse arquivo e coloque as mídias nas pastas correspondentes:

- Fotografias: `assets/photos/`
- Músicas: `assets/music/`
- Capas do player: `assets/covers/`

Passo inicial recomendado: faça uma cópia de `js/content.js`, altere um campo por vez, salve e atualize `http://localhost:8000/`. Não altere os módulos de lógica para trocar texto, foto, legenda, música ou carta.

Leia o [Guia de personalização](docs/GUIA-DE-EDICAO.md) antes de inserir os conteúdos pessoais. Ele mostra os campos reais, exemplos de sintaxe, como adicionar/remover/ordenar itens e como recuperar uma edição incorreta. O [Guia do player](docs/GUIA-DO-PLAYER.md) explica arquivos de áudio, capas e controles.

## Conteúdo pessoal pendente

Edite somente `js/content.js` para inserir conteúdo:

- `opening.message` e `opening.buttonLabel`: mensagem e rótulo definitivos da abertura.
- `memories`: array de fotografias, títulos, textos alternativos e legendas. A prévia contém quatro placeholders; a quantidade final ainda depende do responsável e não está fixa na lógica.
- `playlist`: array de duas faixas placeholder. Insira nomes, artistas, caminhos de áudio e capas fornecidos/aprovados.
- `letter.paragraphs`: parágrafos da carta final.
- `letter.endingDelayMs`: pausa temporária de demonstração, ainda não aprovada como valor definitivo.

Arquivos devem ser colocados em `assets/photos/`, `assets/music/` e `assets/covers/`. Os caminhos são relativos ao `index.html`. Consulte [`docs/GUIA-DE-EDICAO.md`](docs/GUIA-DE-EDICAO.md) e [`docs/GUIA-DO-PLAYER.md`](docs/GUIA-DO-PLAYER.md).

Não modifique a lógica JavaScript ou CSS para trocar conteúdo. Preserve a identidade Night sem alteração unilateral.

## Arquitetura

A aplicação usa módulos ES sem dependências de runtime:

- `js/app.js`: inicialização e composição.
- `js/content.js`: conteúdo configurável.
- `js/scenes.js`: estado e alternância das cenas.
- `js/opening.js`, `tunnel.js`, `memories.js`, `letter.js`: fluxo narrativo.
- `js/audio.js`: controlador da única instância HTML `<audio>`.
- `js/player.js`: mini-player, painel, playlist e controles.
- `js/motion.js`: tempos e `prefers-reduced-motion`.

Há exatamente uma tag `<audio id="shared-audio">` no documento. O mesmo elemento é utilizado desde a primeira interação válida da abertura até o encerramento; mudar de cena não o recria nem reinicia. O painel completo controla essa mesma instância.

Leia [`docs/ARQUITETURA.md`](docs/ARQUITETURA.md), [`docs/FLUXO-DA-EXPERIENCIA.md`](docs/FLUXO-DA-EXPERIENCIA.md) e [`docs/HISTORICO-IMPLEMENTACAO-LOCAL.md`](docs/HISTORICO-IMPLEMENTACAO-LOCAL.md) para detalhes de módulos, estados, transições, ciclo de áudio e commits.

## Estrutura de diretórios

```text
homenagem-tio/
├── index.html
├── README.md
├── CHANGELOG.md
├── .gitignore
├── requirements-test.txt
├── requirements-weasyprint.txt
├── css/
│   ├── style.css
│   ├── animations.css
│   ├── opening.css
│   ├── tunnel.css
│   ├── memories.css
│   ├── music-player.css
│   └── letter.css
├── js/
│   ├── app.js
│   ├── content.js
│   ├── motion.js
│   ├── scenes.js
│   ├── opening.js
│   ├── tunnel.js
│   ├── memories.js
│   ├── audio.js
│   ├── player.js
│   └── letter.js
├── assets/
│   ├── photos/
│   ├── music/
│   ├── covers/
│   ├── fonts/
│   └── decorations/
├── scripts/
│   ├── validate_project.py
│   ├── test_experience_playwright.py
│   ├── test_audio_controller.mjs
│   ├── test_http_playwright.py
│   ├── test_inline_complement.py
│   ├── test_weasyprint_static.py
│   ├── test_motion_refinement.py
│   └── render_scene_previews_static.py
├── docs/
│   ├── ARQUITETURA.md
│   ├── GUIA-DE-EDICAO.md
│   ├── FLUXO-DA-EXPERIENCIA.md
│   ├── GUIA-DO-PLAYER.md
│   ├── ETAPA-01-FUNDACAO.md
│   ├── ENTREGA-AUDITORIA-ETAPA-01.md
│   ├── RELATORIO-RETESTE-ETAPA-01.md
│   ├── REGISTRO-VALIDACAO-HTTP-ETAPA-01.md
│   ├── RELATORIO-EXECUCAO-EXPERIENCIA-COMPLETA.md
│   ├── REFINAMENTO-ANIMACOES.md
│   ├── HISTORICO-IMPLEMENTACAO-LOCAL.md
│   └── STATUS-PUBLICACAO-GITHUB.md
└── test-results/
    ├── experience/
    └── experience-preview/
```

Os resultados em `test-results/` são locais e estão ignorados pelo Git. Não são dependências de execução.

## Testes e validação

### 1. Validação estrutural e sintaxe (sem dependências externas)

```bash
python3 scripts/validate_project.py
node --check js/app.js
for file in js/*.js; do node --check "$file"; done
git diff --check
```

O script verifica estrutura HTML, unicidade do elemento de áudio, caminhos de CSS/JavaScript, grafo de imports, textos literais do túnel, documentação e ausência de workflow GitHub Actions. A ferramenta não executa o navegador.

### 2. Teste funcional completo por HTTP + Chromium (principal)

Prepare um ambiente isolado de desenvolvimento:

```bash
python3 -m venv .venv-test
source .venv-test/bin/activate
python3 -m pip install -r requirements-test.txt
python3 -m playwright install chromium
```

Execute:

```bash
python3 scripts/test_experience_playwright.py
```

O script inicia um servidor HTTP local em uma porta livre, abre a URL com Chromium, carrega o `index.html` e os módulos ES originais e percorre o fluxo inteiro. Não usa `page.set_content` e não converte módulos para inline. Também captura cenas desktop e viewports móveis, verifica o player, a existência do elemento de áudio único, navegação das memórias, swipe, caixa, envelope, rolagem da carta, encerramento, erros e requisições.

Alternativamente, para usar um servidor já iniciado:

```bash
python3 -m http.server 8000
```

Em outro terminal:

```bash
python3 scripts/test_experience_playwright.py --base-url http://127.0.0.1:8000/
```

Resultados JSON e capturas são gravados em `test-results/experience/` e `test-results/experience-preview/`.

**Limitação conhecida desta execução de desenvolvimento:** o Chromium fornecido ao ambiente de trabalho retorna `ERR_BLOCKED_BY_ADMINISTRATOR` ao navegar para endereços HTTP locais, mesmo com o servidor respondendo. O script identifica essa condição como `blocked_environment`; ela não é considerada aprovação nem defeito do site. Execute o teste no Linux Mint do responsável ou em outro ambiente autorizado que permita ao Chromium acessar loopback.

### 3. Testes unitários do controlador de áudio (sem arquivos de mídia)

```bash
node scripts/test_audio_controller.mjs
```

Utiliza um `HTMLAudioElement` simulado para verificar a solicitação inicial, escolha de faixa configurada, volume, seek, avanço/limite, parada e bloqueio de autoplay. É um teste unitário do controlador: não comprova decodificação de arquivos nem reprodução real do navegador.

### 4. Complemento estático de teclado e contraste

```bash
python3 scripts/test_inline_complement.py
```

Este complemento usa `page.set_content` com o HTML/CSS atual, sem executar os módulos ES e sem servidor HTTP. Confere o skip link, foco inicial, Tab/Shift+Tab, ativação nativa por Enter, destinos das âncoras e uma matriz estimada de contraste nas cenas. O relatório JSON e a matriz CSV ficam em `test-results/inline-complement/`. Não substitui o teste HTTP/Chromium.

### 5. Renderização estática WeasyPrint

```bash
python3 -m pip install -r requirements-weasyprint.txt
python3 scripts/test_weasyprint_static.py
```

WeasyPrint não executa JavaScript, áudio, animações ou módulos ES. O PDF/PNG é somente referência de layout estático.

### 6. Perfil complementar das animações (CSS isolado)

```bash
python3 scripts/test_motion_refinement.py
```

Este teste usa um fixture CSS via `page.set_content`, mede cadência de `requestAnimationFrame` por cena/viewport no Chromium headless e verifica durações/easing e movimento reduzido. Não executa `app.js` nem substitui a integração HTTP. Consulte [`docs/REFINAMENTO-ANIMACOES.md`](docs/REFINAMENTO-ANIMACOES.md) para resultados, interpretação e limitações.

### 7. Prévia estática das cenas

```bash
python3 scripts/render_scene_previews_static.py
```

Gera imagens estáticas de abertura, túnel, memórias, caixa, envelope, carta e encerramento nos formatos de tela previstos. O renderizador usa `page.set_content`, CSS incorporado e estados preparados para demonstrar composição. Não executa o `app.js`, não valida eventos, transições reais, HTTP ou áudio; seus PNGs são referências visuais, não capturas de uma sessão funcional ao vivo.


### Prévia visual das cenas

Os PNGs individuais por cena e viewport ficam em `test-results/experience-preview/static-layout/`. São estados de composição estática e não capturas de uma execução HTTP funcional.

## Ambiente de teste versus dependências do site

- Execução do site: Python 3 para servidor simples e navegador moderno. Não precisa instalar Playwright ou WeasyPrint.
- Testes: Python Playwright (versão fixada em `requirements-test.txt`) e Chromium instalado pelo Playwright; WeasyPrint 68.0 é opcional para renderização estática.
- Não foi adicionado framework, dependência de runtime ou GitHub Actions.

## Evidência HTTP da Etapa 01 fornecida pelo responsável

O arquivo `docs/REGISTRO-VALIDACAO-HTTP-ETAPA-01.md` registra o teste real da fundação executado pelo responsável em 21/12/2026 no Linux Mint, com Playwright 1.57.0 e Chromium 143.0.7499.4. A origem é explicitamente atribuída ao responsável. Esse teste não substitui o reteste HTTP da experiência completa.

## Decisões ainda pendentes do responsável

- Mensagem final da abertura e rótulo do botão inicial.
- Quantidade final de fotografias, arquivos, títulos e legendas.
- Arquivos de áudio e capas, nomes e artistas da playlist.
- Texto integral da carta.
- Tempo definitivo de permanência da carta antes do desaparecimento.

Os placeholders não devem ser considerados conteúdo final. O teste de áudio real depende do fornecimento de ao menos um arquivo autorizado.

## Histórico e limites de Git

A Etapa 01 e as correções pós-auditoria estão preservadas na história local. O desenvolvimento sequencial atual ocorre em `feat/experiencia-completa`, criada a partir do HEAD local de `feat/base-fundacao`. O repositório ainda tem uma fronteira shallow herdada; este fluxo não reescreve nem remove esse limite.

Não são realizadas operações remotas por este projeto de trabalho: sem fetch, push, Pull Request, merge ou alteração da `main`. A integração futura exige autorização específica e regularização do histórico fora desta rodada.
