"""Position sizing for spot-style instruments (profit = quantity x price change)."""

from decimal import Decimal


def position_size(capital: Decimal, entry: Decimal, stop_loss: Decimal,
                  risk_percent: Decimal = Decimal("1")) -> Decimal:
    """Quantity to trade, capped so the position never exceeds capital (no leverage)."""

    if capital <= 0 or entry <= 0 or stop_loss <= 0:
        raise ValueError("Capital and prices must be positive.")
    if not 0 < risk_percent <= 2:
        raise ValueError("Risk percent must be above 0 and at most 2.")
    distance = abs(entry - stop_loss)
    if distance == 0:
        raise ValueError("Stop loss cannot equal entry.")
    return min(capital * risk_percent / 100 / distance, capital / entry)
