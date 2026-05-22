# CRM para agência de marketing

Sistema CRM (Customer Relationship Management) genérico ideal para uma agência de marketing, operado por linha de comando.

O diagrama de classes do projeto está disponível em [UML](UML.pdf).

## Utilização

```bash
uv run crm [-h] {usuario,cliente,campanha,oportunidade,avaliacao} ...
uv run crm usuario add --nome NOME --email EMAIL --senha SENHA --tipo {vendedor,gerente}
uv run crm cliente add --vendedor-id ID --nome NOME --email EMAIL --telefone TELEFONE --cidade CIDADE --valor-potencial VALOR_POTENCIAL
uv run crm cliente search [--cidade CIDADE] [--valor-min VALOR_MIN] [--valor-max VALOR_MAX] [--inicio DATA_INICIO] [--fim DATA_FIM]
uv run crm campanha add --gerente-id ID --titulo TITULO --descricao DESCRICAO --inicio DATA_INICIO --fim DATA_FIM --orcamento ORCAMENTO
uv run crm oportunidade add --vendedor-id ID --cliente-id ID [--campanha-id ID] --descricao DESCRICAO --inicio DATA_INICIO --fim DATA_FIM
uv run crm oportunidade search [--cidade CIDADE] [--valor-min VALOR_MIN] [--valor-max VALOR_MAX] [--inicio DATA_INICIO] [--fim DATA_FIM]
uv run crm oportunidade approve --gerente-id ID --oportunidade-id ID
uv run crm oportunidade reject --gerente-id ID --oportunidade-id ID
uv run crm avaliacao add --autor-id ID --oportunidade-id ID --nota NOTA --comentario COMENTARIO
```

Formato da data: `YYYY-MM-DD` (ISO).

## Exemplos

```bash
uv run crm usuario add --nome "Ana Silva" --email ana@example.com --senha "Segura123" --tipo gerente
uv run crm usuario add --nome "Bruno Lima" --email bruno@example.com --senha "Comercial123" --tipo vendedor
uv run crm cliente add --vendedor-id 2 --nome "Pref. de Florianópolis" --email flop@gov.br --telefone "48912345678" --cidade "Florianópolis" --valor-potencial 50000
uv run crm campanha add --gerente-id 1 --titulo "Black Friday" --descricao "Campanha anual" --inicio 2026-11-01 --fim 2026-11-30 --orcamento 120000
uv run crm oportunidade add --vendedor-id 14 --cliente-id 6 --campanha-id 1 --descricao "Proposta de mídia paga" --inicio 2026-11-05 --fim 2026-11-07
uv run crm oportunidade approve --gerente-id 1 --campanha-id 1
uv run crm avaliacao add --autor-id 1 --oportunidade-id 1 --nota 9 --comentario "Excelente proposta"
uv run crm cliente search --min-valor 30000
```

## Requisitos

[X] Usuários possuem nome, e-mail, senha, e tipo (gerente ou vendedor).
[X] Usuários não podem ser cadastrados com uma senha que contenha o próprio nome.
[X] Clientes possuem nome, e-mail, telefone, cidade, valor potencial, e status (???).
[X] Clientes são cadastrados por vendedores.
[X] Campanhas possuem título, descrição, data de início e fim, e orçamento.
[X] Campanhas são cadastradas por gerentes.
[X] Oportunidades de venda são cadastradas por vendedores, e associadas a um cliente e uma campanha.
[X] Oportunidades de venda tem o período da campanha validado contra os períodos de outras campanhas do mesmo cliente.
[X] Oportunidades de venda são avaliadas por gerentes.
[X] Clientes e oportunidades de venda podem ser buscados em termos de: cidade, faixa de valor potencial, e disponibilidade num período.
[X] Após o fechamento de uma oportunidade de venda, o gerente e cliente podem avaliar com uma nota de 1 a 10 e um comentário.

---

[X] Implementação em Python.
[X] Interface gráfica ou terminal: implementado como terminal, em linha de comando.
[X] Uso de programação orientada a objetos.
[X] Persistência de dados.
[ ] Diagrama de classes.
[ ] Código bem organizado: a ser avaliado pelo professor 😬
