from typing import Optional


class BISTLimitsService:
    """BIST (Borsa Istanbul) Price Limit Service"""

    # BIST price limits: max 10% change from previous close for most stocks
    DEFAULT_LIMIT = 0.10  # 10%

    def is_valid_bist_price(self, current_price: float, previous_close: float) -> bool:
        """
        Validate if current price is within BIST price limits.

        BIST has a ±10% price limit mechanism for most stocks.
        Stocks can only trade within this range from previous close.

        Args:
            current_price: Current trading price
            previous_close: Previous day's closing price

        Returns:
            True if price is within valid BIST limits, False otherwise
        """
        if previous_close <= 0:
            return True  # Can't validate without valid previous close

        change_percent = abs((current_price - previous_close) / previous_close)

        # BIST typically allows ±10% for regular stocks, ±15% for certain stocks
        max_limit = self.DEFAULT_LIMIT

        return change_percent <= max_limit

    def get_price_limit(self) -> float:
        """Get the current BIST price limit percentage."""
        return self.DEFAULT_LIMIT

    def calculate_max_price(self, previous_close: float) -> float:
        """Calculate maximum allowed price for the day."""
        return previous_close * (1 + self.DEFAULT_LIMIT)

    def calculate_min_price(self, previous_close: float) -> float:
        """Calculate minimum allowed price for the day."""
        return previous_close * (1 - self.DEFAULT_LIMIT)