import logging
from typing import Optional
from dataclasses import dataclass
import pandas as pd

logger = logging.getLogger(__name__)


@dataclass
class FundFlowData:
    """Fund flow data for a stock."""
    symbol: str
    main_inflow: float  # Ana para girişi (Ana sermaye)
    main_outflow: float  # Ana para çıkışı
    retail_inflow: float  # Bireysel yatırımcı girişi
    retail_outflow: float  # Bireysel yatırımcı çıkışı
    net_main_flow: float  # Net ana sermaye akışı
    net_retail_flow: float  # Net bireysel akış
    flow_intensity: float  # Akış şiddeti (0-100)
    direction: str  # "inflow" (giriş), "outflow" (çıkış), "neutral"
    interpretation: str


@dataclass
class CostDistributionData:
    """Cost distribution data."""
    symbol: str
    avg_cost: float  # Ortalama maliyet
    cost_levels: list[dict]  # [{price: 100, percentage: 15}, ...]
    dominant_cost_area: float  # Yoğun maliyet alanı
    support_level: float  # Destek seviyesi
    resistance_level: float  # Direnç seviyesi


class FundFlowService:
    """Service for analyzing fund flow and money flow."""

    def __init__(self):
        self._cache: dict = {}
        self.cache_ttl = 1800  # 30 minutes

    async def get_fund_flow(self, symbol: str, period: str = "5d") -> FundFlowData:
        """
        Get fund flow data for a stock.

        Args:
            symbol: Stock symbol
            period: Time period (5d, 10d, 20d, 1m, 3m)

        Returns:
            FundFlowData with flow analysis
        """
        import yfinance as yf

        try:
            ticker = yf.Ticker(symbol)
            # Try to get holder info and fund flow data
            info = ticker.info

            # Calculate based on available data
            # This is a simplified estimation since yfinance doesn't provide direct flow data

            # Get price history for flow estimation
            hist = ticker.history(period="1mo")
            if hist.empty:
                return self._empty_fund_flow(symbol)

            # Calculate money flow indicators
            typical_price = (hist['High'] + hist['Low'] + hist['Close']) / 3
            money_flow = typical_price * hist['Volume']

            # 20-day money flow
            if len(money_flow) >= 20:
                positive_flow = money_flow.where(typical_price > typical_price.shift(1)).sum()
                negative_flow = money_flow.where(typical_price < typical_price.shift(1)).sum()
                money_flow_ratio = positive_flow / negative_flow if negative_flow != 0 else 1

                # Chaikin Money Flow
                mf_multiplier = ((hist['Close'] - hist['Low']) - (hist['High'] - hist['Close'])) / (hist['High'] - hist['Low'])
                mf_multiplier = mf_multiplier.fillna(0)
                mf_accumulation = mf_multiplier.rolling(20).sum()
                cmf = mf_accumulation / 20

                cmf_value = cmf.iloc[-1] if not cmf.empty else 0
            else:
                money_flow_ratio = 1
                cmf_value = 0

            # Estimate fund flow based on price and volume trends
            recent_10d = hist.tail(10)
            earlier_10d = hist.tail(20).head(10) if len(hist) >= 20 else hist.head(10)

            avg_volume_recent = recent_10d['Volume'].mean()
            avg_volume_earlier = earlier_10d['Volume'].mean()
            volume_change = (avg_volume_recent - avg_volume_earlier) / avg_volume_earlier if avg_volume_earlier != 0 else 0

            price_change = (hist['Close'].iloc[-1] - hist['Close'].iloc[-10]) / hist['Close'].iloc[-10] if len(hist) >= 10 else 0

            # Determine direction and intensity
            if cmf_value > 0.1 and price_change > 0:
                direction = "inflow"
                intensity = min(100, 50 + cmf_value * 200 + abs(price_change) * 100)
            elif cmf_value < -0.1 and price_change < 0:
                direction = "outflow"
                intensity = min(100, 50 + abs(cmf_value) * 200 + abs(price_change) * 100)
            else:
                direction = "neutral"
                intensity = 50

            # Estimate flow amounts (relative)
            base_volume = avg_volume_recent * hist['Close'].iloc[-1]
            net_flow = base_volume * cmf_value * 5  # Scale factor

            main_inflow = max(0, net_flow) * 0.7  # Assume 70% institutional
            main_outflow = max(0, -net_flow) * 0.7
            retail_inflow = max(0, net_flow) * 0.3  # Assume 30% retail
            retail_outflow = max(0, -net_flow) * 0.3

            interpretation = self._interpret_fund_flow(
                direction, intensity, cmf_value, money_flow_ratio, volume_change, price_change
            )

            return FundFlowData(
                symbol=symbol,
                main_inflow=round(main_inflow / 1e6, 2),  # Convert to millions
                main_outflow=round(main_outflow / 1e6, 2),
                retail_inflow=round(retail_inflow / 1e6, 2),
                retail_outflow=round(retail_outflow / 1e6, 2),
                net_main_flow=round((main_inflow - main_outflow) / 1e6, 2),
                net_retail_flow=round((retail_inflow - retail_outflow) / 1e6, 2),
                flow_intensity=round(intensity, 1),
                direction=direction,
                interpretation=interpretation
            )

        except Exception as e:
            logger.error(f"Error getting fund flow for {symbol}: {e}")
            return self._empty_fund_flow(symbol)

    def _interpret_fund_flow(
        self,
        direction: str,
        intensity: float,
        cmf: float,
        mf_ratio: float,
        volume_change: float,
        price_change: float
    ) -> str:
        """Generate interpretation of fund flow data."""
        interpretations = []

        if direction == "inflow":
            interpretations.append("⚠️ FON GİRİŞİ TESPİT EDİLDİ")
            if intensity > 70:
                interpretations.append("Güçlü kurumsal giriş var - potansiyel yükseliş sinyali")
            elif intensity > 50:
                interpretations.append("Orta düzey fon girişi - pozitif görünüm")
            else:
                interpretations.append("Zayıf fon girişi - dikkatli olunmalı")
        elif direction == "outflow":
            interpretations.append("⚠️ FON ÇIKIŞI TESPİT EDİLDİ")
            if intensity > 70:
                interpretations.append("Güçlü kurumsal çıkış var - düşüş riski")
            elif intensity > 50:
                interpretations.append("Orta düzey fon çıkışı - temkinli olunmalı")
            else:
                interpretations.append("Zayıf fon çıkışı - genel görünüm korunuyor")
        else:
            interpretations.append("NÖTR FON AKIŞI")
            interpretations.append("Belirgin bir fon girişi veya çıkışı yok")

        if volume_change > 0.3:
            interpretations.append(f"Hacim artışı: %{volume_change*100:.0f} - güçlü talep")
        elif volume_change < -0.3:
            interpretations.append(f"Hacim düşüşü: %{volume_change*100:.0f} - zayıf talep")

        if abs(price_change) > 0.05:
            interpretations.append(f"Fiyat değişimi: %{price_change*100:+.1f}")

        return ". ".join(interpretations)

    def _empty_fund_flow(self, symbol: str) -> FundFlowData:
        """Return empty fund flow data."""
        return FundFlowData(
            symbol=symbol,
            main_inflow=0,
            main_outflow=0,
            retail_inflow=0,
            retail_outflow=0,
            net_main_flow=0,
            net_retail_flow=0,
            flow_intensity=0,
            direction="neutral",
            interpretation="Veri bulunamadı veya yetersiz veri."
        )

    async def get_cost_distribution(self, symbol: str) -> CostDistributionData:
        """
        Get cost distribution data (chip analysis).

        Args:
            symbol: Stock symbol

        Returns:
            CostDistributionData with cost levels
        """
        import yfinance as yf

        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period="3mo")

            if hist.empty or len(hist) < 20:
                return self._empty_cost_distribution(symbol)

            # Calculate volume profile
            prices = hist['Close']
            volumes = hist['Volume']

            # Create price bins
            min_price = prices.min()
            max_price = prices.max()
            price_range = max_price - min_price

            if price_range == 0:
                return self._empty_cost_distribution(symbol)

            # Create 10 price levels
            num_levels = 10
            bin_size = price_range / num_levels
            levels = []

            for i in range(num_levels):
                lower = min_price + i * bin_size
                upper = lower + bin_size
                mask = (prices >= lower) & (prices < upper)
                level_volume = volumes[mask].sum()
                total_volume = volumes.sum()
                percentage = (level_volume / total_volume * 100) if total_volume > 0 else 0

                levels.append({
                    "price_range": f"{lower:.2f}-{upper:.2f}",
                    "avg_price": (lower + upper) / 2,
                    "volume": int(level_volume),
                    "percentage": round(percentage, 1)
                })

            # Find dominant cost area
            dominant_level = max(levels, key=lambda x: x['percentage'])
            dominant_price = dominant_level['avg_price']

            # Support and resistance based on volume concentration
            # Support: highest volume below current price
            # Resistance: highest volume above current price
            current_price = prices.iloc[-1]

            support_levels = [l for l in levels if l['avg_price'] < current_price]
            resistance_levels = [l for l in levels if l['avg_price'] > current_price]

            support = max(support_levels, key=lambda x: x['percentage'])['avg_price'] if support_levels else min_price
            resistance = min(resistance_levels, key=lambda x: x['percentage'])['avg_price'] if resistance_levels else max_price

            # Calculate average cost
            avg_cost = (prices * volumes).sum() / volumes.sum() if volumes.sum() > 0 else current_price

            return CostDistributionData(
                symbol=symbol,
                avg_cost=round(avg_cost, 2),
                cost_levels=levels,
                dominant_cost_area=round(dominant_price, 2),
                support_level=round(support, 2),
                resistance_level=round(resistance, 2)
            )

        except Exception as e:
            logger.error(f"Error getting cost distribution for {symbol}: {e}")
            return self._empty_cost_distribution(symbol)

    def _empty_cost_distribution(self, symbol: str) -> CostDistributionData:
        """Return empty cost distribution data."""
        return CostDistributionData(
            symbol=symbol,
            avg_cost=0,
            cost_levels=[],
            dominant_cost_area=0,
            support_level=0,
            resistance_level=0
        )


fund_flow_service = FundFlowService()