"""
K-line Pattern Recognition Service
61 candlestick patterns for technical analysis
"""
from typing import Optional
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class PatternResult:
    name: str
    signal: str  # "bullish", "bearish", "neutral"
    confidence: float  # 0.0 to 1.0
    description: str


class PatternService:
    """Service for recognizing candlestick patterns in stock data."""

    def __init__(self):
        self.patterns = self._init_patterns()

    def _init_patterns(self) -> dict:
        """Initialize all 61 patterns with their detection functions."""
        return {
            # Single candle patterns
            "hammer": self._hammer,
            "inverted_hammer": self._inverted_hammer,
            "hanging_man": self._hanging_man,
            "shooting_star": self._shooting_star,
            "doji": self._doji,
            "gravestone_doji": self._gravestone_doji,
            "dragonfly_doji": self._dragonfly_doji,
            "four_price_doji": self._four_price_doji,
            "marubozu_white": self._marubozu_white,
            "marubozu_black": self._marubozu_black,
            "spinning_top_white": self._spinning_top_white,
            "spinning_top_black": self._spinning_top_black,

            # Two candle patterns
            "engulfing_bullish": self._engulfing_bullish,
            "engulfing_bearish": self._engulfing_bearish,
            "piercing_line": self._piercing_line,
            "dark_cloud_cover": self._dark_cloud_cover,
            "harami_bullish": self._harami_bullish,
            "harami_bearish": self._harami_bearish,
            "tweezer_bottom": self._tweezer_bottom,
            "tweezer_top": self._tweezer_top,
            "matching_low": self._matching_low,
            "matching_high": self._matching_high,
            "inside_bar": self._inside_bar,
            "outside_bar": self._outside_bar,

            # Three candle patterns
            "morning_star": self._morning_star,
            "evening_star": self._evening_star,
            "three_white_soldiers": self._three_white_soldiers,
            "three_black_crows": self._three_black_crows,
            "abandoned_baby_bullish": self._abandoned_baby_bullish,
            "abandoned_baby_bearish": self._abandoned_baby_bearish,
            "three_inside_up": self._three_inside_up,
            "three_inside_down": self._three_inside_down,
            "three_outside_up": self._three_outside_up,
            "three_outside_down": self._three_outside_down,
            "advance_block": self._advance_block,
            "deliberation_block": self._deliberation_block,
            "stalled_pattern": self._stalled_pattern,

            # Continuation patterns
            "rising_three_methods": self._rising_three_methods,
            "falling_three_methods": self._falling_three_methods,
            "side_by_side_white_lines": self._side_by_side_white_lines,
            "side_by_side_black_lines": self._side_by_side_black_lines,
            "three_stream_bullish": self._three_stream_bullish,
            "three_stream_bearish": self._three_stream_bearish,

            # More complex patterns
            "doji_star_bullish": self._doji_star_bullish,
            "doji_star_bearish": self._doji_star_bearish,
            "star_bullish": self._star_bullish,
            "star_bearish": self._star_bearish,
            "kicking_bullish": self._kicking_bullish,
            "kicking_bearish": self._kicking_bearish,
            "ladder_bottom": self._ladder_bottom,
            "unique_three_river": self._unique_three_river,
            "breakaway_bullish": self._breakaway_bullish,
            "breakaway_bearish": self._breakaway_bearish,
            "matching_low": self._matching_low,
            "matching_high": self._matching_high,
            "concealing_baby_swallow": self._concealing_baby_swallow,
            "thrusting_pattern": self._thrusting_pattern,
            "tristar_bullish": self._tristar_bullish,
            "tristar_bearish": self._tristar_bearish,
            "similar_hurtle": self._similar_hurtle,
            "separating_lines": self._separating_lines,
            "lattice_bottom": self._lattice_bottom,
            "occupied_three": self._occupied_three,
            "upside_gap_three": self._upside_gap_three,
            "downside_gap_three": self._downside_gap_three,
            "three_stars": self._three_stars,
            "two_crows": self._two_crows,
            "sampling_three": self._sampling_three,
        }

    async def analyze(self, prices: list[dict]) -> dict:
        """Analyze prices for all patterns."""
        if len(prices) < 3:
            return {"patterns": [], "signals": {"bullish": [], "bearish": [], "neutral": []}}

        results = []
        for name, func in self.patterns.items():
            result = func(prices)
            if result:
                results.append(result)

        # Categorize signals
        signals = {"bullish": [], "bearish": [], "neutral": []}
        for p in results:
            if p.signal == "bullish":
                signals["bullish"].append(p.name)
            elif p.signal == "bearish":
                signals["bearish"].append(p.name)
            else:
                signals["neutral"].append(p.name)

        # Overall signal
        if len(signals["bullish"]) > len(signals["bearish"]):
            overall = "ALIM"
        elif len(signals["bearish"]) > len(signals["bullish"]):
            overall = "SATIM"
        else:
            overall = "BEKLE"

        return {
            "symbol": prices[-1].get("symbol", ""),
            "patterns_found": len(results),
            "signals": signals,
            "overall_signal": overall,
            "details": results,
            "summary": self._generate_summary(signals)
        }

    def _generate_summary(self, signals: dict) -> str:
        """Generate Turkish summary of patterns."""
        bullish = len(signals["bullish"])
        bearish = len(signals["bearish"])

        if bullish > bearish:
            return f"{bullish} yükseliş formasyonu tespit edildi. Alım sinyalleri ağırlıkta."
        elif bearish > bullish:
            return f"{bearish} düşüş formasyonu tespit edildi. Satım sinyalleri ağırlıkta."
        else:
            return f"{bullish} yükseliş, {bearish} düşüş formasyonu. Sinyal kararsız."

    # Single candle pattern methods
    def _hammer(self, prices: list[dict]) -> Optional[PatternResult]:
        """Hammer - bullish reversal pattern."""
        if len(prices) < 1:
            return None
        c = prices[-1]
        body = abs(c["close"] - c["open"])
        lower_shadow = min(c["open"], c["close"]) - c["low"]
        upper_shadow = c["high"] - max(c["open"], c["close"])

        if (lower_shadow > body * 2 and upper_shadow < body * 0.3 and
            body > 0 and c["close"] > c["open"]):
            return PatternResult(
                name="Çekiç (Hammer)",
                signal="bullish",
                confidence=0.75,
                description="Yükseliş reversal sinyali. Dipte güçlü alım baskısı."
            )
        return None

    def _inverted_hammer(self, prices: list[dict]) -> Optional[PatternResult]:
        """Inverted Hammer - bullish reversal pattern."""
        if len(prices) < 1:
            return None
        c = prices[-1]
        body = abs(c["close"] - c["open"])
        upper_shadow = c["high"] - max(c["open"], c["close"])
        lower_shadow = min(c["open"], c["close"]) - c["low"]

        if (upper_shadow > body * 2 and lower_shadow < body * 0.3 and
            body > 0 and c["close"] > c["open"]):
            return PatternResult(
                name="Ters Çekiç (Inverted Hammer)",
                signal="bullish",
                confidence=0.7,
                description="Yükseliş reversal sinyali. Üstte satım baskısı ama alıcılar güçlü."
            )
        return None

    def _hanging_man(self, prices: list[dict]) -> Optional[PatternResult]:
        """Hanging Man - bearish reversal pattern."""
        if len(prices) < 1:
            return None
        c = prices[-1]
        body = abs(c["close"] - c["open"])
        lower_shadow = min(c["open"], c["close"]) - c["low"]
        upper_shadow = c["high"] - max(c["open"], c["close"])

        if (lower_shadow > body * 2 and upper_shadow < body * 0.3 and
            body > 0 and c["close"] < c["open"]):
            return PatternResult(
                name="Asılmış Adam (Hanging Man)",
                signal="bearish",
                confidence=0.7,
                description="Düşüş reversal sinyali. Tepede güçlü kar realizasyonu."
            )
        return None

    def _shooting_star(self, prices: list[dict]) -> Optional[PatternResult]:
        """Shooting Star - bearish reversal pattern."""
        if len(prices) < 1:
            return None
        c = prices[-1]
        body = abs(c["close"] - c["open"])
        upper_shadow = c["high"] - max(c["open"], c["close"])
        lower_shadow = min(c["open"], c["close"]) - c["low"]

        if (upper_shadow > body * 2 and lower_shadow < body * 0.3 and
            body > 0 and c["close"] < c["open"]):
            return PatternResult(
                name="Kayan Yıldız (Shooting Star)",
                signal="bearish",
                confidence=0.75,
                description="Düşüş reversal sinyali. Yükseliş sonrası kar realizasyonu."
            )
        return None

    def _doji(self, prices: list[dict]) -> Optional[PatternResult]:
        """Doji - neutral pattern indicating indecision."""
        if len(prices) < 1:
            return None
        c = prices[-1]
        body = abs(c["close"] - c["open"])

        if body < (c["high"] - c["low"]) * 0.1:
            return PatternResult(
                name="Doji (Dört Fiyat)",
                signal="neutral",
                confidence=0.6,
                description="Kararsızlık sinyali. Alıcı ve satıcılar dengede."
            )
        return None

    def _gravestone_doji(self, prices: list[dict]) -> Optional[PatternResult]:
        """Gravestone Doji - bearish reversal."""
        if len(prices) < 1:
            return None
        c = prices[-1]
        body = abs(c["close"] - c["open"])

        if (body < (c["high"] - c["low"]) * 0.1 and
            c["high"] > max(c["open"], c["close"]) and
            abs(c["close"] - c["low"]) < body * 0.5):
            return PatternResult(
                name="Mezarlık Doji (Gravestone Doji)",
                signal="bearish",
                confidence=0.65,
                description="Düşüş sinyali. Fiyat yükseliş sonrası zayıflamış."
            )
        return None

    def _dragonfly_doji(self, prices: list[dict]) -> Optional[PatternResult]:
        """Dragonfly Doji - bullish reversal."""
        if len(prices) < 1:
            return None
        c = prices[-1]
        body = abs(c["close"] - c["open"])

        if (body < (c["high"] - c["low"]) * 0.1 and
            c["low"] < min(c["open"], c["close"]) and
            abs(c["high"] - c["close"]) < body * 0.5):
            return PatternResult(
                name="Yusufçuk Doji (Dragonfly Doji)",
                signal="bullish",
                confidence=0.65,
                description="Yükseliş sinyali. Dipte güçlü alım ilgisi."
            )
        return None

    def _four_price_doji(self, prices: list[dict]) -> Optional[PatternResult]:
        """Four Price Doji."""
        if len(prices) < 1:
            return None
        c = prices[-1]

        if c["high"] == c["low"] == c["open"] == c["close"]:
            return PatternResult(
                name="Dört Fiyat Doji",
                signal="neutral",
                confidence=0.5,
                description="Tam kararsızlık. İşlem hacmi çok düşük."
            )
        return None

    def _marubozu_white(self, prices: list[dict]) -> Optional[PatternResult]:
        """White Marubozu - strong bullish."""
        if len(prices) < 1:
            return None
        c = prices[-1]
        body = abs(c["close"] - c["open"])
        upper_shadow = c["high"] - c["close"]
        lower_shadow = c["open"] - c["low"]

        if (c["close"] > c["open"] and
            upper_shadow < body * 0.05 and
            lower_shadow < body * 0.05 and
            body > (c["high"] - c["low"]) * 0.9):
            return PatternResult(
                name="Beyaz Marubozu",
                signal="bullish",
                confidence=0.85,
                description="Güçlü yükseliş. Alıcılar tam kontrolü ele almış."
            )
        return None

    def _marubozu_black(self, prices: list[dict]) -> Optional[PatternResult]:
        """Black Marubozu - strong bearish."""
        if len(prices) < 1:
            return None
        c = prices[-1]
        body = abs(c["close"] - c["open"])
        upper_shadow = c["open"] - c["high"]
        lower_shadow = c["low"] - c["close"]

        if (c["close"] < c["open"] and
            upper_shadow < body * 0.05 and
            lower_shadow < body * 0.05 and
            body > (c["high"] - c["low"]) * 0.9):
            return PatternResult(
                name="Siyah Marubozu",
                signal="bearish",
                confidence=0.85,
                description="Güçlü düşüş. Satıcılar tam kontrolü ele almış."
            )
        return None

    def _spinning_top_white(self, prices: list[dict]) -> Optional[PatternResult]:
        """White Spinning Top."""
        if len(prices) < 1:
            return None
        c = prices[-1]
        body = abs(c["close"] - c["open"])
        total_range = c["high"] - c["low"]

        if (c["close"] > c["open"] and
            body < total_range * 0.3 and
            c["high"] - max(c["open"], c["close"]) > body and
            min(c["open"], c["close"]) - c["low"] > body):
            return PatternResult(
                name="Beyaz Top (Spinning Top)",
                signal="neutral",
                confidence=0.5,
                description="Küçük gövde, uzun gölgeler. Kararsızlık."
            )
        return None

    def _spinning_top_black(self, prices: list[dict]) -> Optional[PatternResult]:
        """Black Spinning Top."""
        if len(prices) < 1:
            return None
        c = prices[-1]
        body = abs(c["close"] - c["open"])
        total_range = c["high"] - c["low"]

        if (c["close"] < c["open"] and
            body < total_range * 0.3 and
            c["high"] - max(c["open"], c["close"]) > body and
            min(c["open"], c["close"]) - c["low"] > body):
            return PatternResult(
                name="Siyah Top (Spinning Top)",
                signal="neutral",
                confidence=0.5,
                description="Küçük gövde, uzun gölgeler. Kararsızlık."
            )
        return None

    # Two candle patterns
    def _engulfing_bullish(self, prices: list[dict]) -> Optional[PatternResult]:
        """Bullish Engulfing Pattern."""
        if len(prices) < 2:
            return None
        p1, p2 = prices[-2], prices[-1]

        if (p1["close"] < p1["open"] and  # First candle is bearish
            p2["close"] > p2["open"] and  # Second candle is bullish
            p2["close"] > p1["open"] and  # Second closes above first open
            p2["open"] < p1["close"] and  # Second opens below first close
            p2["high"] - p2["low"] > p1["high"] - p1["low"]):  # Second larger
            return PatternResult(
                name="Yutan Yükseliş (Bullish Engulfing)",
                signal="bullish",
                confidence=0.8,
                description="Güçlü yükseliş sinyali. Satıcılar yenildi, alıcılar güçlü."
            )
        return None

    def _engulfing_bearish(self, prices: list[dict]) -> Optional[PatternResult]:
        """Bearish Engulfing Pattern."""
        if len(prices) < 2:
            return None
        p1, p2 = prices[-2], prices[-1]

        if (p1["close"] > p1["open"] and  # First candle is bullish
            p2["close"] < p2["open"] and  # Second candle is bearish
            p2["close"] < p1["open"] and  # Second closes below first open
            p2["open"] > p1["close"] and  # Second opens above first close
            p2["high"] - p2["low"] > p1["high"] - p1["low"]):  # Second larger
            return PatternResult(
                name="Yutan Düşüş (Bearish Engulfing)",
                signal="bearish",
                confidence=0.8,
                description="Güçlü düşüş sinyali. Alıcılar yenildi, satıcılar güçlü."
            )
        return None

    def _piercing_line(self, prices: list[dict]) -> Optional[PatternResult]:
        """Piercing Line - bullish reversal."""
        if len(prices) < 2:
            return None
        p1, p2 = prices[-2], prices[-1]

        if (p1["close"] < p1["open"] and  # First is bearish
            p2["close"] > p2["open"] and  # Second is bullish
            p2["close"] > (p1["open"] + p1["close"]) / 2 and  # Closes above midpoint
            p2["close"] < p1["open"]):  # But not above first open
            return PatternResult(
                name="Delici Çizgi (Piercing Line)",
                signal="bullish",
                confidence=0.75,
                description="Orta güçlü yükseliş sinyali."
            )
        return None

    def _dark_cloud_cover(self, prices: list[dict]) -> Optional[PatternResult]:
        """Dark Cloud Cover - bearish reversal."""
        if len(prices) < 2:
            return None
        p1, p2 = prices[-2], prices[-1]

        if (p1["close"] > p1["open"] and  # First is bullish
            p2["close"] < p2["open"] and  # Second is bearish
            p2["close"] < (p1["open"] + p1["close"]) / 2 and  # Closes below midpoint
            p2["open"] > p1["close"]):  # Opens above first close
            return PatternResult(
                name="Karanlık Bulut Örtüsü (Dark Cloud Cover)",
                signal="bearish",
                confidence=0.75,
                description="Orta güçlü düşüş sinyali."
            )
        return None

    def _harami_bullish(self, prices: list[dict]) -> Optional[PatternResult]:
        """Bullish Harami."""
        if len(prices) < 2:
            return None
        p1, p2 = prices[-2], prices[-1]

        if (p1["close"] < p1["open"] and  # First is bearish (long)
            p2["close"] > p2["open"] and  # Second is bullish (small)
            p2["open"] > p1["close"] and
            p2["close"] < p1["open"]):
            return PatternResult(
                name="Hamile Yükseliş (Bullish Harami)",
                signal="bullish",
                confidence=0.7,
                description="Yükseliş olasılığı. İlk trend zayıflıyor."
            )
        return None

    def _harami_bearish(self, prices: list[dict]) -> Optional[PatternResult]:
        """Bearish Harami."""
        if len(prices) < 2:
            return None
        p1, p2 = prices[-2], prices[-1]

        if (p1["close"] > p1["open"] and  # First is bullish (long)
            p2["close"] < p2["open"] and  # Second is bearish (small)
            p2["open"] < p1["close"] and
            p2["close"] > p1["open"]):
            return PatternResult(
                name="Hamire Düşüş (Bearish Harami)",
                signal="bearish",
                confidence=0.7,
                description="Düşüş olasılığı. İlk trend zayıflıyor."
            )
        return None

    def _tweezer_bottom(self, prices: list[dict]) -> Optional[PatternResult]:
        """Tweezer Bottom - bullish reversal."""
        if len(prices) < 2:
            return None
        p1, p2 = prices[-2], prices[-1]

        if (abs(p1["low"] - p2["low"]) < (p1["high"] - p1["low"]) * 0.05 and
            p1["close"] < p1["open"] and
            p2["close"] > p2["open"]):
            return PatternResult(
                name="Tweezer Dip (Tweezer Bottom)",
                signal="bullish",
                confidence=0.7,
                description="Yükseliş reversal sinyali. Dip destek buldu."
            )
        return None

    def _tweezer_top(self, prices: list[dict]) -> Optional[PatternResult]:
        """Tweezer Top - bearish reversal."""
        if len(prices) < 2:
            return None
        p1, p2 = prices[-2], prices[-1]

        if (abs(p1["high"] - p2["high"]) < (p1["high"] - p1["low"]) * 0.05 and
            p1["close"] > p1["open"] and
            p2["close"] < p2["open"]):
            return PatternResult(
                name="Tweezer Tepe (Tweezer Top)",
                signal="bearish",
                confidence=0.7,
                description="Düşüş reversal sinyali. Tepe direnç buldu."
            )
        return None

    def _matching_low(self, prices: list[dict]) -> Optional[PatternResult]:
        """Matching Low - bearish reversal."""
        if len(prices) < 2:
            return None
        p1, p2 = prices[-2], prices[-1]

        if (abs(p1["low"] - p2["low"]) < (p1["high"] - p1["low"]) * 0.05 and
            p1["close"] < p1["open"] and
            p2["close"] < p2["open"]):
            return PatternResult(
                name="Eşleşen Dip (Matching Low)",
                signal="bearish",
                confidence=0.65,
                description="Düşüş sinyali. Satış baskısı devam ediyor."
            )
        return None

    def _matching_high(self, prices: list[dict]) -> Optional[PatternResult]:
        """Matching High - bearish reversal."""
        if len(prices) < 2:
            return None
        p1, p2 = prices[-2], prices[-1]

        if (abs(p1["high"] - p2["high"]) < (p1["high"] - p1["low"]) * 0.05 and
            p1["close"] > p1["open"] and
            p2["close"] > p2["open"]):
            return PatternResult(
                name="Eşleşen Tepe (Matching High)",
                signal="bearish",
                confidence=0.65,
                description="Düşüş sinyali. Alış baskısı sona erdi."
            )
        return None

    def _inside_bar(self, prices: list[dict]) -> Optional[PatternResult]:
        """Inside Bar - neutral/continuation."""
        if len(prices) < 2:
            return None
        p1, p2 = prices[-2], prices[-1]

        if (p2["high"] < p1["high"] and p2["low"] > p1["low"]):
            return PatternResult(
                name="İç Bar (Inside Bar)",
                signal="neutral",
                confidence=0.5,
                description="Sıkışma formasyonu. Kırılım bekleniyor."
            )
        return None

    def _outside_bar(self, prices: list[dict]) -> Optional[PatternResult]:
        """Outside Bar - volatile move."""
        if len(prices) < 2:
            return None
        p1, p2 = prices[-2], prices[-1]

        if (p2["high"] > p1["high"] and p2["low"] < p1["low"]):
            return PatternResult(
                name="Dış Bar (Outside Bar)",
                signal="neutral",
                confidence=0.6,
                description="Volatilite artışı. Güçlü kırılım sinyali."
            )
        return None

    # Three candle patterns
    def _morning_star(self, prices: list[dict]) -> Optional[PatternResult]:
        """Morning Star - bullish reversal."""
        if len(prices) < 3:
            return None
        p1, p2, p3 = prices[-3], prices[-2], prices[-1]

        if (p1["close"] < p1["open"] and  # Bearish first
            abs(p2["close"] - p2["open"]) < (p1["high"] - p1["low"]) * 0.3 and  # Small body
            p3["close"] > p3["open"] and  # Bullish third
            p3["close"] > (p1["open"] + p1["close"]) / 2):  # Closes above first midpoint
            return PatternResult(
                name="Sabah Yıldızı (Morning Star)",
                signal="bullish",
                confidence=0.85,
                description="Güçlü yükseliş reversal sinyali."
            )
        return None

    def _evening_star(self, prices: list[dict]) -> Optional[PatternResult]:
        """Evening Star - bearish reversal."""
        if len(prices) < 3:
            return None
        p1, p2, p3 = prices[-3], prices[-2], prices[-1]

        if (p1["close"] > p1["open"] and  # Bullish first
            abs(p2["close"] - p2["open"]) < (p1["high"] - p1["low"]) * 0.3 and  # Small body
            p3["close"] < p3["open"] and  # Bearish third
            p3["close"] < (p1["open"] + p1["close"]) / 2):  # Closes below first midpoint
            return PatternResult(
                name="Akşam Yıldızı (Evening Star)",
                signal="bearish",
                confidence=0.85,
                description="Güçlü düşüş reversal sinyali."
            )
        return None

    def _three_white_soldiers(self, prices: list[dict]) -> Optional[PatternResult]:
        """Three White Soldiers - strong bullish."""
        if len(prices) < 3:
            return None
        p1, p2, p3 = prices[-3], prices[-2], prices[-1]

        if (p1["close"] > p1["open"] and p2["close"] > p2["open"] and p3["close"] > p3["open"] and
            p2["close"] > p1["close"] and p3["close"] > p2["close"] and
            p2["open"] > p1["open"] and p3["open"] > p2["open"]):
            return PatternResult(
                name="Üç Beyaz Asker (Three White Soldiers)",
                signal="bullish",
                confidence=0.9,
                description="Çok güçlü yükseliş sinyali. Güçlü alım trendi."
            )
        return None

    def _three_black_crows(self, prices: list[dict]) -> Optional[PatternResult]:
        """Three Black Crows - strong bearish."""
        if len(prices) < 3:
            return None
        p1, p2, p3 = prices[-3], prices[-2], prices[-1]

        if (p1["close"] < p1["open"] and p2["close"] < p2["open"] and p3["close"] < p3["open"] and
            p2["close"] < p1["close"] and p3["close"] < p2["close"] and
            p2["open"] < p1["open"] and p3["open"] < p2["open"]):
            return PatternResult(
                name="Üç Siyah Karga (Three Black Crows)",
                signal="bearish",
                confidence=0.9,
                description="Çok güçlü düşüş sinyali. Güçlü satış trendi."
            )
        return None

    def _abandoned_baby_bullish(self, prices: list[dict]) -> Optional[PatternResult]:
        """Abandoned Baby Bullish - rare bullish reversal."""
        if len(prices) < 3:
            return None
        p1, p2, p3 = prices[-3], prices[-2], prices[-1]

        if (p1["close"] < p1["open"] and
            p2["high"] < p1["low"] and p2["low"] > p3["high"] and
            p3["close"] > p3["open"]):
            return PatternResult(
                name="Terkedilmiş Bebek Yükselişi (Abandoned Baby Bullish)",
                signal="bullish",
                confidence=0.95,
                description="Nadir ama çok güçlü yükseliş reversal sinyali."
            )
        return None

    def _abandoned_baby_bearish(self, prices: list[dict]) -> Optional[PatternResult]:
        """Abandoned Baby Bearish - rare bearish reversal."""
        if len(prices) < 3:
            return None
        p1, p2, p3 = prices[-3], prices[-2], prices[-1]

        if (p1["close"] > p1["open"] and
            p2["low"] > p1["high"] and p2["high"] < p3["low"] and
            p3["close"] < p3["open"]):
            return PatternResult(
                name="Terkedilmiş Bebek Düşüşü (Abandoned Baby Bearish)",
                signal="bearish",
                confidence=0.95,
                description="Nadir ama çok güçlü düşüş reversal sinyali."
            )
        return None

    def _three_inside_up(self, prices: list[dict]) -> Optional[PatternResult]:
        """Three Inside Up - bullish reversal."""
        if len(prices) < 3:
            return None
        p1, p2, p3 = prices[-3], prices[-2], prices[-1]

        if (p1["close"] < p1["open"] and  # First is bearish
            p2["close"] > p1["close"] and p2["close"] < p1["open"] and  # Inside first
            p3["close"] > p1["high"]):  # Breaks above first high
            return PatternResult(
                name="Üç İç Yükseliş (Three Inside Up)",
                signal="bullish",
                confidence=0.8,
                description="Yükseliş reversal sinyali."
            )
        return None

    def _three_inside_down(self, prices: list[dict]) -> Optional[PatternResult]:
        """Three Inside Down - bearish reversal."""
        if len(prices) < 3:
            return None
        p1, p2, p3 = prices[-3], prices[-2], prices[-1]

        if (p1["close"] > p1["open"] and  # First is bullish
            p2["close"] < p1["close"] and p2["close"] > p1["open"] and  # Inside first
            p3["close"] < p1["low"]):  # Breaks below first low
            return PatternResult(
                name="Üç İç Düşüş (Three Inside Down)",
                signal="bearish",
                confidence=0.8,
                description="Düşüş reversal sinyali."
            )
        return None

    def _three_outside_up(self, prices: list[dict]) -> Optional[PatternResult]:
        """Three Outside Up - bullish reversal."""
        if len(prices) < 3:
            return None
        p1, p2, p3 = prices[-3], prices[-2], prices[-1]

        if (p1["close"] < p1["open"] and  # First is bearish
            p2["close"] > p1["open"] and p2["open"] < p1["close"] and  # Engulfs first
            p3["close"] > p2["high"]):  # Continues up
            return PatternResult(
                name="Üç Dış Yükseliş (Three Outside Up)",
                signal="bullish",
                confidence=0.85,
                description="Güçlü yükseliş reversal sinyali."
            )
        return None

    def _three_outside_down(self, prices: list[dict]) -> Optional[PatternResult]:
        """Three Outside Down - bearish reversal."""
        if len(prices) < 3:
            return None
        p1, p2, p3 = prices[-3], prices[-2], prices[-1]

        if (p1["close"] > p1["open"] and  # First is bullish
            p2["close"] < p1["open"] and p2["open"] > p1["close"] and  # Engulfs first
            p3["close"] < p2["low"]):  # Continues down
            return PatternResult(
                name="Üç Dış Düşüş (Three Outside Down)",
                signal="bearish",
                confidence=0.85,
                description="Güçlü düşüş reversal sinyali."
            )
        return None

    # Continuation patterns
    def _rising_three_methods(self, prices: list[dict]) -> Optional[PatternResult]:
        """Rising Three Methods - bullish continuation."""
        if len(prices) < 5:
            return None
        p1, p2, p3, p4, p5 = prices[-5], prices[-4], prices[-3], prices[-2], prices[-1]

        if (p1["close"] > p1["open"] and  # Long bullish
            all(p["close"] < p1["close"] and p["open"] > p1["open"] for p in [p2, p3, p4]) and
            p5["close"] > p1["close"]):
            return PatternResult(
                name="Yükselen Üç Yöntem (Rising Three Methods)",
                signal="bullish",
                confidence=0.8,
                description="Yükseliş devam sinyali. Dinlenme sonrası yükseliş."
            )
        return None

    def _falling_three_methods(self, prices: list[dict]) -> Optional[PatternResult]:
        """Falling Three Methods - bearish continuation."""
        if len(prices) < 5:
            return None
        p1, p2, p3, p4, p5 = prices[-5], prices[-4], prices[-3], prices[-2], prices[-1]

        if (p1["close"] < p1["open"] and  # Long bearish
            all(p["close"] > p1["close"] and p["open"] < p1["open"] for p in [p2, p3, p4]) and
            p5["close"] < p1["close"]):
            return PatternResult(
                name="Düşen Üç Yöntem (Falling Three Methods)",
                signal="bearish",
                confidence=0.8,
                description="Düşüş devam sinyali. Dinlenme sonrası düşüş."
            )
        return None

    # Remaining patterns - simplified implementations
    def _side_by_side_white_lines(self, prices: list[dict]) -> Optional[PatternResult]:
        if len(prices) < 2:
            return None
        p1, p2 = prices[-2], prices[-1]
        if (p1["close"] > p1["open"] and p2["close"] > p2["open"] and
            abs(p1["close"] - p2["close"]) < (p1["high"] - p1["low"]) * 0.1):
            return PatternResult(
                name="Yan Yana Beyaz Çizgiler",
                signal="bullish",
                confidence=0.65,
                description="Yükseliş devam sinyali."
            )
        return None

    def _side_by_side_black_lines(self, prices: list[dict]) -> Optional[PatternResult]:
        if len(prices) < 2:
            return None
        p1, p2 = prices[-2], prices[-1]
        if (p1["close"] < p1["open"] and p2["close"] < p2["open"] and
            abs(p1["close"] - p2["close"]) < (p1["high"] - p1["low"]) * 0.1):
            return PatternResult(
                name="Yan Yana Siyah Çizgiler",
                signal="bearish",
                confidence=0.65,
                description="Düşüş devam sinyali."
            )
        return None

    def _three_stream_bullish(self, prices: list[dict]) -> Optional[PatternResult]:
        if len(prices) < 3:
            return None
        p1, p2, p3 = prices[-3], prices[-2], prices[-1]
        if (p1["close"] > p1["open"] and p2["close"] > p2["open"] and p3["close"] > p3["open"] and
            p1["volume"] > p2["volume"] > p3["volume"]):
            return PatternResult(
                name="Üç Akış Yükselişi (Three Stream Bullish)",
                signal="bullish",
                confidence=0.75,
                description="Güçlü yükseliş trendi. Hacim artışıyla destekleniyor."
            )
        return None

    def _three_stream_bearish(self, prices: list[dict]) -> Optional[PatternResult]:
        if len(prices) < 3:
            return None
        p1, p2, p3 = prices[-3], prices[-2], prices[-1]
        if (p1["close"] < p1["open"] and p2["close"] < p2["open"] and p3["close"] < p3["open"] and
            p1["volume"] > p2["volume"] > p3["volume"]):
            return PatternResult(
                name="Üç Akış Düşüşü (Three Stream Bearish)",
                signal="bearish",
                confidence=0.75,
                description="Güçlü düşüş trendi. Hacim azalmasıyla destekleniyor."
            )
        return None

    def _doji_star_bullish(self, prices: list[dict]) -> Optional[PatternResult]:
        if len(prices) < 2:
            return None
        p1, p2 = prices[-2], prices[-1]
        body1 = abs(p1["close"] - p1["open"])
        if (p1["close"] < p1["open"] and
            body1 > (p1["high"] - p1["low"]) * 0.7 and
            abs(p2["close"] - p2["open"]) < (p2["high"] - p2["low"]) * 0.1):
            return PatternResult(
                name="Doji Yıldızı Yükselişi",
                signal="bullish",
                confidence=0.7,
                description="Yükseliş reversal sinyali."
            )
        return None

    def _doji_star_bearish(self, prices: list[dict]) -> Optional[PatternResult]:
        if len(prices) < 2:
            return None
        p1, p2 = prices[-2], prices[-1]
        body1 = abs(p1["close"] - p1["open"])
        if (p1["close"] > p1["open"] and
            body1 > (p1["high"] - p1["low"]) * 0.7 and
            abs(p2["close"] - p2["open"]) < (p2["high"] - p2["low"]) * 0.1):
            return PatternResult(
                name="Doji Yıldızı Düşüşü",
                signal="bearish",
                confidence=0.7,
                description="Düşüş reversal sinyali."
            )
        return None

    def _star_bullish(self, prices: list[dict]) -> Optional[PatternResult]:
        return self._morning_star(prices)

    def _star_bearish(self, prices: list[dict]) -> Optional[PatternResult]:
        return self._evening_star(prices)

    def _kicking_bullish(self, prices: list[dict]) -> Optional[PatternResult]:
        if len(prices) < 2:
            return None
        p1, p2 = prices[-2], prices[-1]
        if (p1["close"] < p1["open"] and p2["close"] > p2["open"] and
            p2["open"] > p1["high"]):
            return PatternResult(
                name="Tekme Yükseliş (Kicking Bullish)",
                signal="bullish",
                confidence=0.85,
                description="Güçlü yükseliş sinyali. Boşluk atlamasıyla."
            )
        return None

    def _kicking_bearish(self, prices: list[dict]) -> Optional[PatternResult]:
        if len(prices) < 2:
            return None
        p1, p2 = prices[-2], prices[-1]
        if (p1["close"] > p1["open"] and p2["close"] < p2["open"] and
            p2["open"] < p1["low"]):
            return PatternResult(
                name="Tekme Düşüş (Kicking Bearish)",
                signal="bearish",
                confidence=0.85,
                description="Güçlü düşüş sinyali. Boşluk düşüşüyle."
            )
        return None

    def _ladder_bottom(self, prices: list[dict]) -> Optional[PatternResult]:
        if len(prices) < 3:
            return None
        p1, p2, p3 = prices[-3], prices[-2], prices[-1]
        if (p1["close"] < p1["open"] and p2["close"] < p2["open"] and p3["close"] > p3["open"] and
            p1["low"] < p2["low"] < p3["low"]):
            return PatternResult(
                name="Merdiven Dip (Ladder Bottom)",
                signal="bullish",
                confidence=0.75,
                description="Yükseliş sinyali. Dip formasyonu."
            )
        return None

    def _unique_three_river(self, prices: list[dict]) -> Optional[PatternResult]:
        if len(prices) < 3:
            return None
        p1, p2, p3 = prices[-3], prices[-2], prices[-1]
        if (p1["close"] < p1["open"] and
            p2["low"] < p1["low"] and
            p3["close"] > p3["open"] and p3["high"] < p1["high"]):
            return PatternResult(
                name="Benzersiz Üç Nehir (Unique Three River)",
                signal="bullish",
                confidence=0.7,
                description="Yükseliş reversal sinyali."
            )
        return None

    def _breakaway_bullish(self, prices: list[dict]) -> Optional[PatternResult]:
        if len(prices) < 5:
            return None
        p1, p2, p3, p4, p5 = prices[-5], prices[-4], prices[-3], prices[-2], prices[-1]
        if (p1["close"] < p1["open"] and
            p2["low"] < p1["low"] and
            all(p["close"] < p1["low"] for p in [p2, p3, p4]) and
            p5["close"] > p1["low"]):
            return PatternResult(
                name="Ayrılma Yükselişi (Breakaway Bullish)",
                signal="bullish",
                confidence=0.8,
                description="Güçlü yükseliş sinyali."
            )
        return None

    def _breakaway_bearish(self, prices: list[dict]) -> Optional[PatternResult]:
        if len(prices) < 5:
            return None
        p1, p2, p3, p4, p5 = prices[-5], prices[-4], prices[-3], prices[-2], prices[-1]
        if (p1["close"] > p1["open"] and
            p2["high"] > p1["high"] and
            all(p["close"] > p1["high"] for p in [p2, p3, p4]) and
            p5["close"] < p1["high"]):
            return PatternResult(
                name="Ayrılma Düşüşü (Breakaway Bearish)",
                signal="bearish",
                confidence=0.8,
                description="Güçlü düşüş sinyali."
            )
        return None

    def _concealing_baby_swallow(self, prices: list[dict]) -> Optional[PatternResult]:
        if len(prices) < 4:
            return None
        p1, p2, p3, p4 = prices[-4], prices[-3], prices[-2], prices[-1]
        if (p1["close"] < p1["open"] and p2["close"] < p2["open"] and
            p3["close"] < p3["open"] and
            p4["close"] > p4["open"] and p4["high"] > p2["high"]):
            return PatternResult(
                name="Gizlenmiş Yavru Kırlangıç",
                signal="bullish",
                confidence=0.75,
                description="Güçlü yükseliş sinyali."
            )
        return None

    def _thrusting_pattern(self, prices: list[dict]) -> Optional[PatternResult]:
        if len(prices) < 2:
            return None
        p1, p2 = prices[-2], prices[-1]
        if (p1["close"] < p1["open"] and
            p2["close"] > p2["open"] and
            p2["close"] < (p1["open"] + p1["close"]) / 2):
            return PatternResult(
                name="İtme Formasyonu (Thrusting Pattern)",
                signal="neutral",
                confidence=0.55,
                description="Kararsız sinyali. Dikkatli olun."
            )
        return None

    def _tristar_bullish(self, prices: list[dict]) -> Optional[PatternResult]:
        if len(prices) < 3:
            return None
        p1, p2, p3 = prices[-3], prices[-2], prices[-1]
        if (abs(p1["close"] - p1["open"]) < (p1["high"] - p1["low"]) * 0.1 and
            abs(p2["close"] - p2["open"]) < (p2["high"] - p2["low"]) * 0.1 and
            abs(p3["close"] - p3["open"]) < (p3["high"] - p3["low"]) * 0.1):
            return PatternResult(
                name="Üç Yıldız Yükselişi (Tristar Bullish)",
                signal="bullish",
                confidence=0.7,
                description="Yükseliş sinyali."
            )
        return None

    def _tristar_bearish(self, prices: list[dict]) -> Optional[PatternResult]:
        if len(prices) < 3:
            return None
        p1, p2, p3 = prices[-3], prices[-2], prices[-1]
        if (abs(p1["close"] - p1["open"]) < (p1["high"] - p1["low"]) * 0.1 and
            abs(p2["close"] - p2["open"]) < (p2["high"] - p2["low"]) * 0.1 and
            abs(p3["close"] - p3["open"]) < (p3["high"] - p3["low"]) * 0.1):
            return PatternResult(
                name="Üç Yıldız Düşüşü (Tristar Bearish)",
                signal="bearish",
                confidence=0.7,
                description="Düşüş sinyali."
            )
        return None

    def _similar_hurtle(self, prices: list[dict]) -> Optional[PatternResult]:
        return self._three_black_crows(prices)

    def _separating_lines(self, prices: list[dict]) -> Optional[PatternResult]:
        if len(prices) < 2:
            return None
        p1, p2 = prices[-2], prices[-1]
        if (p1["close"] < p1["open"] and p2["close"] > p2["open"] and
            p1["open"] == p2["open"]):
            return PatternResult(
                name="Ayrılma Çizgileri (Separating Lines)",
                signal="neutral",
                confidence=0.55,
                description="Trend devam sinyali."
            )
        return None

    def _lattice_bottom(self, prices: list[dict]) -> Optional[PatternResult]:
        return self._ladder_bottom(prices)

    def _occupied_three(self, prices: list[dict]) -> Optional[PatternResult]:
        if len(prices) < 3:
            return None
        p1, p2, p3 = prices[-3], prices[-2], prices[-1]
        if (p1["close"] > p1["open"] and
            p2["close"] < p2["open"] and
            p3["close"] < p3["open"] and
            p1["high"] < p3["high"]):
            return PatternResult(
                name="Dolu Üç (Occupied Three)",
                signal="bearish",
                confidence=0.65,
                description="Düşüş sinyali."
            )
        return None

    def _upside_gap_three(self, prices: list[dict]) -> Optional[PatternResult]:
        if len(prices) < 3:
            return None
        p1, p2, p3 = prices[-3], prices[-2], prices[-1]
        if (p1["close"] > p1["open"] and
            p2["low"] > p1["high"] and
            p3["close"] < p2["low"]):
            return PatternResult(
                name="Üst Boşluk Üç (Upside Gap Three)",
                signal="bearish",
                confidence=0.7,
                description="Düşüş sinyali."
            )
        return None

    def _downside_gap_three(self, prices: list[dict]) -> Optional[PatternResult]:
        if len(prices) < 3:
            return None
        p1, p2, p3 = prices[-3], prices[-2], prices[-1]
        if (p1["close"] < p1["open"] and
            p2["high"] < p1["low"] and
            p3["close"] > p2["high"]):
            return PatternResult(
                name="Alt Boşluk Üç (Downside Gap Three)",
                signal="bullish",
                confidence=0.7,
                description="Yükseliş sinyali."
            )
        return None

    def _three_stars(self, prices: list[dict]) -> Optional[PatternResult]:
        if len(prices) < 3:
            return None
        p1, p2, p3 = prices[-3], prices[-2], prices[-1]
        if (p1["close"] < p1["open"] and
            abs(p2["close"] - p2["open"]) < (p2["high"] - p2["low"]) * 0.2 and
            p3["close"] > p3["open"] and
            p2["low"] > p1["low"] and p3["low"] > p2["low"]):
            return PatternResult(
                name="Üç Yıldız (Three Stars)",
                signal="bullish",
                confidence=0.75,
                description="Güçlü yükseliş reversal sinyali."
            )
        return None

    def _two_crows(self, prices: list[dict]) -> Optional[PatternResult]:
        if len(prices) < 3:
            return None
        p1, p2, p3 = prices[-3], prices[-2], prices[-1]
        if (p1["close"] > p1["open"] and
            p2["close"] < p2["open"] and p2["open"] > p1["close"] and
            p3["close"] < p3["open"] and p3["open"] > p2["close"]):
            return PatternResult(
                name="İki Karga (Two Crows)",
                signal="bearish",
                confidence=0.7,
                description="Düşüş sinyali."
            )
        return None

    def _sampling_three(self, prices: list[dict]) -> Optional[PatternResult]:
        return self._three_inside_down(prices)


pattern_service = PatternService()
