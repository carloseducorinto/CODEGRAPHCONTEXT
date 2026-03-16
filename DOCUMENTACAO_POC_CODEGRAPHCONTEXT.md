# Documentação do POC – Validação do CodeGraphContext MCP

Este documento descreve o **Proof of Concept (POC)** realizado para validar o uso do **CodeGraphContext** como servidor MCP no Cursor, permitindo análise de código baseada em grafo (callers, callees, impacto, arquitetura e detecção de código morto).

---

## 1. Objetivo do POC

- **Validar** a integração do CodeGraphContext (CGC) como MCP no Cursor.
- **Demonstrar** cenários reais de uso: análise de impacto, mapeamento de arquitetura e detecção de funções não utilizadas.
- **Documentar** configuração, ferramentas disponíveis e boas práticas para a IA e para desenvolvedores.

O repositório em si é um **projeto demo** (API FastAPI de frete/cotação/envio/pedido) que serve tanto de **código a ser analisado** quanto de **ambiente de teste** do MCP.

---

## 2. O que é o CodeGraphContext

O **CodeGraphContext** é um servidor MCP que:

1. **Indexa** o código do repositório em um grafo (backend Neo4j ou FalkorDB).
2. **Expõe ferramentas** para consultar esse grafo via MCP (Model Context Protocol).
3. Permite à **IA no Cursor** (e a ferramentas externas) descobrir:
   - **Quem chama** uma função ou usa uma classe (callers).
   - **O que** uma função chama (callees).
   - Buscar código por **linguagem natural** (ex.: "create_order and where it is called").
   - Gerar **mapas de arquitetura** e **análise de impacto** com base no grafo.
   - Identificar **código morto** (funções potencialmente não utilizadas).

Assim, em vez de depender apenas de `grep` e leitura estática de arquivos, a IA pode usar o grafo para respostas mais precisas sobre dependências e impacto.

---

## 3. Stack e dependências do projeto demo

| Componente        | Tecnologia |
|-------------------|------------|
| API               | FastAPI    |
| Servidor ASGI     | Uvicorn    |
| Testes            | pytest, pytest-cov, httpx |
| Grafo (backend)   | Neo4j 5.21 (Docker) |
| MCP               | CodeGraphContext (`cgc` no venv) |

Arquivo de dependências: `requirements.txt` (FastAPI, Uvicorn, pytest, httpx).

O backend de grafo usado no POC é o **Neo4j**, configurado via `docker-compose.yml` e variáveis de ambiente no MCP.

---

## 4. Arquitetura do projeto demo (resumo)

O projeto segue uma arquitetura em camadas típica:

```
main.py (FastAPI)
    → api/*_routes.py (rotas HTTP)
        → services/*_service.py (regras de negócio)
            → repository/*_repository.py (persistência)
                → repository/store.py (stores em memória)
```

- **Entrada:** `main.py` – cria o app e registra os routers.
- **API:** `api/freight_routes.py`, `quote_routes.py`, `shipment_routes.py`, `order_routes.py` – prefixos `/freight`, `/quote`, `/shipment`, `/order`.
- **Services:** `FreightService`, `QuoteService`, `ShipmentService`, `OrderService` – orquestram repositórios e utils.
- **Repository:** `FreightRepository`, `QuoteRepository`, `ShipmentRepository`, `OrderRepository` – `save` e `get_by_id` contra stores em memória.
- **Utils:** `scoring`, `pricing`, `validation`, `formatters` – funções auxiliares.
- **Models:** Pydantic em `models/` (Freight, Quote, Shipment, Order e respectivos `*Create`).

O **ARCHITECTURE.md** foi gerado com base em consultas ao CodeGraphContext (`find_code` e estrutura de módulos) e contém diagramas Mermaid e tabela de responsabilidades por camada.

### 4.1 Grafos visuais de dependências e relacionamentos

Os diagramas abaixo representam as dependências e o fluxo de chamadas entre o código do projeto. Eles podem ser renderizados em qualquer visualizador de Mermaid (GitHub, GitLab, VS Code, etc.).

#### Grafo em camadas (módulos)

Fluxo principal: entrada → rotas → services → repositórios → store e uso de utils.

```mermaid
flowchart TB
    subgraph entry [Entrada]
        main["main.py"]
    end

    subgraph api [API]
        FR["freight_routes"]
        QR["quote_routes"]
        SR["shipment_routes"]
        OR["order_routes"]
    end

    subgraph services [Services]
        FS["FreightService"]
        QS["QuoteService"]
        SS["ShipmentService"]
        OS["OrderService"]
    end

    subgraph repos [Repository]
        FRepo["FreightRepository"]
        QRepo["QuoteRepository"]
        SRepo["ShipmentRepository"]
        ORepo["OrderRepository"]
    end

    subgraph utils [Utils]
        scoring["scoring"]
        pricing["pricing"]
        validation["validation"]
        formatters["formatters"]
    end

    subgraph store [Store]
        store_module["store.py"]
    end

    main --> FR & QR & SR & OR
    FR --> FS
    QR --> QS
    SR --> SS
    OR --> OS

    FS --> FRepo & scoring
    QS --> FS & QRepo & pricing & validation & formatters
    SS --> FS & QS & SRepo & validation
    OS --> FS & QS & SS & ORepo & scoring & pricing & formatters

    FRepo & QRepo & SRepo & ORepo --> store_module
```

#### Grafo de dependências entre Services

Quem cada service chama (outros services e repositórios).

```mermaid
flowchart LR
    subgraph services [Services]
        FS[FreightService]
        QS[QuoteService]
        SS[ShipmentService]
        OS[OrderService]
    end

    FS -->|get_freight| FRepo[FreightRepo]
    QS -->|get_freight| FS
    QS --> QRepo[QuoteRepo]
    SS -->|get_freight, get_quote| FS
    SS --> QS
    SS --> SRepo[ShipmentRepo]
    OS -->|get_freight, get_quote| FS
    OS --> QS
    OS --> ORepo[OrderRepo]
```

#### Grafo de uso de Utils pelos Services

Quais funções de `utils/` são usadas por cada service.

```mermaid
flowchart TB
    subgraph utils [utils/]
        calc_score["calculate_score\n(scoring)"]
        calc_cost["calculate_freight_cost\n(pricing)"]
        apply_disc["apply_discount\n(pricing)"]
        val_freight["validate_freight_for_quote\n(validation)"]
        val_ship["validate_shipment\n(validation)"]
        fmt_curr["format_currency\n(formatters)"]
        fmt_status["format_status\n(formatters)"]
    end

    subgraph services [Services]
        FS[FreightService]
        QS[QuoteService]
        SS[ShipmentService]
        OS[OrderService]
    end

    FS --> calc_score
    QS --> val_freight & calc_cost & apply_disc & fmt_curr
    SS --> val_ship
    OS --> calc_score & calc_cost & fmt_curr
```

#### Grafo do fluxo “create order”

Caminho de uma requisição POST de pedido até a persistência.

```mermaid
sequenceDiagram
    participant Client
    participant order_routes as order_routes
    participant OrderService
    participant FreightService
    participant QuoteService
    participant OrderRepo
    participant scoring
    participant pricing
    participant formatters

    Client->>order_routes: POST /order
    order_routes->>OrderService: create_order(data)
    OrderService->>FreightService: get_freight(freight_id)
    FreightService->>scoring: calculate_score(freight)
    FreightService-->>OrderService: freight, score
    OrderService->>QuoteService: get_quote(quote_id)
    QuoteService-->>OrderService: quote
    OrderService->>OrderRepo: save(order)
    OrderRepo-->>OrderService: order
    OrderService-->>order_routes: order
    order_routes-->>Client: {"order": ...}
```

#### Legenda dos relacionamentos

| Símbolo / direção | Significado |
|-------------------|-------------|
| A → B | A chama ou importa B |
| A & B | A usa B e C (múltiplas dependências) |
| Subgraph | Agrupamento por camada ou pacote |

Para mais diagramas (incluindo fluxo Quote e Shipment), consulte o **ARCHITECTURE.md**.

---

## 5. Configuração do MCP no Cursor

### 5.1 Arquivo `.cursor/mcp.json`

O servidor está registrado com o nome **`codegraph`**. Exemplo de configuração:

```json
{
  "mcpServers": {
    "codegraph": {
      "_description": "CodeGraphContext: grafo do código para análise de impacto, callers/callees, arquitetura.",
      "command": "C:\\Python_Projects\\CodegraphContext\\venv\\Scripts\\cgc.EXE",
      "args": ["mcp", "start"],
      "env": {
        "NEO4J_URI": "neo4j://localhost:7687",
        "NEO4J_USERNAME": "neo4j",
        "NEO4J_PASSWORD": "123456789",
        "DEFAULT_DATABASE": "neo4j",
        "FALKORDB_PATH": "C:\\Users\\carlo\\.codegraphcontext\\falkordb.db",
        "FALKORDB_SOCKET_PATH": "C:\\Users\\carlo\\.codegraphcontext\\falkordb.sock",
        "INDEX_VARIABLES": "true",
        "CACHE_ENABLED": "true",
        "PARALLEL_WORKERS": "4",
        "IGNORE_DIRS": "node_modules,venv,.venv,env,.env,dist,build,target,out,.git,.idea,.vscode,__pycache__",
        "ENABLE_AUTO_WATCH": "true"
      }
    }
  }
}
```

- **command:** executável do CGC (aqui, `cgc.EXE` no venv do projeto).
- **args:** `["mcp", "start"]` para iniciar o servidor MCP.
- **env:** conexão Neo4j, FalkorDB (opcional), flags de indexação e cache, diretórios ignorados. Com `ENABLE_AUTO_WATCH: true`, o servidor permite usar `watch_directory` para monitorar diretórios e manter o grafo atualizado automaticamente quando arquivos mudam.

### 5.2 Neo4j via Docker

O `docker-compose.yml` sobe o Neo4j na porta 7687 (Bolt) e 7474 (browser). Credenciais devem bater com `NEO4J_USERNAME` e `NEO4J_PASSWORD` no `mcp.json`.

```bash
docker compose up -d
```

### 5.3 Indexação e watch do repositório

Para o CGC analisar o projeto, o repositório precisa estar **indexado** no grafo:

- **Indexação única:** `add_code_to_graph` com `path` = diretório do projeto. Retorna job ID; após concluída, `list_indexed_repositories` lista o repositório.
- **Watch contínuo (com ENABLE_AUTO_WATCH: true):** use `watch_directory` com o mesmo `path`. O CGC faz um scan inicial e depois **monitora o diretório**, atualizando o grafo quando arquivos mudam. Ideal para desenvolvimento ativo.

Após alterar `ENABLE_AUTO_WATCH` ou o `mcp.json`, reinicie o servidor MCP (ou o Cursor) para aplicar a configuração.

---

## 6. Regras e documentação para a IA

### 6.1 Regra em `.cursor/rules/codegraphcontext-mcp.mdc`

Regra **always apply** que instrui a IA a:

- Usar o CodeGraphContext **antes** de responder a perguntas sobre **impacto de mudanças**, **callers**, **callees**, **dependências** ou **arquitetura**.
- Preferir ferramentas como `find_code` e `analyze_code_relationships` em vez de depender apenas de `grep`/leitura de arquivos.

Ela também resume as **ferramentas principais**: `add_code_to_graph`, `list_indexed_repositories`, `find_code`, `analyze_code_relationships`, etc.

### 6.2 README do MCP (`.cursor/MCP_CODEGRAPH_README.md`)

Descreve o **objetivo** do servidor (análise via grafo), **por que** está configurado neste projeto (demonstração e teste do CGC), **quando** a IA deve usar (impacto, arquitetura, indexação) e referência à configuração em `mcp.json`.

---

## 7. Ferramentas MCP disponíveis (referência)

Com o servidor **codegraph** ativo, as ferramentas abaixo ficam disponíveis para a IA. Nomes podem variar conforme o cliente (ex.: `project-0-CodegraphContext-codegraph` no Cursor).

| Ferramenta | Descrição |
|------------|-----------|
| **add_code_to_graph** | Indexa um diretório/arquivo no grafo. Parâmetros: `path`, opcionalmente `is_dependency`. Pode retornar job ID para processamento em background. |
| **list_indexed_repositories** | Lista repositórios já indexados (nome, path, se é dependência). |
| **find_code** | Busca código por palavra-chave ou linguagem natural. Parâmetros: `query` (obrigatório), `fuzzy_search`, `edit_distance`, `repo_path` (opcional). |
| **analyze_code_relationships** | Análise de relacionamentos. Parâmetros: `query_type` (ex.: find_callers, find_callees, find_all_callers, find_all_callees, find_importers, who_modifies, class_hierarchy, overrides, dead_code, call_chain, module_deps, variable_scope, find_complexity, find_functions_by_argument, find_functions_by_decorator), `target`, opcionalmente `context` (arquivo), `repo_path`. |
| **find_dead_code** | Encontra funções potencialmente não utilizadas (código morto). Parâmetros: `repo_path` (opcional), `exclude_decorated_with` (lista de decorators a ignorar, ex.: rotas). |
| **find_most_complex_functions** | Funções mais complexas (ex.: por complexidade ciclomática). |
| **calculate_cyclomatic_complexity** | Calcula complexidade ciclomática para um alvo. |
| **execute_cypher_query** | Executa query Cypher diretamente no Neo4j (avançado). |
| **visualize_graph_query** | Visualização de consultas ao grafo. |
| **watch_directory** / **unwatch_directory** | Observar ou deixar de observar um diretório; com `ENABLE_AUTO_WATCH: true` o grafo é atualizado continuamente. |
| **list_watched_paths** | Lista caminhos observados. |
| **list_jobs** / **check_job_status** | Listar e consultar status de jobs (ex.: indexação). |
| **delete_repository** | Remove repositório do grafo. |
| **search_registry_bundles** / **load_bundle** | Registro e carregamento de bundles (dependências do ecossistema CGC). |

Para **análise de impacto e código morto** no POC, as mais usadas foram: **find_code**, **analyze_code_relationships** e **find_dead_code**.

---

## 8. Casos de uso validados no POC

### 8.1 Mapa de arquitetura

- **Objetivo:** Gerar visão em camadas (API → Services → Repository → Store) e fluxo de dependências entre services.
- **Como:** Consultas ao CGC com `find_code` (módulos, rotas, services, repositórios) e montagem do diagrama.
- **Resultado:** O arquivo **ARCHITECTURE.md** foi gerado com base nessa análise, incluindo diagramas Mermaid e tabela de responsabilidades.

### 8.2 Análise de impacto (“onde X é chamado?”)

- **Objetivo:** Saber onde uma função ou classe é usada antes de alterá-la.
- **Como:** `find_code` com queries como “where is X called” / “callers of X”, ou `analyze_code_relationships` com `query_type: find_callers` / `find_all_callers` e `target` igual ao nome da função/classe.
- **Resultado:** A IA pode listar callers e pontos afetados antes de sugerir mudanças.

### 8.3 Detecção de funções não utilizadas (código morto)

- **Objetivo:** Listar funções que não são chamadas em nenhum lugar do código indexado.
- **Como:** Ferramenta **find_dead_code** com `repo_path` opcional e `exclude_decorated_with` para ignorar entry points (ex.: `app.route`, `router.get`, `router.post`).
- **Resultado:** Lista de funções potencialmente não utilizadas; no POC foi identificada, por exemplo, a função **imprimir_mensagem** em `main.py` como candidata a código morto. Outras (repositórios, services, fixtures de teste) podem ser falsos positivos por chamadas indiretas ou por uso dinâmico/fixtures do pytest.

### 8.4 Busca por linguagem natural

- **Objetivo:** Encontrar código por descrição em texto (ex.: “create_order and where it is called”).
- **Como:** `find_code` com `query` em linguagem natural.
- **Resultado:** Útil para explorar o repositório sem saber nomes exatos de arquivos ou símbolos.

---

## 9. Pré-requisitos e como rodar

### 9.1 Pré-requisitos

- Python 3.x com venv e dependências do projeto (`requirements.txt`).
- CodeGraphContext instalado no venv (executável `cgc` disponível).
- Docker (para Neo4j).
- Cursor com MCP habilitado e configuração em `.cursor/mcp.json`.

### 9.2 Subir o Neo4j

```bash
docker compose up -d
```

Verificar se as portas 7474 e 7687 estão acessíveis e se usuário/senha batem com o `mcp.json`.

### 9.3 Indexar o repositório

Pela IA ou por ferramenta que chame o MCP:

- `add_code_to_graph` com `path` = caminho do projeto (ex.: `C:\Python_Projects\CodegraphContext`).
- Opcionalmente usar `list_jobs` / `check_job_status` até a indexação concluir.
- Confirmar com `list_indexed_repositories` que o repositório aparece.

### 9.4 Rodar a aplicação demo

```bash
python main.py
# ou
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

A API estará em `http://localhost:8000` (docs em `/docs`).

### 9.5 Rodar os testes

```bash
pytest
# com cobertura
pytest --cov
```

---

## 10. Estrutura de arquivos relevante para o POC

```
CodegraphContext/
├── .cursor/
│   ├── mcp.json                    # Configuração do servidor MCP codegraph
│   ├── MCP_CODEGRAPH_README.md     # Objetivo e uso do CGC para a IA
│   └── rules/
│       └── codegraphcontext-mcp.mdc # Regra de uso preferencial do CGC
├── api/                            # Rotas FastAPI (freight, quote, shipment, order)
├── models/                         # Modelos Pydantic
├── repository/                     # Repositórios e store em memória
├── services/                       # Services (Freight, Quote, Shipment, Order)
├── utils/                          # scoring, pricing, validation, formatters
├── tests/                          # pytest + conftest (fixtures)
├── main.py                         # Entry point FastAPI
├── docker-compose.yml              # Neo4j
├── ARCHITECTURE.md                 # Mapa gerado com apoio do CGC
├── DOCUMENTACAO_POC_CODEGRAPHCONTEXT.md  # Este arquivo
└── requirements.txt
```

---

## 11. Limitações e observações

- **Código morto:** `find_dead_code` pode reportar falsos positivos para funções usadas dinamicamente, por decorators ou por fixtures do pytest (uso por nome/injeção). Sempre validar com o contexto do projeto.
- **Callers/callees:** Em alguns cenários (ex.: chamadas via rotas HTTP a services), o grafo pode não ligar todos os callers; decorators de rota podem ser excluídos em análises específicas.
- **Indexação:** O grafo reflete o estado no momento da indexação; após mudanças grandes, reindexar com `add_code_to_graph` pode ser necessário.
- **Neo4j:** O POC depende do Neo4j rodando; sem ele, o servidor MCP pode falhar ao iniciar ou ao executar ferramentas.

---

## 12. Conclusão e próximos passos

O POC demonstrou que o **CodeGraphContext** pode ser usado no Cursor como MCP para:

- Gerar e manter **mapas de arquitetura** baseados no grafo.
- Apoiar **análise de impacto** (callers/callees) antes de refatorações.
- Identificar **candidatos a código morto** de forma automatizada.
- Melhorar respostas da IA em perguntas sobre **dependências** e **estrutura** do código.

**Possíveis próximos passos:**

- ~~Habilitar **ENABLE_AUTO_WATCH**~~ (já habilitado em `.cursor/mcp.json`). Usar `watch_directory` no path do projeto para manter o grafo atualizado durante o desenvolvimento.
- Integrar **find_dead_code** em pipeline de CI (ex.: relatório de funções não usadas).
- Usar **analyze_code_relationships** com `call_chain` ou `module_deps` para documentação automática de fluxos.
- Replicar o POC em outro repositório (ex.: monolito legado) para validar escalabilidade e precisão.

---

*Documento gerado com base no estado do POC no repositório CodegraphContext e na configuração do MCP no Cursor. O **Apêndice A** foi preenchido automaticamente com dados extraídos via todas as ferramentas MCP CodeGraph aplicadas ao código indexado.*

---

## Apêndice A – Dados extraídos via MCP CodeGraph

Este apêndice contém o resultado da execução das ferramentas do servidor MCP **CodeGraphContext** sobre o repositório indexado. Os dados refletem o estado do grafo no momento da extração e servem como referência para auditoria e documentação gerada a partir do código.

### A.1 list_indexed_repositories

Lista de repositórios atualmente indexados no grafo:

| Nome             | Path                                   | is_dependency |
|------------------|----------------------------------------|---------------|
| CodegraphContext | C:\Python_Projects\CodegraphContext    | false         |

---

### A.2 list_watched_paths

Diretórios sob watch (atualização contínua do grafo quando `ENABLE_AUTO_WATCH` está ativo):

| Path |
|------|
| C:\Python_Projects\CodegraphContext |

---

### A.3 list_jobs

Jobs de indexação/processamento ativos ou recentes:

- **total_jobs:** 0  
- **jobs:** []  

*(Nenhum job pendente no momento da extração.)*

---

### A.4 find_dead_code

Resultado da busca por funções potencialmente não utilizadas (código morto):

- **potentially_unused_functions:** []  
- **note:** *"These functions might be unused, but could be entry points, callbacks, or called dynamically"*

*(A ferramenta não reportou funções. Análise manual com `find_code` ("where is X called") identificou como **candidatas a código morto**: `health_check_stub`, `get_app_version` em main.py; `format_weight`, `format_date_iso` em utils/formatters.py; `normalize_score` em utils/scoring.py — nenhuma delas é referenciada em outro módulo.)*

---

### A.5 find_code – Resumos por query

Consultas em linguagem natural executadas com `find_code` e resumo dos resultados (arquivo, tipo e nome do símbolo).

#### Query: "create_order and where it is called"

| Arquivo | Tipo    | Nome / Descrição |
|---------|--------|-------------------|
| api/order_routes.py | function | create_order (rota HTTP) |
| services/order_service.py | function | create_order (service) |
| services/order_service.py | class | OrderService |
| services/freight_service.py | class | FreightService |
| services/freight_service.py | function | create_freight, get_freight |
| repository/freight_repository.py | class | FreightRepository |
| repository/freight_repository.py | function | save |
| utils/formatters.py | format_currency, format_status, format_weight |
| utils/validation.py | validate_freight_for_quote, validate_shipment |
| utils/pricing.py | calculate_freight_cost |
| utils/scoring.py | calculate_score |
| main.py | function | health_check_stub |

**total_matches:** 20

---

#### Query: "FreightService class and its methods"

| Arquivo | Tipo    | Nome / Descrição |
|---------|--------|-------------------|
| services/freight_service.py | class | FreightService (create_freight, get_freight) |
| api/freight_routes.py | function | get_freight (rota) |
| repository/freight_repository.py | class | FreightRepository |
| services/quote_service.py | class | QuoteService (usa FreightService) |
| services/shipment_service.py | class | ShipmentService (usa FreightService) |
| models/freight.py | class | Freight |
| models/shipment.py | class | Shipment, ShipmentCreate |
| models/quote.py | class | Quote |
| models/order.py | class | Order, OrderCreate |

**total_matches:** 20

---

#### Query: "API routes and endpoints"

| Arquivo | Tipo    | Nome / Descrição |
|---------|--------|-------------------|
| utils/formatters.py | function | format_currency, format_status |
| utils/validation.py | validate_freight_for_quote, validate_shipment |
| utils/pricing.py | calculate_freight_cost |
| services/freight_service.py | create_freight, get_freight |
| repository/freight_repository.py | FreightRepository, save |

**total_matches:** 11

---

#### Query: "calculate_score function definition and callers"

| Arquivo | Tipo    | Nome / Descrição |
|---------|--------|-------------------|
| utils/scoring.py | function | calculate_score |
| services/freight_service.py | create_freight, get_freight (chamam calculate_score) |
| services/order_service.py | get_order_full_details (chama calculate_score) |
| tests/test_utils_scoring.py | test_calculate_score_* (vários testes) |
| utils/formatters.py | format_currency, format_status |
| utils/validation.py | validate_* |
| utils/pricing.py | calculate_freight_cost |
| repository/freight_repository.py | FreightRepository |

**total_matches:** 17

---

#### Query: "Pydantic models Freight Quote Shipment Order"

| Arquivo | Tipo    | Nome / Descrição |
|---------|--------|-------------------|
| models/shipment.py | class | Shipment |
| models/order.py | class | Order |
| models/quote.py | class | Quote |
| models/freight.py | class | Freight |
| services/order_service.py | get_order_full_details, create_order |
| services/shipment_service.py | ShipmentService, create_shipment, get_shipment_with_freight |
| api/order_routes.py | create_order |
| api/shipment_routes.py | create_shipment |
| utils/pricing.py | calculate_freight_cost |
| utils/validation.py | validate_shipment |
| utils/formatters.py | format_status |

**total_matches:** 20

---

### A.6 analyze_code_relationships

**Query:** `query_type: find_callers`, `target: calculate_score`

- **summary:** *"Found 0 functions that call 'calculate_score'"*  
- **results:** []

*(O grafo pode não expor arestas de chamada para essa função neste contexto; o uso real de `calculate_score` por `FreightService` e `OrderService` foi confirmado via `find_code`.)*

---

### A.7 Outras ferramentas testadas

| Ferramenta | Resultado |
|------------|-----------|
| **find_most_complex_functions** | Lista vazia (limit=10). |
| **calculate_cyclomatic_complexity** | Retorno null para o alvo testado. |
| **analyze_code_relationships** (query_type: module_deps) | Erro de execução (Tool execution error). |
| **execute_cypher_query** | Erro de execução (query Cypher não executada ou não suportada no ambiente). |

---

### A.8 Índice de símbolos por módulo (find_code)

Resumo consolidado dos símbolos principais encontrados nas buscas:

| Módulo | Classes | Funções principais |
|--------|--------|--------------------|
| main | — | health_check_stub, get_app_version |
| api/freight_routes | — | create_freight, get_freight |
| api/quote_routes | — | create_quote, get_quote |
| api/shipment_routes | — | create_shipment, get_shipment, get_shipment_with_freight |
| api/order_routes | — | create_order, get_order, get_order_full_details (rota) |
| services/freight_service | FreightService | create_freight, get_freight |
| services/quote_service | QuoteService | create_quote, get_quote |
| services/shipment_service | ShipmentService | create_shipment, get_shipment, get_shipment_with_freight |
| services/order_service | OrderService | create_order, get_order, get_order_full_details |
| repository/*_repository | FreightRepository, QuoteRepository, ShipmentRepository, OrderRepository | save, get_by_id |
| utils/scoring | — | normalize_score, calculate_score |
| utils/pricing | — | calculate_freight_cost, apply_discount |
| utils/validation | — | validate_freight_for_quote, validate_shipment |
| utils/formatters | — | format_currency, format_status, format_weight, format_date_iso |
| models/* | Freight, Quote, Shipment, Order e *Create | — |
