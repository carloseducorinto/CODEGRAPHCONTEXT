# CodegraphContext

Projeto demo que valida o **CodeGraphContext (CGC)** como servidor MCP no Cursor. Inclui uma API FastAPI de frete, cotação, envio e pedido — usada tanto como código de referência quanto ambiente de teste do MCP.

## O que é

- **API demo:** endpoints REST para Freight, Quote, Shipment e Order (camadas API → Services → Repository → Store em memória).
- **POC do CodeGraph MCP:** validação do servidor que indexa o código em grafo (Neo4j) e expõe ferramentas para análise de callers, callees, impacto e arquitetura.

## Stack

| Componente | Tecnologia |
|------------|------------|
| API | FastAPI |
| Testes | pytest, pytest-cov, httpx |
| Grafo | Neo4j 5.21 (Docker) |
| MCP | CodeGraphContext (`cgc`) |

## Pré-requisitos

- Python 3.x com venv
- Docker (para Neo4j)
- CodeGraphContext instalado no venv

## Como rodar

### 1. Dependências

```bash
pip install -r requirements.txt
```

### 2. Neo4j

```bash
docker compose up -d
```

### 3. API

```bash
python main.py
# ou
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

API em `http://localhost:8000` (docs em `/docs`).

### 4. Testes

```bash
pytest
# com cobertura
pytest --cov
```

## Estrutura

```
CodegraphContext/
├── api/           # Rotas HTTP (/freight, /quote, /shipment, /order)
├── models/        # Modelos Pydantic
├── repository/    # Repositórios e store em memória
├── services/      # Lógica de negócio
├── utils/         # scoring, pricing, validation, formatters
├── tests/         # pytest
├── main.py        # Entry point FastAPI
└── docker-compose.yml
```

## CodeGraph MCP

O MCP está configurado em `.cursor/mcp.json`. Para indexar o repositório e usar as ferramentas (`find_code`, `analyze_code_relationships`, etc.), consulte:

- [`.cursor/MCP_CODEGRAPH_README.md`](.cursor/MCP_CODEGRAPH_README.md) — objetivo e uso
- [DOCUMENTACAO_POC_CODEGRAPHCONTEXT.md](DOCUMENTACAO_POC_CODEGRAPHCONTEXT.md) — documentação completa do POC
- [ARCHITECTURE.md](ARCHITECTURE.md) — mapa de arquitetura gerado via CGC
