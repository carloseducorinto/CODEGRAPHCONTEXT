"""CodeGraphContext Freight Demo - entry point."""

from fastapi import FastAPI

from api.freight_routes import router as freight_router
from api.order_routes import router as order_router
from api.quote_routes import router as quote_router
from api.shipment_routes import router as shipment_router

app = FastAPI(title="CodeGraphContext Freight Demo")

app.include_router(freight_router)
app.include_router(quote_router)
app.include_router(shipment_router)
app.include_router(order_router)


def health_check_stub():
    """Placeholder for future health endpoint - never called."""
    return {"status": "ok"}


def get_app_version():
    """Returns app version string - unused, for future use."""
    return "1.0.0"


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
