# Mapa da Arquitetura – CodegraphContext

Documento gerado com base na análise do repositório via **CodeGraphContext** (ferramentas `find_code` e estrutura de módulos).

---

## Visão geral em camadas

```mermaid
flowchart TB
    subgraph entry [Entrada]
        main["main.py\nFastAPI app"]
    end

    subgraph api [API - Rotas HTTP]
        freight_routes["freight_routes\n/freight"]
        quote_routes["quote_routes\n/quote"]
        shipment_routes["shipment_routes\n/shipment"]
        order_routes["order_routes\n/order"]
    end

    subgraph services [Services]
        FreightService["FreightService"]
        QuoteService["QuoteService"]
        ShipmentService["ShipmentService"]
        OrderService["OrderService"]
    end

    subgraph repos [Repository]
        FreightRepo["FreightRepository"]
        QuoteRepo["QuoteRepository"]
        ShipmentRepo["ShipmentRepository"]
        OrderRepo["OrderRepository"]
    end

    subgraph utils [Utils]
        scoring["scoring"]
        pricing["pricing"]
        validation["validation"]
        formatters["formatters"]
    end

    subgraph store [Store]
        store_module["repository/store\nFREIGHT_STORE, QUOTE_STORE,\nSHIPMENT_STORE, ORDER_STORE"]
    end

    main --> freight_routes
    main --> quote_routes
    main --> shipment_routes
    main --> order_routes

    freight_routes --> FreightService
    quote_routes --> QuoteService
    shipment_routes --> ShipmentService
    order_routes --> OrderService

    FreightService --> FreightRepo
    FreightService --> scoring

    QuoteService --> FreightService
    QuoteService --> QuoteRepo
    QuoteService --> pricing
    QuoteService --> validation
    QuoteService --> formatters

    ShipmentService --> FreightService
    ShipmentService --> QuoteService
    ShipmentService --> ShipmentRepo
    ShipmentService --> validation

    OrderService --> FreightService
    OrderService --> QuoteService
    OrderService --> ShipmentService
    OrderService --> OrderRepo
    OrderService --> scoring
    OrderService --> pricing
    OrderService --> formatters

    FreightRepo --> store_module
    QuoteRepo --> store_module
    ShipmentRepo --> store_module
    OrderRepo --> store_module
```

---

## Fluxo de dependências entre Services

```mermaid
flowchart LR
    FreightService["FreightService"]
    QuoteService["QuoteService"]
    ShipmentService["ShipmentService"]
    OrderService["OrderService"]

    QuoteService -->|get_freight| FreightService
    ShipmentService -->|get_freight, get_quote| FreightService
    ShipmentService --> QuoteService
    OrderService -->|get_freight, get_quote| FreightService
    OrderService --> QuoteService
    OrderService -->|get_shipment_with_freight opcional| ShipmentService
```

- **FreightService**: base; não depende de outros services.
- **QuoteService**: depende de **FreightService**.
- **ShipmentService**: depende de **FreightService** e **QuoteService**.
- **OrderService**: depende de **FreightService**, **QuoteService** e **ShipmentService**.

---

## Estrutura de pastas (referência CodeGraphContext)

| Camada      | Módulo / Arquivo        | Responsabilidade |
|------------|--------------------------|------------------|
| **Entrada** | `main.py`                | Cria o app FastAPI e registra os 4 routers. |
| **API**     | `api/freight_routes.py`  | Rotas `/freight` (POST, GET por id). |
| **API**     | `api/quote_routes.py`   | Rotas `/quote` (POST, GET por id). |
| **API**     | `api/shipment_routes.py`| Rotas `/shipment` (POST, GET, GET .../details). |
| **API**     | `api/order_routes.py`   | Rotas `/order` (POST, GET, GET .../details). |
| **Services** | `services/freight_service.py`  | Orquestra repositório + scoring. |
| **Services** | `services/quote_service.py`   | Cotação a partir de frete; usa FreightService, pricing, validation, formatters. |
| **Services** | `services/shipment_service.py`| Envio; usa FreightService, QuoteService, validation. |
| **Services** | `services/order_service.py`   | Pedido; agrega Freight, Quote (e Shipment); usa scoring, pricing, formatters. |
| **Repository** | `repository/freight_repository.py`  | save, get_by_id (Freight). |
| **Repository** | `repository/quote_repository.py`   | save, get_by_id (Quote). |
| **Repository** | `repository/shipment_repository.py`| save, get_by_id (Shipment). |
| **Repository** | `repository/order_repository.py`   | save, get_by_id (Order). |
| **Repository** | `repository/store.py`   | Stores em memória compartilhados (FREIGHT_STORE, etc.). |
| **Utils**   | `utils/scoring.py`      | `calculate_score(freight)`. |
| **Utils**   | `utils/pricing.py`      | `calculate_freight_cost`, `apply_discount`. |
| **Utils**   | `utils/validation.py`    | `validate_freight_for_quote`, `validate_shipment`. |
| **Utils**   | `utils/formatters.py`   | `format_currency`, `format_status`. |
| **Models**  | `models/freight.py`     | Freight, FreightCreate. |
| **Models**  | `models/quote.py`       | Quote, QuoteCreate. |
| **Models**  | `models/shipment.py`    | Shipment, ShipmentCreate. |
| **Models**  | `models/order.py`        | Order, OrderCreate. |

---

## Resumo do fluxo de uma requisição

1. **HTTP** → `main.py` (FastAPI) direciona para o router correspondente (`/freight`, `/quote`, `/shipment`, `/order`).
2. **API** → A rota chama o **Service** daquele domínio (ex.: `FreightService`, `QuoteService`).
3. **Service** → Usa **Repository** (save/get_by_id) e, quando aplicável, outros **Services** e **Utils** (scoring, pricing, validation, formatters).
4. **Repository** → Usa o **store** compartilhado (`repository/store.py`) para persistência em memória.

Este mapa reflete a arquitetura atual do repositório conforme analisada pelo CodeGraphContext.
