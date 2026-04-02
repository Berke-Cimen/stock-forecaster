from .price_service import price_service
from ..models.signal import Signal, SignalSet, SignalType

SIGNAL_MESSAGES = {
    "rsi_oversold": "RSI aşırı satım bölgesinde. Fiyat {price}$'ın altına düşerse ALIM fırsatı olabilir.",
    "rsi_overbought": "RSI aşırı alım bölgesinde. Fiyat {price}$'ı geçerse KAR AL zamanı.",
    "rsi_neutral": "RSI nötr bölgede. Şimdilik BEKLEmek doğru olabilir.",
    "macd_bullish": "MACD çizgisi sinyal çizgisini yukarı kesti → ALIM sinyali. Hedef: {target}$, Zarar: {stop}$.",
    "macd_bearish": "MACD çizgisi sinyal çizgisini aşağı kesti → SATIM sinyali. Fiyat {price}$'a düşerse sat düşün.",
    "macd_neutral": "MACD şu an nötr. Trend değişimini beklemek mantıklı.",
    "bollinger_lower": "Fiyat Bollinger alt bandına yakın ({price}$). Bu seviyeden ALIM düşünülebilir.",
    "bollinger_upper": "Fiyat Bollinger üst bandına yakın ({price}$). KAR AL için iyi seviye.",
    "bollinger_middle": "Fiyat Bollinger ortasında. Yön belirsiz, BEKLE.",
    "sma_bullish": "Fiyat {short} günlük ortalamanın üünde → Yükseliş trendi. ALIM düşün.",
    "sma_bearish": "Fiyat {short} günlük ortalamanın altında → Düşüş trendi. SATIM düşün.",
    "vwap_above": "Fiyat VWAP'ın üünde → Gün içi ALIM sinyali.",
    "vwap_below": "Fiyat VWAP'ın altında → Gün içi SATIM sinyali.",
    "volume_spike": "Hacim normalin {x}x üünde! Güçlü hareket sinyali.",
    "support": "Fiyat {price}$ desteğine yakın. Buradan ALIM fırsatı olabilir.",
    "resistance": "Fiyat {price}$ direncine yakın. Kar al veya BEKLE.",
    "strong_buy": "Birden fazla gösterge ALIM sinyali veriyor! Toplam: {count} gösterge",
    "strong_sell": "Birden fazla gösterge SATIM sinyali veriyor! Toplam: {count} gösterge"
}

class SignalService:
    def __init__(self):
        self.price_service = price_service

    def _calculate_rsi_signal(self, rsi: float, current_price: float) -> Signal | None:
        if rsi is None:
            return None

        if rsi < 30:
            message = SIGNAL_MESSAGES["rsi_oversold"].format(price=current_price)
            return Signal(
                indicator="RSI",
                signal="AL",
                value=rsi,
                message=f"RSI: {rsi:.1f} - {message}",
                price_level=current_price,
                stop_loss=current_price * 0.95,
                confidence=0.8
            )
        elif rsi > 70:
            message = SIGNAL_MESSAGES["rsi_overbought"].format(price=current_price)
            return Signal(
                indicator="RSI",
                signal="SAT",
                value=rsi,
                message=f"RSI: {rsi:.1f} - {message}",
                price_level=current_price,
                target_price=current_price * 1.1,
                confidence=0.8
            )
        else:
            return Signal(
                indicator="RSI",
                signal="BEKLE",
                value=rsi,
                message=f"RSI: {rsi:.1f} - RSI nötr bölgede ({rsi:.1f}). Şimdilik BEKLE.",
                confidence=0.5
            )

    def _calculate_macd_signal(self, macd: float, macd_signal: float, histogram: float, current_price: float) -> Signal | None:
        if macd is None or macd_signal is None:
            return None

        target = current_price * 1.05
        stop = current_price * 0.97

        if macd > macd_signal and histogram > 0:
            message = SIGNAL_MESSAGES["macd_bullish"].format(target=target, stop=stop)
            return Signal(
                indicator="MACD",
                signal="AL",
                value=macd,
                message=f"MACD: {macd:.2f}, Sinyal: {macd_signal:.2f} - {message}",
                price_level=current_price,
                target_price=target,
                stop_loss=stop,
                confidence=0.75
            )
        elif macd < macd_signal and histogram < 0:
            message = SIGNAL_MESSAGES["macd_bearish"].format(price=current_price)
            return Signal(
                indicator="MACD",
                signal="SAT",
                value=macd,
                message=f"MACD: {macd:.2f}, Sinyal: {macd_signal:.2f} - {message}",
                price_level=current_price,
                stop_loss=current_price * 0.03,
                confidence=0.75
            )
        else:
            return Signal(
                indicator="MACD",
                signal="BEKLE",
                value=macd,
                message=f"MACD: {macd:.2f} - Henüz net sinyal yok. BEKLE.",
                confidence=0.4
            )

    def _calculate_bollinger_signal(self, upper: float, middle: float, lower: float, current_price: float) -> Signal | None:
        if upper is None or lower is None:
            return None

        if current_price <= lower:
            message = SIGNAL_MESSAGES["bollinger_lower"].format(price=lower)
            return Signal(
                indicator="Bollinger",
                signal="AL",
                value=lower,
                message=f"Fiyat ({current_price}$) alt banda ({lower:.2f}$) çok yakın - {message}",
                price_level=lower,
                stop_loss=lower * 0.97,
                confidence=0.7
            )
        elif current_price >= upper:
            message = SIGNAL_MESSAGES["bollinger_upper"].format(price=upper)
            return Signal(
                indicator="Bollinger",
                signal="SAT",
                value=upper,
                message=f"Fiyat ({current_price}$) üst banda ({upper:.2f}$) çok yakın - {message}",
                price_level=upper,
                target_price=upper * 1.05,
                confidence=0.7
            )
        else:
            return Signal(
                indicator="Bollinger",
                signal="BEKLE",
                value=middle,
                message=f"Fiyat ({current_price}$) Bollinger kanalları arasında. Yönü bekle.",
                confidence=0.3
            )

    def _calculate_sma_signal(self, sma_20: float, sma_50: float, current_price: float) -> Signal | None:
        if sma_20 is None:
            return None

        if current_price > sma_20:
            return Signal(
                indicator="MA",
                signal="AL",
                value=sma_20,
                message=f"Fiyat ({current_price}$) {sma_20:.2f}$'lık ortalamanın üünde - Yükseliş trendi devam ediyor",
                price_level=sma_20,
                confidence=0.6
            )
        else:
            return Signal(
                indicator="MA",
                signal="SAT",
                value=sma_20,
                message=f"Fiyat ({current_price}$) {sma_20:.2f}$'lık ortalamanın altında - Düşüş trendi",
                price_level=sma_20,
                confidence=0.6
            )

    def _calculate_vwap_signal(self, vwap: float, current_price: float) -> Signal | None:
        if vwap is None:
            return None

        if current_price > vwap:
            return Signal(
                indicator="VWAP",
                signal="AL",
                value=vwap,
                message=f"Fiyat ({current_price}$) VWAP ({vwap:.2f}$) üünde - Günü YÜKSELİŞle kapatabilir",
                confidence=0.55
            )
        else:
            return Signal(
                indicator="VWAP",
                signal="SAT",
                value=vwap,
                message=f"Fiyat ({current_price}$) VWAP ({vwap:.2f}$) altında - Günü DÜŞÜŞle kapatabilir",
                confidence=0.55
            )

    def _calculate_volume_signal(self, volume: int, avg_volume: float, current_price: float, change: float) -> Signal | None:
        if volume is None or avg_volume is None or avg_volume == 0:
            return None

        ratio = volume / avg_volume
        if ratio > 2:
            direction = "yükseliş" if change > 0 else "düşüş"
            return Signal(
                indicator="Hacim",
                signal="AL" if change > 0 else "SAT",
                value=volume,
                message=f"Hacim normalin {ratio:.1f}x üünde! Güçlü {direction} hareketi gözleniyor",
                confidence=0.7
            )
        return None

    async def get_signals(self, symbol: str, exchange: str = "") -> SignalSet:
        """Generate all buy/sell/hold signals for a stock."""
        indicators = await self.price_service.get_technical_indicators(symbol, exchange)
        current_data = await self.price_service.get_current_price(symbol, exchange)

        if not indicators:
            return SignalSet(symbol=symbol, signals=[], overall_signal="BEKLE", summary="Veri bulunamadı")

        current_price = current_data.get("current_price", 0)
        change = current_data.get("change", 0)

        signals = []

        # RSI
        rsi_signal = self._calculate_rsi_signal(indicators.get("rsi"), current_price)
        if rsi_signal:
            signals.append(rsi_signal)

        # MACD
        macd_signal = self._calculate_macd_signal(
            indicators.get("macd"),
            indicators.get("macd_signal"),
            indicators.get("macd_histogram"),
            current_price
        )
        if macd_signal:
            signals.append(macd_signal)

        # Bollinger
        bollinger_signal = self._calculate_bollinger_signal(
            indicators.get("bollinger_upper"),
            indicators.get("bollinger_middle"),
            indicators.get("bollinger_lower"),
            current_price
        )
        if bollinger_signal:
            signals.append(bollinger_signal)

        # SMA
        sma_signal = self._calculate_sma_signal(
            indicators.get("sma_20"),
            indicators.get("sma_50"),
            current_price
        )
        if sma_signal:
            signals.append(sma_signal)

        # VWAP
        vwap_signal = self._calculate_vwap_signal(indicators.get("vwap"), current_price)
        if vwap_signal:
            signals.append(vwap_signal)

        # Volume
        volume_signal = self._calculate_volume_signal(
            indicators.get("volume"),
            indicators.get("avg_volume"),
            current_price,
            change
        )
        if volume_signal:
            signals.append(volume_signal)

        # Overall signal calculation
        buy_signals = sum(1 for s in signals if s.signal == "AL")
        sell_signals = sum(1 for s in signals if s.signal == "SAT")
        total_signals = len(signals)

        if buy_signals >= total_signals * 0.6:
            overall = "AL"
            summary = f"{symbol} için {buy_signals}/{total_signals} gösterge ALIM sinyali veriyor. Genel olarak ALIM fırsatı olabilir."
        elif sell_signals >= total_signals * 0.6:
            overall = "SAT"
            summary = f"{symbol} için {sell_signals}/{total_signals} gösterge SATIM sinyali veriyor. Kar al veya uzak dur."
        else:
            overall = "BEKLE"
            summary = f"{symbol} için {buy_signals} AL, {sell_signals} SAT sinyali. Şimdilik BEKLEmek mantıklı."

        return SignalSet(
            symbol=symbol,
            signals=signals,
            overall_signal=overall,
            summary=summary
        )

signal_service = SignalService()
