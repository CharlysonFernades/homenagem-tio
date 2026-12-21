# Relatório de execução — experiência completa

**Projeto:** Homenagem-Tio
**Branch local:** `feat/experiencia-completa`
**Data do relatório:** 21/12/2026
**Escopo:** implementação sequencial das Etapas 02–07. Este relatório é uma entrega do desenvolvedor, não um parecer de auditoria independente nem a aprovação final do responsável.

## 1. Escopo implementado

- **Etapa 02 — Abertura:** mensagem e rótulo configuráveis, fade-in de 4,2 s, botão aproximadamente 3 s após o fade, proteção contra acionamento repetido e tentativa síncrona de reprodução musical no primeiro gesto válido.
- **Etapa 03 — Túnel:** vinheta periférica, crescimento/aproximação da luz por 4,8 s, mensagem literal `Parece que tem alguma coisa naquela direção. Vamos ver?`, botão literal `Sim` e transição luminosa para a galeria.
- **Etapa 04 — Memórias:** galeria orientada por array de tamanho variável, uma fotografia por vez, moldura clara, título e legenda internos, limites anterior/próxima, teclado, swipe e fallback acessível para arquivo ausente/inválido. Imagens utilizam dimensionamento proporcional `object-fit: contain`.
- **Etapa 05 — Player:** mini-player fixo, painel expandido, playlist editável, seleção manual com tentativa imediata de reprodução, play/pause, faixa anterior/próxima, volume, progresso, duração, informações e capa por faixa, avanço automático quando existe faixa seguinte configurada.
- **Etapa 06 — Caixa, envelope e carta:** caixa ilustrada com acabamento de madeira, animação separada do envelope, folha Vintage centralizada, rolagem interna e encerramento suave. Não foi acrescentado epílogo nem botão de reinício.
- **Etapa 07 — Integração:** inicialização central, comunicação por callbacks, estado de cena, documentação autossuficiente, testes estruturais, unitários, complementares e uma suíte Playwright de integração HTTP preparada para execução reproduzível.

A identidade Night aprovada foi preservada. `css/style.css` não foi redesenhado. Foram ajustados somente dois textos de baixo contraste (índice inferior da abertura e pequeno sobre-rótulo da carta) sem trocar os tokens Night: o primeiro passou a usar o token existente `--mist`; o segundo foi escurecido dentro do tom marrom Vintage.

## 2. Conteúdo pessoal e placeholders

Não foram fornecidos nesta rodada mensagem definitiva da abertura, rótulo final do botão inicial, fotografias, títulos/legendas reais, arquivos de áudio, capas, nomes/artistas ou carta final. Os campos permanecem identificados em `js/content.js`.

- A galeria contém quatro slots de demonstração vazios, mas a lógica usa `items.length` e aceita quantidades variáveis.
- A playlist contém dois slots pendentes, com estrutura para adicionar/remover faixas.
- O título e o corpo da carta são placeholders.
- `letter.endingDelayMs` está em 8000 ms apenas como valor provisório de demonstração. O tempo definitivo continua dependendo do responsável.

Nenhuma fotografia, lembrança, música, nome, biografia ou texto pessoal foi inventado.

## 3. Arquitetura implementada

Existe exatamente uma tag `<audio id="shared-audio">` em `index.html`. `js/audio.js` recebe essa referência e não cria elementos adicionais nem usa `new Audio()`. `js/player.js` controla a mesma instância. A abertura tenta iniciar o áudio diretamente no handler da primeira interação válida; mudanças de cena não pausam, recriam ou reiniciam a faixa. O encerramento pausa e reposiciona o mesmo elemento.

Os módulos de cena são independentes e coordenados por `js/app.js` e `js/scenes.js`. Os dados ficam em `js/content.js`. Os arquivos de áudio são aceitos como caminhos HTTP locais do próprio projeto; endereços remotos não são tratados como assets autorizados.

## 4. Arquivos desenvolvidos

### HTML, CSS e JavaScript

- `index.html`
- `css/animations.css`
- `css/opening.css`
- `css/tunnel.css`
- `css/memories.css`
- `css/music-player.css`
- `css/letter.css`
- `js/app.js`
- `js/content.js`
- `js/motion.js`
- `js/scenes.js`
- `js/opening.js`
- `js/tunnel.js`
- `js/memories.js`
- `js/audio.js`
- `js/player.js`
- `js/letter.js`

`css/style.css` foi mantido como base da identidade Night aprovada.

### Documentação

- `README.md`
- `CHANGELOG.md`
- `docs/ARQUITETURA.md`
- `docs/GUIA-DE-EDICAO.md`
- `docs/FLUXO-DA-EXPERIENCIA.md`
- `docs/GUIA-DO-PLAYER.md`
- `docs/REGISTRO-VALIDACAO-HTTP-ETAPA-01.md`
- `docs/RELATORIO-EXECUCAO-EXPERIENCIA-COMPLETA.md`

### Ferramentas de desenvolvimento/teste

- `scripts/validate_project.py`
- `scripts/test_experience_playwright.py`
- `scripts/test_audio_controller.mjs`
- `scripts/render_scene_previews_static.py`
- `scripts/test_inline_complement.py`
- scripts de verificação herdados da Etapa 01
- `requirements-test.txt` e `requirements-weasyprint.txt`

As dependências Playwright/Pillow/WeasyPrint são de desenvolvimento/teste e não são dependências de execução do site. Não foi adicionado GitHub Actions.

## 5. Testes executados nesta sessão

### 5.1 Estrutura e sintaxe

- `python3 scripts/validate_project.py`: **22/22 verificações aprovadas**. Confere `lang="pt-BR"`, uma tag `<audio>`, IDs únicos, referências CSS/JS, imports relativos, textos literais do túnel, documentação, ausência de `new Audio()`, frameworks/scripts remotos e ausência de workflow Actions.
- `node --check` em todos os arquivos `js/*.js`: aprovado.
- `python3 -m py_compile scripts/*.py`: aprovado.
- `git diff --check`: executado ao fechar os marcos locais e sem erros.

### 5.2 Teste unitário do controlador de áudio

`node scripts/test_audio_controller.mjs`: **aprovado** com `MockAudioElement`.

Coberturas: início por solicitação inicial, busca de faixa configurada quando o slot atual está vazio, seleção de origem local, volume, seek, avanço manual, avanço automático em `ended`, ausência de loop quando não há faixa seguinte, parada, autoplay rejeitado, playlist sem arquivos e rejeição de URL remota.

**Limite:** o áudio é simulado. Este teste não comprova decodificação, reprodução ou qualidade de arquivos reais.

### 5.3 Servidor HTTP — verificação de recursos

Foi iniciado servidor HTTP local vinculado a loopback e feita uma verificação com Python `urllib` (não Chromium): **19 de 19 recursos responderam HTTP 200**, incluindo raiz, `index.html`, sete folhas CSS e dez módulos JS. Evidência: `test-results/experience/http-resource-smoke.json`.

**Limite:** uma resposta 200 confirma que os arquivos são servidos; não comprova que o Chromium executou os módulos ES ou que a experiência funcionou no navegador.

### 5.4 Playwright Chromium — integração HTTP completa

`python3 scripts/test_experience_playwright.py`: **bloqueado pelo ambiente**, não aprovado.

- Python 3.13.5
- Playwright Python 1.57.0
- Chromium do sistema 144.0.7559.96
- Navegação tentada em servidor HTTP local com porta efêmera.
- O Chromium retornou `ERR_BLOCKED_BY_ADMINISTRATOR` ao acessar `http://127.0.0.1:<porta>/`, antes de carregar a página.
- Resultado JSON: `status: blocked_environment`, zero verificações executadas e nenhuma captura HTTP.

O script usa os arquivos originais HTML/CSS/JS por URL HTTP; não chama `page.set_content`, não transforma módulos em inline e está preparado para execução no Linux Mint do responsável ou em outro ambiente autorizado com acesso a loopback. As instruções estão no README.

### 5.5 Complemento `page.set_content` — teclado e contraste

`python3 scripts/test_inline_complement.py --browser-executable /usr/bin/chromium`: **aprovado como complemento estático**, sem execução de módulos ES ou servidor HTTP.

- Skip link é o primeiro foco por Tab; foco visual com outline de 2 px.
- Enter no skip link foca `main#conteudo`.
- Tab alcança o primeiro controle habilitado; Enter dispara a ativação nativa do botão.
- Shift+Tab retorna ao skip link.
- Todas as âncoras internas encontradas possuem destino.
- Nenhum botão habilitado e visível ficou sem nome acessível.
- Matriz estática: 94 amostras de texto em cenas e player, menor contraste medido **4,99:1**, todas as amostras acima do limiar de 4,5:1.

A matriz estima o contraste a partir de capturas de pixels com texto temporariamente transparente e do pixel mais luminoso no retângulo textual. Não substitui inspeção perceptual em dispositivos físicos nem avaliação do fluxo real.

### 5.6 Prévia de composição estática

`python3 scripts/render_scene_previews_static.py`: **24/24 combinações aprovadas** para ausência de overflow horizontal no documento/cena e contenção horizontal do player, em três viewports:

- notebook: 1366 × 900;
- celular retrato: 390 × 844;
- celular paisagem: 844 × 390.

Foram renderizados abertura, túnel, memória inicial, última memória, caixa, caixa aberta, envelope, envelope aberto, carta com player expandido e encerramento. O renderizador usa `page.set_content`, CSS incorporado e estados preparados manualmente. **Não executa `app.js`, módulos ES, eventos reais, áudio ou requisições HTTP.** As imagens são prévias estáticas de composição, não capturas de uma sessão funcional.

### 5.7 WeasyPrint

A renderização WeasyPrint é uma ferramenta opcional e separada. Não foi usada como evidência funcional desta rodada. WeasyPrint não executa JavaScript nem módulos ES.

## 6. Evidência HTTP anterior da Etapa 01 fornecida pelo responsável

O responsável informou ter executado em seu Linux Mint, em **21/12/2026**, o teste HTTP/Playwright da Etapa 01, com Python Playwright 1.57.0 e Chromium 143.0.7499.4. Resultado informado: `status: passed`; HTTP 200 para `index.html`, `css/style.css`, `js/app.js` e `js/content.js`; `data-foundation-ready=true`; seis cartões de paleta; cinco viewports sem overflow horizontal; navegação por teclado, skip link e âncoras aprovados; troca temporária de token para `#123456` exibida e restaurada; bytes originais de `content.js` restaurados; `app.js` inalterado; zero erros de console e zero falhas de requisição.

Essa evidência é atribuída ao responsável e está registrada em `docs/REGISTRO-VALIDACAO-HTTP-ETAPA-01.md`. Não é uma execução deste ambiente e não substitui o teste HTTP/Chromium das Etapas 02–07. O JSON bruto e as capturas desse teste informado não foram disponibilizados nesta sessão.

## 7. Como visualizar e testar no computador do responsável

### Visualização manual

Na raiz do projeto:

```bash
python3 -m http.server 8000
```

Abrir `http://localhost:8000/`.

### Teste Playwright completo por HTTP

```bash
python3 -m venv .venv-test
source .venv-test/bin/activate
python3 -m pip install -r requirements-test.txt
python3 -m playwright install chromium
python3 scripts/test_experience_playwright.py
```

O script inicia servidor HTTP local numa porta livre e acessa a aplicação original e os módulos ES externos. Para usar um Chromium do sistema, defina `CHROMIUM_PATH` ou passe `--browser-executable /caminho/para/chromium`.

Resultados JSON e capturas são gerados em `test-results/experience/` e `test-results/experience-preview/`. A execução do responsável deve ser anexada à auditoria final; este relatório não a presume.

## 8. Limitações e pendências

- O teste de integração Playwright por HTTP/Chromium não pôde ser executado neste ambiente, pois o navegador bloqueou loopback. Precisa ser reproduzido no ambiente do responsável.
- Não existem arquivos reais de áudio/capa; reprodução, decodificação, continuidade com mídia real e encerramento real do som permanecem sem validação de ponta a ponta.
- Não existem fotografias reais; proporção/corte com arquivos finais não foi verificada com os assets pessoais.
- A rolagem longa da carta é coberta pelo script HTTP com texto fixture temporário no navegador, mas essa suíte foi bloqueada antes de executar. A carta definitiva ainda não foi fornecida.
- O tempo de permanência da carta está provisoriamente em 8 segundos e precisa de decisão do responsável.
- Mensagem e rótulo final da abertura, quantidade de fotos, fotos/legendas, músicas/capas e carta ainda dependem do responsável.
- A Etapa 01 ainda não tem parecer independente de aprovação; o teste HTTP informado pelo responsável está registrado com sua proveniência e deverá ser considerado na auditoria final abrangente.

## 9. Git e operações remotas

A branch atual é `feat/experiencia-completa`, criada a partir do HEAD local de `feat/base-fundacao`, preservando commits anteriores e o limite shallow herdado. Os marcos das Etapas 02–07 são registrados por commits locais separados. Os hashes e mensagens estão listados em `docs/HISTORICO-IMPLEMENTACAO-LOCAL.md`:

| Etapa | Commit local |
|---|---|
| 02 — Abertura/áudio compartilhado | `2e08359` |
| 03 — Túnel | `461f76c` |
| 04 — Memórias | `e8c2ac3` |
| 05 — Player | `904004d` |
| 06 — Caixa/carta/encerramento | `df693fb` |
| 07 — Integração/revisão/documentação | `2deb409` |

Nenhum fetch, push, Pull Request, merge, alteração remota, alteração da `main`, publicação ou GitHub Actions foi executado nesta autorização. A fronteira shallow não foi alterada; a integração remota exigirá autorização específica posterior.

## 10. Estado desta entrega

A experiência completa foi implementada com os conteúdos ainda pendentes representados por placeholders. O código, documentação, scripts, capturas estáticas e resultados de testes estão preparados para avaliação do responsável e auditoria independente abrangente.

**Não constitui aprovação independente nem aprovação final do projeto.** A decisão continua pertencendo ao responsável.


## Atualização posterior — refinamento de animações

Em 21/12/2026 foi realizada uma rodada de polimento das transições, sem reconstrução de cenas ou alteração da identidade Night. Os detalhes, testes e limitações estão em [`REFINAMENTO-ANIMACOES.md`](REFINAMENTO-ANIMACOES.md). O reteste HTTP/Chromium desta rodada permaneceu bloqueado pelo ambiente de desenvolvimento e não deve ser considerado aprovado.
