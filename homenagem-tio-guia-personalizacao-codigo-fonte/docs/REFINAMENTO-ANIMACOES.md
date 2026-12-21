# Refinamento de animações — experiência Homenagem-Tio

## Escopo

Rodada de polimento da experiência já implementada. Não houve reconstrução de cenas, mudança de paleta, tipografia, conteúdo, fluxo narrativo ou arquitetura de áudio. A identidade Night e a estética Vintage permanecem preservadas.

## Alterações realizadas

- **Abertura:** o fade-in de 4,2 s mantém o ritmo contemplativo, com opacidade e deslocamento/escala muito pequenos. O blur animado foi removido. O botão mantém o atraso aprovado de 3 s após o fim do fade e ganha uma chegada com leve acomodação.
- **Transição entre cenas:** saída e entrada agora se sobrepõem. `js/scenes.js` não remove mais `is-entering` depois de 40 ms; mantém a classe até a animação de apresentação terminar. Isso corrige a interrupção prematura da animação CSS.
- **Túnel:** vinheta e luz usam opacidade/transform. A luz continua com duração de 4,8 s; a escala máxima de expansão foi limitada a 18, suficiente para cobrir os viewports testados sem superdimensionar a camada. A transição branca é um overlay que aumenta sua opacidade; o brilho é feito pelo gradiente radial, sem sombra externa ampliada nem blur.
- **Memórias:** a moldura faz um assentamento de 780 ms com micro-rotação, sem alterar sua aparência final. A imagem/placeholder entra suavemente. A leitura síncrona de `offsetWidth` foi retirada; a animação é reiniciada no próximo `requestAnimationFrame`.
- **Caixa:** a tampa faz uma abertura de 4,8 s em três fases — elevação, ultrapassagem sutil e assentamento — animando somente `transform`.
- **Envelope:** a aba abre em 2,8 s; a folha começa a subir 320 ms depois e termina em cerca de 4,2 s. A perspectiva Vintage foi preservada. O filtro `drop-shadow` do grupo foi substituído por uma sombra estática no fundo do envelope.
- **Carta:** a folha chega em cerca de 1,2 s, com um pequeno deslocamento e rotação quase imperceptível. Instrução e botão aparecem em seguida.
- **Player:** painel expandido agora flutua acima do mini-player e abre/recolhe por `opacity` e `transform` (aproximadamente 460–560 ms), sem transicionar altura. O `backdrop-filter` foi removido; o fundo já possui opacidade alta, reduzindo o custo de composição. Estado de acessibilidade, Escape e restauração de foco foram mantidos.
- **Encerramento:** luz, cena anterior, carta e player desaparecem com curvas suaves de opacidade/transform; blur grande foi removido da luz final.
- **Movimento reduzido:** permanece respeitado com transições/animações reduzidas a 1 ms e esperas JavaScript encurtadas.

## Curvas e propriedades

Os tokens de easing centralizados são `--ease-scene-in`, `--ease-scene-out`, `--ease-cinematic` e `--ease-object`. Não foram adicionadas bibliotecas ou frameworks.

As animações contínuas usam prioritariamente `transform` e `opacity`. Propriedades de layout como `height`, `width`, `top`, `left` e `margin` não são animadas. Filtros e sombras permanecem estáticos e foram reduzidos onde estavam agrupados com elementos que se movem.

## Testes executados

### Validação estrutural e JavaScript

- `python3 scripts/validate_project.py`: aprovado, 22/22.
- `node --check` em todos os módulos de `js/`: aprovado.
- `node scripts/test_audio_controller.mjs`: aprovado para o controlador simulado; não prova reprodução de mídia real.
- `git diff --check`: aprovado.

### Cadência e estilos CSS

`python3 scripts/test_motion_refinement.py` foi executado com Chromium headless, Playwright e fixture CSS via `page.set_content`. Resultado: aprovado em 3 viewports, 8 cenas/estados em cada viewport e `prefers-reduced-motion`. O teste verifica também a ausência de blur/sombra externa na luz e de `backdrop-filter` no player.

| Viewport | Faixa observada por cenário | P95 de frame observado |
|---|---:|---:|
| Celular retrato 390×844 | aproximadamente 60,2–61,3 FPS | 16,7–16,8 ms |
| Celular paisagem 844×390 | aproximadamente 60,1–61,2 FPS | 16,7–16,8 ms |
| Notebook 1366×768 | aproximadamente 60,1–61,6 FPS | 16,7–16,8 ms |

Esses números são medições do `requestAnimationFrame` em Chromium headless, com uma cena ativa de cada vez. São úteis para comparar estilos e detectar regressões grosseiras; não representam uma medição física em dispositivos modestos nem garantem FPS em hardware real.

### Teclado e contraste

`python3 scripts/test_inline_complement.py`: aprovado. Tab/Shift+Tab, skip link, foco, Enter e âncoras passaram. A matriz estática amostrou 86 contextos textuais; a menor razão observada foi 4,99:1. Esse método é uma estimativa por captura de pixels, não uma medição física.

### Layout estático

`python3 scripts/render_scene_previews_static.py`: gerou capturas de 7 cenas/estados em 3 viewports. Métricas: 24/24 combinações sem rolagem horizontal indevida e com player dentro da largura da viewport. O script usa `page.set_content`, CSS incorporado e estados manuais; não executa módulos ES nem testa o fluxo.

### HTTP e fluxo real no navegador

`python3 scripts/test_experience_playwright.py --port 8139` foi tentado. O servidor HTTP local iniciou, mas Chromium retornou `ERR_BLOCKED_BY_ADMINISTRATOR` ao acessar `http://127.0.0.1:8137/`. Resultado registrado como `blocked_environment`, com zero verificações executadas. Portanto, esta rodada não comprova a execução funcional por HTTP, o fluxo de cenas ou o painel do player no navegador real.

O script foi ampliado para que, no ambiente Linux Mint do responsável ou em outro ambiente autorizado, também teste durações normais, persistência da classe de entrada e abertura/recolhimento do player. Deve ser executado novamente por HTTP antes da auditoria abrangente.

## Capturas e resultados

- Montagem comparativa das cenas após o refinamento: `test-results/motion-refinement/animation-refinement-contact-sheet.jpg`.
- Prévia estática por cena: `test-results/experience-preview/static-layout/`.
- Métricas de layout: `test-results/experience-preview/static-layout/static-layout-metrics.json`.
- Perfil de movimento: `test-results/motion-refinement/motion-profile-results.json`.
- Capturas do perfil CSS: `test-results/motion-refinement/`.
- Resultado do teste HTTP bloqueado: `test-results/experience/experience-playwright-results.json`.
- Matriz de contraste: `test-results/inline-complement/contrast-matrix.csv`.

## Limitações conhecidas

1. O ambiente de desenvolvimento bloqueia navegação Chromium para o servidor HTTP local. O fluxo funcional completo precisa ser reproduzido por HTTP no computador do responsável.
2. Não foram fornecidos arquivos reais de música, fotografias ou carta. Não foi possível avaliar áudio real, carregamento de fotografias pessoais ou o ritmo de leitura com o texto final.
3. A cadência por `requestAnimationFrame` foi medida em Chromium headless/fixture CSS e não substitui teste em celulares ou computadores físicos modestos.
4. O tempo final de permanência da carta continua provisório e depende de decisão do responsável.

## Integridade do projeto

Nenhuma alteração foi feita na identidade Night aprovada. Não foram adicionados frameworks, bibliotecas de runtime, GitHub Actions, novos elementos de áudio, conteúdos pessoais ou funcionalidades além das cenas já autorizadas.
