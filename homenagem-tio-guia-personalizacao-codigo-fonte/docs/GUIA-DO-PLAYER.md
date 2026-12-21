# Guia do player musical

Este documento explica como personalizar as faixas e capas do player usando os arquivos reais do projeto. Para adicionar ou remover conteúdo, edite `experienceContent.playlist` em `js/content.js` e coloque os arquivos nas pastas `assets/`. Não é necessário modificar `js/audio.js` ou `js/player.js` para uma troca normal de músicas.

## 1. Arquitetura: uma única instância de áudio

O `index.html` contém exatamente um elemento:

```html
<audio id="shared-audio" preload="none"></audio>
```

`js/app.js` localiza esse elemento uma única vez e entrega a mesma referência a `createAudioController()` em `js/audio.js`. O controlador guarda o estado da faixa ativa e é a única parte do projeto que chama operações de mídia.

`js/player.js` é somente a interface: apresenta título, artista, capa, estado, playlist, play/pause, faixa anterior/próxima, volume e progresso. A primeira interação válida da abertura também solicita reprodução por esse mesmo controlador. Mudar de cena, abrir/recolher o painel ou usar controles não cria outro elemento de áudio.

**Não adicione outra tag `<audio>`, não use `new Audio()` e não altere o `src` da mídia diretamente em outros módulos.**

## 2. Onde ficam os arquivos

| Tipo | Pasta | Exemplo de caminho relativo |
|---|---|---|
| Áudio | `assets/music/` | `assets/music/faixa-exemplo-01.mp3` |
| Capa | `assets/covers/` | `assets/covers/capa-exemplo-01.jpg` |

Os nomes dos arquivos e os caminhos em `content.js` devem corresponder exatamente, incluindo maiúsculas e minúsculas. Mantenha os assets no próprio projeto e use caminhos relativos à raiz, não URLs de streaming.

## 3. Estrutura real de uma faixa

Em `js/content.js`, o array `experienceContent.playlist` utiliza estas propriedades:

```js
{
  id: "track-01",
  title: "[Nome da faixa pendente]",
  artist: "[Artista pendente]",
  src: "",
  cover: ""
}
```

- `id`: identificador exclusivo da faixa. Não repita em outro item.
- `title`: nome da música apresentado no player.
- `artist`: artista/intérprete apresentado no player.
- `src`: caminho para o arquivo de áudio dentro de `assets/music/`.
- `cover`: caminho para a imagem da capa dentro de `assets/covers/`.

Exemplo de preenchimento — **EXEMPLO FICTÍCIO**, não representa música real nem arquivo fornecido:

```js
{
  id: "track-01",
  title: "[NOME FICTÍCIO DA FAIXA]",
  artist: "[ARTISTA FICTÍCIO]",
  src: "assets/music/faixa-exemplo-01.mp3",
  cover: "assets/covers/capa-exemplo-01.jpg"
}
```

O texto fictício entre colchetes deve ser substituído somente por informações que o responsável fornecer/aprovar.

## 4. Adicionar, remover e ordenar faixas

O controlador percorre o array; a lógica não define um índice máximo fixo.

### Adicionar

1. Copie o arquivo de áudio para `assets/music/`.
2. Copie a capa correspondente para `assets/covers/`.
3. Copie um objeto de faixa em `experienceContent.playlist`.
4. Dê um `id` novo e exclusivo.
5. Preencha `title`, `artist`, `src` e `cover`.
6. Confira vírgulas entre os objetos.
7. Salve e atualize o navegador.

### Remover

Remova o objeto inteiro da faixa de dentro do array. Se o arquivo não for utilizado em outro lugar, ele pode ser removido da pasta correspondente depois de confirmar que não há outra referência.

### Mudar a ordem

Mova o objeto inteiro para a posição desejada dentro do array. A ordem visual da playlist e a sequência de avanço automático seguem a ordem do array.

O planejamento original define uma playlist inicial de duas a quatro faixas. O código não depende de exatamente duas ou quatro posições. Faça alterações com cuidado e teste a sequência completa depois de editar.

## 5. Formatos de áudio e navegador

O controlador `js/audio.js` não possui uma lista de extensões permitidas e não converte arquivos. Ele resolve `src` como URL relativa à página e aceita somente protocolos HTTP/HTTPS da mesma origem do site. Uma URL externa ou de streaming não é aceita como arquivo da playlist.

A reprodução depende do navegador conseguir decodificar o formato e o codec. Para reduzir problemas de compatibilidade, prefira arquivos MP3 (`.mp3`) codificados em MP3. WAV, OGG/Opus e M4A/AAC podem funcionar dependendo do navegador e do codec específico; o projeto não garante todas as combinações. Não basta mudar a extensão do nome: o conteúdo do arquivo precisa estar realmente codificado naquele formato.

O servidor HTTP deve entregar o tipo MIME adequado. O servidor simples do Python reconhece extensões comuns automaticamente. Se o navegador indicar erro de mídia, confira se o arquivo toca fora do projeto e teste um MP3 válido.

## 6. Formatos de capa

`js/player.js` atribui `track.cover` ao `src` de um elemento HTML `<img>`. O projeto não converte nem valida uma lista própria de extensões. Prefira JPEG (`.jpg`/`.jpeg`), WebP (`.webp`) ou PNG (`.png`) reconhecidos pelo navegador.

Se a imagem não carregar ou tiver largura natural zero, o player oculta a imagem quebrada e mostra o placeholder gráfico. Use dimensões razoáveis e evite capas desnecessariamente grandes.

## 7. Como testar depois do cadastro

1. Na raiz do projeto, inicie `python3 -m http.server 8000`.
2. Abra `http://localhost:8000/`.
3. Aguarde a mensagem inicial e acione o botão da abertura. Esse gesto oferece a primeira oportunidade de reprodução permitida pelo navegador.
4. Expanda o player pelo botão “Playlist”.
5. Confira o nome da faixa, artista e capa.
6. Teste play/pause, volume, barra de progresso e seleção de outra faixa.
7. Teste anterior/próxima e o avanço automático com arquivos válidos.
8. Troque de cena e confirme que a música continua sem reiniciar.
9. Conclua a homenagem e confirme que o áudio é pausado no encerramento.

Se o navegador bloquear autoplay, isso não deve interromper a experiência: inicie manualmente pelo controle de reprodução. Se um campo `src` estiver vazio, o item aparece como pendente, e o botão de reprodução fica desabilitado. Se o caminho estiver preenchido mas for inválido, o status informa o problema.

## 8. O que não alterar

Para personalizar faixas, não é necessário modificar:

- `index.html`: contém a única tag `<audio>` e a estrutura do player.
- `js/audio.js`: controla seleção, reprodução, pausa, volume, progresso, avanço e parada.
- `js/player.js`: apresenta a interface e envia comandos ao controlador.
- `js/app.js`: cria a instância compartilhada e conecta os módulos.

Altere somente `js/content.js` e os arquivos correspondentes em `assets/music/` e `assets/covers/`. Consulte também `GUIA-DE-EDICAO.md` para backup, edição dos demais conteúdos e recuperação de alterações incorretas.
