# Incident Lab — Logs & Incident Investigation

Projeto de portfólio: ferramenta CLI pequena para analisar logs JSON Lines, correlacionar eventos por `request_id`, filtrar ocorrências e gerar um relatório Markdown de investigação.

> Os logs incluídos são sintéticos e destinados a estudo. A ferramenta auxilia a investigação, mas não determina automaticamente a causa raiz.

## O que demonstra

- Leitura e validação de logs JSONL
- Análise por severidade e serviço
- Correlação de eventos por ID de requisição
- Filtros textuais para procurar evidências
- Timeline de eventos e relatório de investigação
- Testes unitários com `unittest`

## Requisitos

Python 3.10+ (sem dependências externas).

## Uso

```bash
# Resumo dos logs
python src/investigator.py samples/app-logs.jsonl --summary

# Investigar uma requisição específica e salvar Markdown
python src/investigator.py samples/app-logs.jsonl --request-id req-a17 --output reports/req-a17.md

# Buscar palavra/frase nos campos de todos os eventos
python src/investigator.py samples/app-logs.jsonl --contains timeout
```

## Exemplo de investigação

O `req-a17` tem eventos correlacionados em `checkout` e `inventory`. A timeline registra timeout no serviço de inventário e erro 503 no checkout. Isso é uma **hipótese de causa**, não conclusão: confirme com métricas, estado da dependência e registros do banco antes de documentar a causa raiz.

## Testes

```bash
python -m unittest discover -v
```

## Fluxo de investigação sugerido

1. Defina impacto e janela temporal a partir do ticket.
2. Correlacione logs pelo request/trace ID.
3. Compare com requisições bem-sucedidas.
4. Registre evidências, hipótese e causa raiz confirmada (se confirmada).
5. Documente mitigação, impacto e ações preventivas.

## Estrutura

```text
incident-lab/
├── README.md
├── src/investigator.py
├── samples/app-logs.jsonl
└── tests/test_investigator.py
```

## Próximas evoluções

- Parse de timestamps e filtro por intervalo
- Redação de dados sensíveis em logs
- Exportar resumo JSON
- Dashboard local e integração com alertas
- Exemplos de incidentes com postmortem (sem dados reais)

## License
MIT — veja `LICENSE`.
