# Arquitetura da experiência — Homenagem-Tio

## 1. Princípios

A aplicação é uma experiência web estática, construída com HTML, CSS e JavaScript nativos. Não há framework, build obrigatório, banco de dados, autenticação ou serviço externo. Os arquivos de conteúdo ficam separados da lógica; cenas são módulos pequenos coordenados por `js/app.js`.

A identidade Night aprovada na Etapa 01 é preservada pelos tokens e estilos globais existentes em `css/style.css`. As cenas reutilizam essa base. A estética Vintage fica localizada na caixa, no envelope e na carta, sem substituir a identidade geral.

## 2. Estrutura e responsabilidades

```text
homenagem-tio/
├── index.html
├── README.md
├── CHANGELOG.md
├── .gitignore
├── css/
│   ├── style.css              # base e identidade Night aprovada
│   ├── animations.css         # cenas, estados e movimento reduzido
│   ├── opening.css            # abertura
│   ├── tunnel.css             # túnel e luz central
│   ├── memories.css           # galeria e Polaroid
│   ├── music-player.css       # mini-player e painel
│   └── letter.css             # caixa, envelope, papel e encerramento
├── js/
│   ├── app.js                 # ponto de entrada e composição dos módulos
│   ├── content.js             # mensagens, fotografias, playlist e carta
│   ├── motion.js              # durações e prefers-reduced-motion
│   ├── scenes.js              # visibilidade e foco das cenas
│   ├── opening.js             # primeira interação e início narrativo
│   ├── tunnel.js              # aproximação da luz e botão Sim
│   ├── memories.js            # renderização, limites, teclado e swipe
│   ├── audio.js               # único elemento de áudio e estado compartilhado
│   ├── player.js              # interface do mini-player e playlist
│   └── letter.js              # caixa, envelope, carta e encerramento
├── assets/
│   ├── photos/
│   ├── music/
│   ├── covers/
│   ├── fonts/
│   └── decorations/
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
└── scripts/                  # ferramentas exclusivas de desenvolvimento/teste
    ├── validate_project.py
    ├── test_experience_playwright.py
    ├── test_audio_controller.mjs
    ├── test_http_playwright.py       # reteste histórico da Etapa 01
    ├── test_inline_complement.py
    ├── test_weasyprint_static.py     # renderização estática opcional
    ├── test_motion_refinement.py     # perfil complementar de animações
    └── render_scene_previews_static.py # pranchas estáticas de cenas
```

### Arquivos principais

- `index.html`: estrutura semântica das cenas e o único elemento `<audio>`. Mantém os pontos de montagem dos componentes.
- `js/content.js`: única fonte de conteúdo pessoal/configurável. Mantém abertura, textos do túnel aprovados, array de memórias, playlist e carta. Não contém regras de transição ou manipulação do DOM.
- `js/app.js`: cria o controlador de cenas, inicializa o áudio e compõe os módulos na ordem da experiência.
- `js/scenes.js`: mostra uma cena por vez e transfere o foco ao título apropriado.
- `js/motion.js`: aplica as durações narrativas aprovadas e encurta esperas quando o sistema pede movimento reduzido.
- `js/opening.js`, `tunnel.js`, `memories.js` e `letter.js`: lógica isolada das etapas narrativas.
- `js/audio.js`: controlador único da mídia, playlist, seleção, volume, progresso, avanço e parada. Aceita arquivos locais do mesmo origin; não trata URLs externas como assets autorizados.
- `js/player.js`: apresenta o estado do controlador de áudio; não instancia outro áudio.
- `css/style.css`: base de estilo existente da Etapa 01. Os estilos por cena ficam separados para facilitar manutenção sem redesenhar Night.
- `docs/GUIA-DE-EDICAO.md`: instruções didáticas de personalização, exemplos de sintaxe, formatos, testes e recuperação de edições.
- `docs/GUIA-DO-PLAYER.md`: configuração detalhada da playlist e do único elemento de áudio.

## 3. Inicialização

1. O navegador lê `index.html` e solicita folhas CSS e `js/app.js` como módulo ES.
2. `app.js` importa `experienceContent` e os módulos de cena.
3. Confere que existe exatamente um elemento `<audio>` no documento.
4. Passa essa mesma referência a `createAudioController()`.
5. Inicializa o player visual, a galeria, a caixa/envelope/carta, o túnel e a abertura.
6. Marca `data-experience-ready="true"` e mantém o marcador de compatibilidade `data-foundation-ready="true"`.

Se uma inicialização lançar erro, `app.js` registra o erro no console, marca `data-experience-error` e apresenta uma orientação acessível na região `role="status"`. Não há fallback silencioso que declare a experiência pronta.

## 4. Comunicação entre módulos

- `app.js` controla as dependências e fornece callbacks de navegação.
- `opening.js` solicita o áudio no clique válido e pede a transição para `tunnel`.
- `tunnel.js` expõe `start()`; após o botão literal `Sim`, chama a transição para `memories`.
- `memories.js` recebe um array e só solicita a caixa depois que a pessoa conclui a última memória.
- `letter.js` encadeia `keepsake` → `envelope` → `letter` → `ending`.
- `player.js` observa o controlador de `audio.js` por assinatura; o módulo de interface nunca manipula outra instância de áudio.
- `scenes.js` centraliza visibilidade, estados de entrada/saída e foco, evitando que cada cena implemente sua própria navegação estrutural.

## 5. Gerenciamento de estados

O estado narrativo atual fica em `document.documentElement.dataset.currentScene`, atualizado pelo controlador de cenas. As cenas são identificadas por `data-scene` e somente a cena ativa é apresentada.

O estado da galeria é um índice numérico limitado ao intervalo `0..items.length - 1`. Não existe loop infinito. `Anterior` é desabilitado no primeiro item; `Próxima` é substituída por `Concluir memórias` no último. Uma imagem ausente ou com caminho inválido é substituída por um aviso de asset indisponível, sem carregar conteúdo fictício.

O estado do player pertence ao controlador de áudio: índice ativo, reprodução/pausa, tempo atual, duração, volume e erro de carregamento. O player visual recebe snapshots e atualiza controles/playlist.

Os estados de abertura, túnel, caixa e envelope usam travas booleanas locais para impedir que cliques repetidos disparem a mesma transição duas vezes.

## 6. Ciclo de vida do áudio

Existe exatamente um `<audio id="shared-audio">` em `index.html`. `audio.js` recebe a referência já existente e não usa `new Audio()` nem cria tags adicionais.

- A instância é criada uma vez durante a inicialização e permanece no DOM enquanto as cenas mudam.
- O clique da abertura chama `requestInitialPlayback()` diretamente no handler do gesto, para aproveitar a ativação do usuário exigida por navegadores.
- Se o slot selecionado estiver vazio, o controlador procura uma faixa configurada na playlist; se não houver arquivo local válido, registra estado pendente/inválido e prossegue sem quebrar a narrativa.
- Se o navegador bloquear a reprodução, a rejeição de `play()` é capturada e o painel informa que o controle manual está disponível.
- Mini-player e painel expandido controlam o mesmo `HTMLAudioElement`. Selecionar um item da playlist também seleciona a faixa e tenta reproduzi-la imediatamente; sem arquivo local configurado, a tentativa termina de forma controlada.
- `ended` procura a próxima faixa configurada com arquivo. Não há loop implícito.
- O encerramento pausa e reposiciona o áudio de forma controlada.

Arquivos de áudio e capas precisam ser fornecidos pelo responsável e colocados em `assets/music/` e `assets/covers/`. Até isso ocorrer, os itens da playlist aparecem explicitamente como pendentes e o botão de reprodução fica desabilitado.

## 7. Transições e erros

As animações narrativas principais usam aproximadamente 4,8 segundos, dentro da referência de 4–6 segundos. Controles de navegação não aguardam a duração de uma animação para responder.

`prefers-reduced-motion: reduce` reduz animações e tempos de espera sem ocultar conteúdo nem remover ações. A mudança de cena transfere o foco para o título; o encerramento transfere o foco para a própria superfície sem adicionar texto ou botão. Falhas de carregamento de mídia são tratadas no controlador de áudio e imagens indisponíveis recebem fallback textual. Falhas inesperadas durante inicialização são reportadas pela região de status e pelo console.

## 8. Como adicionar funcionalidades

1. Defina dados editáveis em `js/content.js` quando a funcionalidade depender de conteúdo pessoal/configurável.
2. Crie um módulo em `js/` para a lógica específica.
3. Crie uma folha CSS em `css/` quando o módulo precisar de estilo isolado.
4. Registre os pontos semânticos em `index.html`.
5. Faça `app.js` conectar o módulo por callbacks ou uma interface pequena; evite dependências circulares.
6. Reutilize `scenes.js` para trocar cenas e o controlador de `audio.js` para qualquer operação musical.
7. Atualize os guias e acrescente um teste reproduzível em `scripts/`.

Não crie uma nova tag `<audio>`, não introduza framework e não altere a identidade Night sem decisão expressa do responsável.

## 9. Política de animação e desempenho

A camada de movimento permanece sem bibliotecas externas. `css/animations.css` contém as transições comuns de entrada/saída; as folhas por cena controlam os movimentos específicos. `js/scenes.js` inicia a saída e a entrada em sobreposição, mantém o estado `is-entering` durante o maior movimento de apresentação da cena e só então retira a cena anterior do DOM visual. Isso evita cancelar animações logo após o primeiro frame e reduz o intervalo vazio entre cenas.

Os tokens de curva ficam em `css/style.css`: `--ease-scene-in`, `--ease-scene-out`, `--ease-cinematic` e `--ease-object`. As durações narrativas permanecem configuradas no conteúdo e nas regras de cena, sem atrasar os controles: abertura 4,2 s; botão inicial 3 s após o fade; túnel 4,8 s; abertura da caixa 4,8 s; envelope com aba de 2,8 s e extração da folha de 3,9 s após um pequeno atraso; apresentação da carta em cerca de 1,2 s; painel do player em cerca de 0,46–0,56 s.

Movimentos contínuos priorizam `transform` e `opacity`. O blur animado da mensagem inicial foi removido; a luz do túnel cresce por transform e o clareamento final ocorre por opacidade de um overlay; a galeria reinicia a animação com `requestAnimationFrame`, sem leitura síncrona de `offsetWidth`; o painel do player é uma camada absoluta acima do mini-player e abre/recolhe por opacidade/transform, sem animar altura ou reposicionar o conteúdo da cena. Sombras e filtros vintage permanecem estáticos e foram simplificados para evitar repintura de grupos durante transformações 3D.

`prefers-reduced-motion: reduce` continua reduzindo animações e transições para 1 ms. A lógica usa `waitForMotion()` para encurtar as esperas correspondentes; conteúdo e ações permanecem disponíveis.

Para reproduzir a inspeção isolada de curvas e cadência de quadros, execute `python3 scripts/test_motion_refinement.py`. Esse script usa um fixture CSS com `page.set_content`: mede cadência no Chromium headless e verifica estilos/durações, mas não executa `app.js`, áudio ou carregamento HTTP. A suíte de integração real continua sendo `scripts/test_experience_playwright.py`.


## 10. Personalização de conteúdo e formatos de mídia

A pessoa responsável deve começar por `js/content.js`. Os nomes de propriedades são os próprios dados consumidos pelos módulos: `opening.message`, `opening.buttonLabel`, `memories[]` (`id`, `src`, `alt`, `title`, `caption`), `playlist[]` (`id`, `title`, `artist`, `src`, `cover`) e `letter` (`title`, `paragraphs`, `endingDelayMs`). Os guias descrevem o que é seguro alterar e quais rótulos da interface permanecem fixos em `index.html`.

Fotografias são exibidas por um elemento HTML `img`, com `object-fit: contain`; o projeto não possui conversor nem whitelist de extensões. Use formatos reconhecidos pelo navegador (recomendados: JPEG, WebP ou PNG) e caminhos relativos à raiz em `assets/photos/`. Capas usam também um elemento `img` (recomendados: JPEG, WebP ou PNG) dentro de `assets/covers/`.

O controlador de áudio não valida extensões nem converte codecs. Ele aceita `src` HTTP/HTTPS da mesma origem da aplicação e deixa a decodificação a cargo do navegador. MP3 é a recomendação de compatibilidade mais ampla; outros formatos devem ser testados no navegador-alvo. O código ignora caminhos de áudio vazios e não trata URLs remotas como arquivos locais autorizados.

`letter.paragraphs` é um array: cada item gera um parágrafo HTML separado. Quebras de linha dentro do item são preservadas pelo CSS (`white-space: pre-wrap`). `letter.endingDelayMs` é expresso em milissegundos; o valor padrão presente no conteúdo é temporário e não representa decisão definitiva do responsável.

Para instruções de edição passo a passo, exemplos fictícios identificados, cópia de segurança e recuperação, consulte `docs/GUIA-DE-EDICAO.md`. Para faixas, codecs, capas e controles, consulte `docs/GUIA-DO-PLAYER.md`.
