"""Tests for utils.formatters."""

from utils.formatters import format_currency, format_status


def test_format_currency() -> None:
    assert "R$" in format_currency(100.50)
    assert "100" in format_currency(100.50)


def test_format_currency_zero() -> None:
    result = format_currency(0)
    assert "0" in result


def test_format_status() -> None:
    assert format_status(" PENDING ") == "pending"
    assert format_status("Shipped") == "shipped"
