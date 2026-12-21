# Fluxo da experiência narrativa

## Sequência oficial

```text
Abertura
  └─ primeira interação válida → tentativa de áudio + Túnel
       └─ botão literal “Sim” → luz expande / transição branca → Memórias
            └─ navegação anterior/próxima e swipe
                 └─ concluir a última memória → Caixa
                      └─ abrir caixa → Envelope
                           └─ abrir envelope → Carta
                                └─ concluir leitura → pausa configurável → desaparecimento suave → Fim
```

## Estados e eventos

| Estado | Conteúdo/controle | Evento que avança | Próximo estado |
|---|---|---|---|
| `opening` | Mensagem inicial configurável e botão provisório claramente marcado | Clique/toque/Enter no botão | `tunnel` |
| `tunnel` | Mensagem exata “Parece que tem alguma coisa naquela direção. Vamos ver?” e botão “Sim” | Clique/toque/Enter em “Sim” | `memories` |
| `memories` | Uma fotografia por vez, título/legenda dentro da moldura, anterior/próxima e swipe | `Concluir memórias` no último item | `keepsake` |
| `keepsake` | Caixa com acabamento de madeira | `Abrir caixa` | `envelope` |
| `envelope` | Envelope Vintage independente | `Abrir envelope` | `letter` |
| `letter` | Folha centralizada, texto editável e rolagem interna | `Concluir leitura` | `ending` após a pausa configurada e fade |
| `ending` | Apenas luz que diminui e interface desaparecendo; foco permanece na superfície da cena, sem mensagem ou controle adicional | Nenhum | Experiência concluída |

## Abertura

A mensagem inicial é conteúdo pendente. O botão também está marcado como pendente até que o responsável forneça o rótulo final. O fade parte de quase invisível; o botão aparece aproximadamente três segundos após o término do fade. A primeira interação com o botão solicita a reprodução da primeira faixa configurada e inicia o túnel. O bloqueio de autoplay não impede a navegação.

## Túnel

As bordas escurecem em vinheta enquanto a luz central cresce e se aproxima durante aproximadamente 4,8 segundos. A mensagem e o botão aparecem quando a luz está presente. Os textos aprovados são literais e não configuráveis: “Parece que tem alguma coisa naquela direção. Vamos ver?” e “Sim”. Ao confirmar, a luz cresce até uma transição clara e o fluxo continua nas memórias.

## Memórias

A galeria é um array configurável. A prévia contém quatro itens vazios identificados como placeholders, sem fotografia fictícia. A quantidade final permanece sob decisão do responsável. Anterior/próxima respeitam limites; swipe horizontal funciona apenas quando supera o limiar do gesto e não captura rolagem vertical. No último item, a ação passa a ser `Concluir memórias`.

## Caixa e envelope

A caixa aparece somente após a conclusão da galeria. Abrir a caixa executa sua animação e leva a uma cena separada do envelope. Abrir o envelope executa outra animação antes da folha da carta. Os dois momentos usam acabamento Vintage localizado.

## Carta e encerramento

O título e o conteúdo da carta são fornecidos pelo responsável; ambos começam como placeholders. A folha pode rolar internamente quando o texto excede a área disponível. A pessoa sinaliza que terminou usando `Concluir leitura`; depois disso ocorre uma pausa e a iluminação desaparece gradualmente. O tempo atualmente configurado em `js/content.js` é provisório (8 segundos) e precisa ser confirmado pelo responsável antes do aceite final. Não há epílogo adicional nem botão de reinício.

## Player durante o fluxo

O mini-player permanece fixo nas cenas. O painel expandido pode ser aberto/recolhido sem reiniciar o áudio. Toda a experiência usa o elemento único `#shared-audio`. A reprodução real depende do fornecimento de arquivos locais aprovados.

## Ritmo e continuidade das transições

A entrada/saída padrão das cenas usa uma sobreposição de opacidade e deslocamento muito sutil: a cena seguinte começa a aparecer enquanto a anterior termina de desaparecer. O movimento de entrada geral dura aproximadamente 820 ms; a classe de entrada permanece durante até 1,2 s para permitir que elementos internos terminem de se apresentar sem serem interrompidos.

Abertura: o texto surge ao longo de 4,2 s com opacidade e deslocamento; o botão surge 3 s após o fim desse fade, com uma acomodação curta. Túnel: a vinheta aprofunda e a luz se aproxima por 4,8 s; no avanço, a luz cresce enquanto um overlay branco aumenta de opacidade, evitando animar cor e sombras de uma superfície enorme. Memórias: cada moldura entra com um pequeno deslocamento/rotação de assentamento e a imagem faz uma transição curta; controles continuam imediatos. Caixa: a tampa abre por 4,8 s com uma elevação, ultrapassagem discreta e assentamento. Envelope: a aba abre por 2,8 s e a folha começa a subir após 320 ms, terminando em aproximadamente 4,2 s. Carta: a folha aparece em cerca de 1,2 s, com seus controles surgindo logo depois. Player: o painel flutua acima do mini-player, abrindo/recolhendo por opacidade e transformações em aproximadamente meio segundo. Encerramento: luz, carta e interface desaparecem por opacidade/transformação durante aproximadamente 4,8 s.

Esses tempos descrevem os movimentos principais; não tornam os botões inativos durante a animação. Com movimento reduzido, o CSS aplica duração de 1 ms e os tempos de espera JavaScript são encurtados.
