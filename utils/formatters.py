"""Shared formatters - used by API and services for consistent output."""

def format_currency(value: float) -> str:
    """Format amount for display. Used by quote and order routes."""
    return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def format_status(status: str) -> str:
    """Normalize status for display. Used by shipment and order."""
    return status.lower().strip()


def format_weight(kg: float) -> str:
    """Format weight for display - dead code, never called."""
    return f"{kg:.1f} kg"


def format_date_iso(d) -> str:
    """Format date to ISO string - unused helper."""
    return d.isoformat() if hasattr(d, "isoformat") else str(d)
