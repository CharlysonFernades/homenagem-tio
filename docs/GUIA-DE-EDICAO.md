# Guia de personalização da homenagem

Este guia ensina a trocar os conteúdos da experiência sem precisar entender ou modificar a lógica da aplicação. Ele descreve os nomes de propriedades usados atualmente em `js/content.js` e os caminhos de pastas existentes.

> **Regra principal:** para personalizar a homenagem, edite `js/content.js` e coloque seus próprios arquivos nas pastas de `assets/`. Não altere os módulos JavaScript nem os arquivos CSS para trocar fotos, músicas ou textos.

Nenhum conteúdo pessoal foi criado para este guia. Os nomes e textos com a indicação **EXEMPLO FICTÍCIO** servem somente para demonstrar a sintaxe.

## 1. Antes de começar

1. Faça uma cópia de segurança de `js/content.js` antes de editar.
2. Abra o projeto no editor de código.
3. Use um navegador para conferir o resultado, servindo o projeto por HTTP.
4. Edite uma coisa por vez e atualize o navegador para verificar.

Na raiz do projeto, execute:

```bash
python3 -m http.server 8000
```

Abra `http://localhost:8000/`. Não abra `index.html` diretamente por `file://`: a aplicação usa módulos JavaScript ES externos, que devem ser servidos por HTTP.

### Fazer uma cópia de segurança

No terminal, a partir da raiz do projeto:

```bash
cp js/content.js js/content.js.backup
```

O arquivo `.backup` é uma cópia local. Não o adicione ao Git. O `.gitignore` já ignora arquivos temporários de teste, mas você deve manter suas cópias pessoais fora dos commits.

## 2. O arquivo central: `js/content.js`

Abra `js/content.js`. O conteúdo editável fica dentro de `experienceContent`, exportado por esse arquivo. Atualmente, os grupos são:

| Grupo | Para que serve |
|---|---|
| `opening` | Mensagem e rótulo do botão inicial; tempos da revelação |
| `tunnel` | Mensagem, botão e duração do túnel |
| `memories` | Lista de fotografias, textos alternativos, títulos e legendas |
| `playlist` | Lista de faixas, artistas, arquivos de áudio e capas |
| `letter` | Título, parágrafos da carta e tempo antes do encerramento |

A lógica de navegação continua nos módulos de `js/`. A aplicação lê os dados de `content.js` quando é inicializada.

### Propriedades editáveis com segurança

| Propriedade | Tipo | O que você pode alterar |
|---|---|---|
| `opening.message` | Texto | Mensagem inicial definitiva |
| `opening.buttonLabel` | Texto | Texto do primeiro botão |
| `memories` | Lista de objetos | Adicionar, remover, ordenar e preencher memórias |
| `memories[].id` | Texto único | Identificador interno de cada memória |
| `memories[].src` | Caminho | Arquivo da fotografia |
| `memories[].alt` | Texto | Descrição acessível da fotografia |
| `memories[].title` | Texto | Título exibido na moldura |
| `memories[].caption` | Texto | Legenda exibida na moldura |
| `playlist` | Lista de objetos | Adicionar, remover e ordenar faixas |
| `playlist[].id` | Texto único | Identificador interno da faixa |
| `playlist[].title` | Texto | Nome da música |
| `playlist[].artist` | Texto | Nome do artista/intérprete |
| `playlist[].src` | Caminho | Arquivo de áudio |
| `playlist[].cover` | Caminho | Capa da faixa |
| `letter.title` | Texto | Título da carta |
| `letter.paragraphs` | Lista de textos | Parágrafos da carta, na ordem de leitura |
| `letter.endingDelayMs` | Número | Pausa em milissegundos antes do encerramento |

Os campos `opening.fadeDurationMs`, `opening.buttonDelayMs` e `tunnel.durationMs` também existem, mas controlam o ritmo das animações. Não são necessários para uma simples personalização textual; mantenha os valores atuais, a menos que queira solicitar um ajuste de duração.

### Textos que não são configuráveis em `content.js`

A frase do túnel e seu botão estão em `experienceContent.tunnel`, mas possuem decisões aprovadas e devem permanecer exatamente assim:

```js
message: "Parece que tem alguma coisa naquela direção. Vamos ver?",
buttonLabel: "Sim",
```

Outros rótulos de interface, como “Abrir caixa”, “Abrir envelope”, “Concluir leitura”, “Playlist” e pequenos títulos das cenas, estão escritos diretamente em `index.html`. Eles não possuem propriedades correspondentes em `content.js`. Não tente criar campos novos nesse arquivo esperando que a interface os leia: só os nomes ligados à aplicação têm efeito. Para mudar esses rótulos estruturais, solicite uma alteração técnica específica.

## 3. Fotografias e memórias

As imagens ficam em `assets/photos/`.

### Passo a passo para cadastrar uma fotografia

1. Escolha uma fotografia que o responsável esteja autorizado a utilizar.
2. Renomeie o arquivo com um nome simples, sem espaços ou acentos, por exemplo `foto-memoria-01.jpg`.
3. Copie o arquivo para `assets/photos/`.
4. Abra `js/content.js` e encontre o objeto correspondente dentro do array `memories`.
5. Preencha `src`, `alt`, `title` e `caption`.
6. Salve o arquivo e atualize a página no navegador.

Exemplo de formato — **EXEMPLO FICTÍCIO**, não é uma memória real:

**Antes:**

```js
{
  id: "memory-01",
  src: "",
  alt: "Fotografia ainda não fornecida",
  title: "[Título da memória 01]",
  caption: "[Legenda a ser fornecida]"
}
```

**Depois (exemplo fictício):**

```js
{
  id: "memory-01",
  src: "assets/photos/foto-exemplo-01.jpg",
  alt: "[Descrição objetiva do que aparece na fotografia]",
  title: "[TÍTULO FICTÍCIO DE EXEMPLO]",
  caption: "[LEGENDA FICTÍCIA DE EXEMPLO]"
}
```

O texto dentro dos colchetes deve ser substituído pelo conteúdo verdadeiro escolhido pelo responsável. O `alt` deve descrever a imagem de forma objetiva; não use uma legenda inventada como descrição acessível.

### Como adicionar outra fotografia

Copie um objeto inteiro, cole-o dentro do array `memories` e altere todas as propriedades. Dê a cada memória um `id` diferente.

```js
memories: [
  {
    id: "memory-01",
    src: "assets/photos/foto-exemplo-01.jpg",
    alt: "[Descrição da primeira fotografia]",
    title: "[Título da primeira memória]",
    caption: "[Legenda da primeira memória]"
  },
  {
    id: "memory-02",
    src: "assets/photos/foto-exemplo-02.jpg",
    alt: "[Descrição da segunda fotografia]",
    title: "[Título da segunda memória]",
    caption: "[Legenda da segunda memória]"
  }
],
```

Os textos são apenas marcadores de exemplo. Use as fotos e palavras aprovadas pelo responsável.

### Como remover ou reordenar

- **Remover:** exclua o objeto inteiro da fotografia que não deseja apresentar. Cuide da vírgula entre os objetos.
- **Reordenar:** recorte o objeto completo e cole-o na posição desejada dentro de `memories`.
- **Adicionar:** acrescente um novo objeto com `id` exclusivo.

A aplicação percorre o array. Não existe uma quantidade fixa de fotografias na lógica. A quantidade final é definida pelo conteúdo que você cadastrar.

### Formatos, proporção e tamanho

O código cria um elemento HTML `<img>` e atribui o caminho ao `src`; não há uma lista própria de extensões permitidas. A leitura depende dos formatos de imagem reconhecidos pelo navegador. Para fotografias, prefira JPEG (`.jpg`/`.jpeg`) ou WebP (`.webp`); PNG (`.png`) também é aceito por navegadores modernos, mas pode gerar arquivos maiores. O projeto não converte imagens automaticamente.

A fotografia é apresentada com `object-fit: contain`, para preservar a imagem inteira em vez de cortar partes para preencher a moldura. Fotos retrato, paisagem e quadradas podem ter espaços livres diferentes na área da moldura; isso é esperado.

Sugestões práticas:

- Mantenha a proporção original; não estique a imagem.
- Evite fotografias enormes diretamente da câmera quando uma cópia otimizada puder preservar boa qualidade com arquivo menor.
- Não substitua rostos ou partes importantes por recortes para caber na moldura.
- Confira a foto em celular retrato, celular paisagem e notebook.
- Se o caminho estiver vazio, a interface mostra “FOTOGRAFIA PENDENTE”. Se o arquivo não carregar, mostra “FOTOGRAFIA INDISPONÍVEL”.

## 4. Músicas e capas

Os áudios ficam em `assets/music/`. As capas ficam em `assets/covers/`.

### Cadastrar uma faixa

1. Coloque o arquivo de música autorizado em `assets/music/`.
2. Dê a ele um nome simples, por exemplo `faixa-exemplo-01.mp3`.
3. Coloque a imagem de capa correspondente em `assets/covers/`, por exemplo `capa-exemplo-01.jpg`.
4. Em `js/content.js`, encontre o array `playlist`.
5. Preencha `title`, `artist`, `src` e `cover` no objeto da faixa.
6. Salve e teste a faixa pelo mini-player e pela playlist expandida.

Exemplo — **EXEMPLO FICTÍCIO** de estrutura, sem indicar música real:

**Antes:**

```js
{
  id: "track-01",
  title: "[Nome da faixa pendente]",
  artist: "[Artista pendente]",
  src: "",
  cover: ""
}
```

**Depois (exemplo fictício):**

```js
{
  id: "track-01",
  title: "[NOME FICTÍCIO DA FAIXA]",
  artist: "[ARTISTA FICTÍCIO]",
  src: "assets/music/faixa-exemplo-01.mp3",
  cover: "assets/covers/capa-exemplo-01.jpg"
}
```

### Adicionar, remover e reordenar músicas

O array `playlist` funciona como uma lista:

- Para adicionar, copie um objeto de faixa, cole outro objeto dentro do array e altere `id`, `title`, `artist`, `src` e `cover`.
- Para remover, exclua o objeto inteiro da faixa.
- Para mudar a ordem, mova o objeto inteiro para cima ou para baixo dentro do array.
- Cada `id` deve ser único.

A estrutura não depende de um índice máximo fixo. O planejamento inicial prevê duas a quatro faixas; adições posteriores podem ser feitas no próprio array, mantendo os arquivos autorizados e testando a navegação.

### Formatos de áudio e compatibilidade

O controlador não valida uma extensão específica. Ele aceita somente caminhos de mídia HTTP/HTTPS da mesma origem do site; não aceita URL de streaming externa como arquivo autorizado da playlist. A reprodução real depende do navegador conseguir decodificar o contêiner e o codec do arquivo.

Para maior compatibilidade entre navegadores, prefira MP3 (`.mp3`). Outros formatos como WAV (`.wav`), OGG/Opus (`.ogg`/`.opus`) e M4A/AAC (`.m4a`) podem depender do navegador, do sistema e do codec usado. O projeto não faz conversão automática nem garante todos esses formatos. Depois de cadastrar cada arquivo, teste no navegador que será utilizado para a homenagem.

As capas usam uma imagem HTML comum. Prefira JPEG, WebP ou PNG. Se a capa não carregar, o player mostra o marcador visual padrão.

### Testar uma música

1. Inicie o servidor HTTP na raiz do projeto.
2. Abra a homenagem em `http://localhost:8000/`.
3. Clique no botão inicial quando ele aparecer. Essa primeira interação é a oportunidade de iniciar a reprodução.
4. Expanda o player e confira título, artista e capa.
5. Teste play/pause, volume, progresso, seleção manual e próxima faixa.
6. Confira se a faixa continua ao atravessar as cenas.
7. Termine a experiência e confirme que o áudio é interrompido.

Se o navegador bloquear a reprodução inicial, use o controle manual. Se o caminho estiver vazio, os controles de reprodução ficam desabilitados e o status informa que os arquivos ainda não foram fornecidos.

**Regra essencial:** existe exatamente um elemento `<audio id="shared-audio">` em `index.html`. Nunca adicione outro `<audio>` e nunca crie `new Audio()`. A primeira interação da abertura, o mini-player e o painel expandido usam a mesma instância.

## 5. Mensagem inicial e outros textos

Em `experienceContent.opening`:

```js
opening: {
  message: "[Mensagem inicial a ser fornecida pelo responsável]",
  buttonLabel: "[Rótulo do botão pendente]",
  fadeDurationMs: 4200,
  buttonDelayMs: 3000
},
```

Substitua somente os dois textos por conteúdo fornecido/aprovado:

```js
opening: {
  message: "[MENSAGEM DEFINITIVA ESCOLHIDA PELO RESPONSÁVEL]",
  buttonLabel: "[TEXTO DEFINITIVO DO BOTÃO]",
  fadeDurationMs: 4200,
  buttonDelayMs: 3000
},
```

O texto entre colchetes é um marcador, não uma sugestão de mensagem. Não remova as vírgulas que separam as propriedades e mantenha os tempos técnicos atuais.

A mensagem do túnel deve continuar exatamente **“Parece que tem alguma coisa naquela direção. Vamos ver?”** e o botão deve continuar **“Sim”**, conforme a decisão aprovada. Esses campos existem em `experienceContent.tunnel`, mas não devem ser alterados nesta personalização.

Outras frases curtas que aparecem como títulos de cena, instruções e rótulos estão diretamente em `index.html`, não em `content.js`. Para uma simples troca de foto, música, mensagem inicial ou carta, não é necessário mexer nesse HTML.

## 6. Carta final

Em `experienceContent.letter`, as propriedades atuais são `title`, `paragraphs` e `endingDelayMs`.

- `title`: título apresentado na folha.
- `paragraphs`: array de parágrafos. Cada item do array vira um parágrafo separado.
- `endingDelayMs`: tempo em milissegundos entre a ação “Concluir leitura” e o início do encerramento. O valor atual de 8000 equivale a oito segundos e é temporário, ainda depende da decisão do responsável.

Exemplo de estrutura — **EXEMPLO FICTÍCIO**, não é uma carta real:

**Antes:**

```js
letter: {
  title: "[Título da carta pendente]",
  paragraphs: ["[O texto completo da carta será fornecido pelo responsável.]"],
  endingDelayMs: 8000
}
```

**Depois (exemplo fictício):**

```js
letter: {
  title: "[TÍTULO FICTÍCIO DE EXEMPLO]",
  paragraphs: [
    "[PRIMEIRO PARÁGRAFO FICTÍCIO. Substitua pelo texto aprovado.]",
    "[SEGUNDO PARÁGRAFO FICTÍCIO. Este será exibido em outro parágrafo.]",
    "[TERCEIRO PARÁGRAFO FICTÍCIO.]"
  ],
  endingDelayMs: 8000
}
```

Para inserir uma quebra de linha dentro do mesmo parágrafo, use `\n` na string. O estilo da carta preserva quebras de linha com `white-space: pre-wrap`. Para iniciar um novo parágrafo, prefira adicionar outro item ao array `paragraphs`.

A folha tem uma área de leitura com rolagem interna (`.letter-paper`). Uma carta comprida continua dentro do papel, e a pessoa pode rolar a área sem remover os controles essenciais da cena. Não apague o contêiner da carta no HTML; altere somente o texto no array.

Não altere `endingDelayMs` sem decidir conscientemente o tempo desejado. O valor atual é um placeholder técnico, não uma decisão final do responsável.

## 7. Arquivos de lógica: não modificar para personalização

| Arquivo | Responsabilidade |
|---|---|
| `index.html` | Estrutura das cenas, elementos interativos e única tag de áudio |
| `js/app.js` | Inicializa a experiência e conecta os módulos |
| `js/scenes.js` | Controla troca de cenas, foco e estados de transição |
| `js/opening.js` | Fade-in e primeira interação da abertura |
| `js/tunnel.js` | Vinheta, luz e avanço do túnel |
| `js/memories.js` | Carrega fotos, monta molduras, navegação e swipe |
| `js/audio.js` | Controla o único elemento de áudio compartilhado |
| `js/player.js` | Interface do player, playlist, volume e progresso |
| `js/letter.js` | Caixa, envelope, carta e encerramento |
| `js/motion.js` | Durações e preferência de movimento reduzido |
| `css/*.css` | Identidade visual, layout, animações e responsividade |

Para conteúdo pessoal, use `js/content.js` e as pastas `assets/photos/`, `assets/music/` e `assets/covers/`. Não crie uma nova tag de áudio, não altere os eventos da galeria e não mova os elementos da estrutura HTML para trocar conteúdo.

## 8. Erros comuns e como resolver

| Problema | Causa provável | Como corrigir |
|---|---|---|
| Fotografia não aparece | Nome ou caminho incorreto | Confira o nome e `src`, incluindo maiúsculas/minúsculas |
| Funciona no computador, mas não em outro | Diferença entre maiúsculas e minúsculas no caminho | Use exatamente o mesmo nome do arquivo no Linux/servidor |
| Música fica pendente | `src` vazio ou caminho não local | Confira `assets/music/` e a propriedade `src` |
| Música não reproduz | Codec não suportado, arquivo danificado ou bloqueio de autoplay | Teste MP3 válido, confira o console e use play manual |
| Capa não aparece | Caminho inválido ou imagem não reconhecida | Confira `cover` e teste JPEG/WebP/PNG |
| Página não inicia após editar | Vírgula, aspas ou chave ausente | Revise o trecho e o console do navegador |
| Nova memória não aparece | Objeto colado fora do array ou vírgula ausente | Confirme que o objeto está entre `[` e `]` e separado dos demais por vírgula |
| Texto aparece com `\n` literal | Barra invertida duplicada ou string mal escrita | Use `\n` dentro da string ou crie outro item em `paragraphs` |
| Alteração não aparece | Arquivo não salvo ou cache do navegador | Salve e recarregue com Ctrl+Shift+R |

### Regras simples de JavaScript

- Cada propriedade de um objeto é separada por vírgula.
- Cada objeto de um array é separado por vírgula.
- Textos precisam estar entre aspas simples ou duplas; mantenha o padrão com aspas duplas do arquivo.
- Não coloque vírgula depois do último item se estiver mantendo sintaxe JSON estrita; em JavaScript a vírgula final é aceita, mas siga o estilo do arquivo.
- Não use o mesmo `id` em duas memórias ou duas faixas.
- Caminhos são relativos à raiz da aplicação, como `assets/photos/foto.jpg`.

## 9. Como conferir se deu certo

Depois de salvar `js/content.js`:

1. Confirme que o arquivo de mídia realmente está na pasta esperada.
2. Confirme que o texto ou caminho no conteúdo corresponde exatamente ao nome do arquivo.
3. Mantenha o servidor HTTP em execução.
4. Atualize `http://localhost:8000/` com Ctrl+Shift+R.
5. Percorra a homenagem até a memória, player ou carta que editou.
6. Abra o console do navegador (F12) e procure erros de sintaxe, carregamento de imagem ou mídia.
7. Teste novamente em celular retrato/paisagem e notebook.

Para conferir apenas a sintaxe JavaScript:

```bash
node --check js/content.js
```

Para a verificação estrutural do projeto:

```bash
python3 scripts/validate_project.py
```

## 10. Como recuperar uma edição incorreta

A forma mais simples é restaurar a cópia de segurança que você fez antes de começar:

```bash
cp js/content.js.backup js/content.js
```

Se você já salvou uma alteração errada, mas ainda não a registrou em commit, e quer voltar ao último conteúdo commitado:

```bash
git restore js/content.js
```

Esse comando descarta as alterações não commitadas desse arquivo. Use-o somente se realmente quiser perder essas alterações.

Se você já registrou um commit com conteúdo e quer recuperar uma versão anterior, primeiro consulte o histórico:

```bash
git log --oneline -- js/content.js
```

Depois copie a versão desejada de um commit específico para o arquivo:

```bash
git restore --source=HASH_DO_COMMIT -- js/content.js
```

Substitua `HASH_DO_COMMIT` pelo identificador real exibido pelo Git. Confira o arquivo antes de salvar um novo commit. Não use `git reset --hard` para resolver erros simples de conteúdo.

## 11. Lista de conferência antes de considerar a personalização pronta

- [ ] `js/content.js` continua com sintaxe válida.
- [ ] Cada `id` de memória e faixa é único.
- [ ] Cada fotografia cadastrada existe em `assets/photos/`.
- [ ] Cada áudio cadastrado existe em `assets/music/`.
- [ ] Cada capa cadastrada existe em `assets/covers/`.
- [ ] A mensagem e o rótulo inicial são os definitivos aprovados.
- [ ] A mensagem do túnel e o botão “Sim” permanecem intactos.
- [ ] A carta foi fornecida/aprovada e os parágrafos estão na ordem correta.
- [ ] O teste do player foi feito manualmente no navegador de destino.
- [ ] A experiência foi conferida em celular retrato, celular paisagem e notebook.

Em caso de dúvida, não altere os módulos de lógica para tentar corrigir o conteúdo. Faça uma cópia de `content.js`, confira o caminho e a sintaxe e consulte a documentação da arquitetura.
