## Guia de personalização e preparação GitHub — 21/12/2026

- Expandido `docs/GUIA-DE-EDICAO.md` com os nomes e tipos reais das propriedades de `js/content.js`, exemplos fictícios identificados, instruções para fotos/músicas/capas/carta, erros comuns, teste local e recuperação de alterações.
- Expandido `docs/GUIA-DO-PLAYER.md` com o ciclo da instância única `<audio>`, cadastro e ordenação da playlist, caminhos locais e limitações de formatos/codec.
- Atualizado `docs/ARQUITETURA.md` para registrar as regras reais de personalização e suporte a mídia baseado no navegador.
- Atualizado README com um caminho rápido para personalização e links para os guias.
- A tentativa normal de `git fetch --unshallow origin` não pôde completar devido à falha DNS para `github.com`; `.git/shallow` foi preservado sem alteração. Nenhum push foi realizado.
- Registrado `docs/STATUS-PUBLICACAO-GITHUB.md` com os ponteiros remotos consultados, o bloqueio do transporte Git e o procedimento seguro para retomar a publicação.

# Changelog

## Refinamento de animações — 21/12/2026

- Suavizadas as entradas/saídas de cena com crossfade e curvas dedicadas; corrigida a remoção prematura da classe `is-entering`.
- Removido blur animado da abertura e do túnel; a expansão final do túnel usa overlay branco por opacidade.
- Refinados os movimentos da galeria, caixa, envelope, carta, player e encerramento com transformações e opacidade.
- O player expandido abre como painel flutuante e recolhe sem transição de altura.
- Removido o reflow forçado da galeria; simplificados filtros/sombras estáticos do conjunto Vintage.
- Reduzida a expansão máxima da luz do túnel de 36 para 18 e removida a sombra externa ampliada; removido o `backdrop-filter` do player para diminuir custo de composição.
- Adicionados `scripts/test_motion_refinement.py` e verificações de movimento normal ao teste Playwright HTTP.
- Evidências e limitações registradas em `docs/REFINAMENTO-ANIMACOES.md`.

Alterações relevantes do projeto, organizadas por etapa.

## Etapa 01 — Fundação

- Criada a estrutura HTML semântica em português brasileiro.
- Criada a prévia visual da identidade Night, com estudo de iluminação, paleta, tipografia e superfícies.
- Identidade visual Night aprovada expressamente pelo responsável após avaliação da prévia.
- Criada a base de estilos responsivos para celular retrato/paisagem e notebook.
- Separados os dados configuráveis da paleta (`js/content.js`) da lógica de montagem (`js/app.js`).
- Criados README, guia de edição e registro dos testes da etapa.
- Reservados diretórios para os assets que serão fornecidos pelo responsável.
- Não foram adicionadas funcionalidades das etapas seguintes, conteúdo pessoal, dependências externas ou automação de CI.

## Correções pós-auditoria — Etapa 01

- Adicionado `tabindex="-1"` ao `main#conteudo` para permitir foco após ativar o skip link.
- Atualizado README com a árvore completa, incluindo `docs/ENTREGA-AUDITORIA-ETAPA-01.md`, scripts de teste e instruções reproduzíveis.
- Criado teste Playwright via URL HTTP real, com verificação dos módulos ES originais, recursos, viewports, console, teclado e edição/restauração de token.
- Criado teste complementar `page.set_content` para teclado, âncoras, foco e matriz de contraste.
- Criado renderizador WeasyPrint separado, classificado somente como teste estático.
- Adicionados requisitos exclusivos do ambiente de teste e `.gitignore` para resultados locais.
- Identificada limitação: Chromium do ambiente foi bloqueado ao acessar `http://localhost:8000/` (`ERR_BLOCKED_BY_ADMINISTRATOR`). AUD-ET01-002 e o teste de edição por HTTP permanecem pendentes de execução em ambiente autorizado.
- Identidade Night e módulos funcionais do site não foram alterados.

## Etapas 02–07 — Experiência completa (implementação local)

- Implementada abertura configurável com fade-in, atraso do botão e solicitação de início do áudio na primeira interação válida.
- Implementado túnel com vinheta, aproximação da luz durante aproximadamente 4,8 s e textos literais aprovados.
- Implementada galeria de dados variáveis, moldura Polaroid, anterior/próxima, limites, teclado e swipe.
- Implementado controlador compartilhado do áudio com uma única tag `<audio>`, mini-player persistente, painel expandido, playlist, volume, progresso e avanço automático quando há arquivo seguinte.
- Selecionar uma faixa na playlist agora seleciona e tenta reproduzir imediatamente a mesma instância de áudio; placeholders continuam sem reprodução e informam que o arquivo está pendente.
- Reforçado o início musical para localizar uma faixa configurada mesmo quando a posição atual da playlist está vazia, sem recarregar a mesma origem duas vezes.
- Adicionado fallback visual acessível para foto com caminho inválido, sem substituir conteúdo por imagem fictícia.
- Implementada caixa de madeira, envelope em animação separada, carta Vintage com rolagem interna e encerramento suave.
- Mantida a identidade Night aprovada e o acabamento Vintage localizado.
- Criada documentação autossuficiente de arquitetura, edição de conteúdo, fluxo narrativo e player.
- Criado teste funcional Playwright da experiência completa por HTTP com Chromium; execução neste ambiente bloqueada por política de navegação local (`ERR_BLOCKED_BY_ADMINISTRATOR`), sem ser declarada aprovada.
- Os resultados da validação HTTP da Etapa 01 executada pelo responsável em 21/12/2026 foram registrados com sua origem declarada; não foram atribuídos a esta experiência completa.
- Permanecem placeholders para textos, fotos, músicas, capas e carta não fornecidos. O teste de reprodução com mídia real aguarda arquivos aprovados.
- Nenhum GitHub Actions, framework, dependência de runtime, push, PR, merge ou publicação foram adicionados/executados.
