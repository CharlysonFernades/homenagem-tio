# Manifesto de entrega para auditoria — Etapa 01

## Identificação

- Projeto: Homenagem Memorial (`CharlysonFernades/homenagem-tio`).
- Etapa: 01 — Fundação.
- Branch local: `feat/base-fundacao`.
- Base histórica: `ec770054c1818035d3c41d7805a515fb19a72110`.
- Identidade Night: aprovada expressamente pelo responsável; preservar sem alterações unilaterais.
- GitHub Actions: não implementado; depende de decisão específica.

## Histórico local anterior a esta rodada

1. `37635ebdffb5a3d5b45fc153dd5b57c9ff54eddd` — `feat: construir fundação visual Night`.
2. `8fadde545f32cf099ca24a0d121a9e290521f5f0` — `docs: registrar entrega e aprovação visual da Etapa 01`.
3. `f73610322ec1e9546ab68fac85b2c29056b2af6c` — `docs: preparar manifesto de auditoria da Etapa 01`.
4. `5a116cebfe9bde14c413ea3ff3f633e347defcfd` — `docs: finalizar registro de testes e auditoria da Etapa 01`.
5. `0f7eaf275268b9befc9fcf9728d0c8d359e1ba7a` — `test: adicionar reteste HTTP e verificações estáticas`.
6. O commit de documentação desta rodada atualiza este manifesto, o changelog e o relatório de reteste; o SHA final está identificado no histórico local entregue.

### Limite do histórico

A cópia recebida permanece shallow no commit de fundação. Esta rodada não reescreve histórico, não remove `.git/shallow`, não faz fetch e não movimenta referências remotas. O apontamento AUD-ET01-003 continua pendente, conforme a autorização do responsável.

## Estrutura de projeto

```text
homenagem-tio/
├── index.html
├── README.md
├── CHANGELOG.md
├── .gitignore
├── requirements-test.txt
├── requirements-weasyprint.txt
├── css/style.css
├── js/app.js
├── js/content.js
├── scripts/
│   ├── test_http_playwright.py
│   ├── test_inline_complement.py
│   └── test_weasyprint_static.py
├── assets/{photos,music,covers,fonts,decorations}/
└── docs/
    ├── GUIA-DE-EDICAO.md
    ├── ETAPA-01-FUNDACAO.md
    ├── ENTREGA-AUDITORIA-ETAPA-01.md
    └── RELATORIO-RETESTE-ETAPA-01.md
```

## Entrega e evidências

- Código-fonte sem `.git`: pacote separado.
- Workspace completo: inclui histórico Git local, com o limite shallow preservado.
- Evidências: scripts, JSON, logs, relatório de reteste, capturas da prévia Night já aprovada e captura do complemento de foco por teclado.
- Relatórios de execução: `test-results/http/http-playwright-results.json`, `test-results/inline-complement/inline-complement-results.json`, `test-results/inline-complement/contrast-matrix.csv` e `test-results/weasyprint-static/weasyprint-results.json`.
- Não há captura de execução Chromium via URL HTTP nesta rodada porque a navegação foi bloqueada no ambiente. Não identificar captura `page.set_content` como HTTP.

## Estado dos achados

| Apontamento | Estado após esta rodada |
|---|---|
| AUD-ET01-002 — integração HTTP real | **Pendente**: script criado; curl retornou 200; Chromium bloqueado com `ERR_BLOCKED_BY_ADMINISTRATOR`; sem prova de módulos carregados via navegador |
| Teste de edição dos tokens | **Pendente**: automatizado no script HTTP, mas não executado porque a navegação foi bloqueada |
| AUD-ET01-003 — histórico shallow | **Pendente**: nenhuma tentativa de completar/regravar histórico ou alterar remoto |
| AUD-ET01-004 — árvore README | Corrigido: `docs/ENTREGA-AUDITORIA-ETAPA-01.md` consta na árvore |
| AUD-ET01-005 — ZIP fonte separado | Corrigido: pacote sem `.git` gerado |
| Teclado e âncoras | Complemento `page.set_content` aprovado; execução integrada HTTP pendente |
| Contraste | 65 amostras em complemento Chromium; todas acima de 4,5:1; menor 4,55:1 |
| WeasyPrint | Renderização estática produzida e identificada como não funcional |

## Regras de escopo

- Nenhuma alteração na `main`.
- Nenhum fetch, push, PR, merge ou alteração remota.
- Nenhuma mudança da identidade Night.
- Nenhum recurso das etapas futuras.
- Etapa 02 permanece bloqueada.

O relatório integral de auditoria independente referido pelo responsável não estava disponível como arquivo nesta sessão; este manifesto e o reteste seguem os apontamentos detalhados na autorização de correção. Consulte `docs/RELATORIO-RETESTE-ETAPA-01.md` para comandos, versões, resultados e limitações completas.
