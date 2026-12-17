
"""Unit tests for UTIS backtesting execution cost calculations."""

import unittest
from decimal import Decimal

from app.backtesting.costs import (
    calculate_execution_cost,
    calculate_round_trip_cost,
    commission_cost,
    slippage_cost,
    spread_cost,
)
from app.backtesting.models import BacktestConfig


D = Decimal


class BacktestingCostTests(unittest.TestCase):
    """Tests for spread, slippage, and commission calculations."""

    def setUp(self) -> None:
        self.price = D("100")
        self.quantity = D("2")

    def test_spread_cost_calculation(self) -> None:
        result = spread_cost(
            price=self.price,
            quantity=self.quantity,
            spread_bps=D("10"),
        )

        self.assertEqual(result, D("0.2"))

    def test_slippage_cost_calculation(self) -> None:
        result = slippage_cost(
            price=self.price,
            quantity=self.quantity,
            slippage_bps=D("5"),
        )

        self.assertEqual(result, D("0.1"))

    def test_commission_cost_calculation(self) -> None:
        result = commission_cost(
            notional_value=D("200"),
            commission_percent=D("0.1"),
        )

        self.assertEqual(result, D("0.2"))

    def test_execution_cost_combines_all_costs(self) -> None:
        config = BacktestConfig(
            commission_percent=D("0.1"),
            spread_bps=D("10"),
            slippage_bps=D("5"),
        )

        result = calculate_execution_cost(
            price=self.price,
            quantity=self.quantity,
            config=config,
        )

        self.assertEqual(result.spread, D("0.2"))
        self.assertEqual(result.slippage, D("0.1"))
        self.assertEqual(result.commission, D("0.2"))
        self.assertEqual(result.total, D("0.5"))

    def test_execution_cost_can_exclude_individual_costs(self) -> None:
        config = BacktestConfig(
            commission_percent=D("0.1"),
            spread_bps=D("10"),
            slippage_bps=D("5"),
        )

        result = calculate_execution_cost(
            price=self.price,
            quantity=self.quantity,
            config=config,
            include_spread=False,
            include_slippage=False,
            include_commission=True,
        )

        self.assertEqual(result.spread, D("0"))
        self.assertEqual(result.slippage, D("0"))
        self.assertEqual(result.commission, D("0.2"))
        self.assertEqual(result.total, D("0.2"))

    def test_round_trip_cost_includes_entry_and_exit(self) -> None:
        config = BacktestConfig(
            commission_percent=D("0.1"),
            spread_bps=D("10"),
            slippage_bps=D("5"),
        )

        result = calculate_round_trip_cost(
            entry_price=D("100"),
            exit_price=D("110"),
            quantity=D("2"),
            config=config,
        )

        self.assertEqual(result.spread, D("0.42"))
        self.assertEqual(result.slippage, D("0.21"))
        self.assertEqual(result.commission, D("0.42"))
        self.assertEqual(result.total, D("1.05"))

    def test_zero_cost_configuration_returns_zero(self) -> None:
        config = BacktestConfig()

        result = calculate_execution_cost(
            price=self.price,
            quantity=self.quantity,
            config=config,
        )

        self.assertEqual(result.total, D("0"))

    def test_spread_rejects_zero_price(self) -> None:
        with self.assertRaises(ValueError):
            spread_cost(
                price=D("0"),
                quantity=self.quantity,
                spread_bps=D("10"),
            )

    def test_slippage_rejects_negative_rate(self) -> None:
        with self.assertRaises(ValueError):
            slippage_cost(
                price=self.price,
                quantity=self.quantity,
                slippage_bps=D("-1"),
            )

    def test_commission_rejects_negative_rate(self) -> None:
        with self.assertRaises(ValueError):
            commission_cost(
                notional_value=D("200"),
                commission_percent=D("-0.1"),
            )

    def test_execution_cost_rejects_zero_quantity(self) -> None:
        with self.assertRaises(ValueError):
            calculate_execution_cost(
                price=self.price,
                quantity=D("0"),
                config=BacktestConfig(),
            )


if __name__ == "__main__":
    unittest.main()
