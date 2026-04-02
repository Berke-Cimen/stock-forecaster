import logging
import os
from typing import Optional
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class AIAnalysisResult:
    """Result from AI analysis."""
    symbol: str
    recommendation: str  # "AL" (Buy), "SAT" (Sell), "BEKLE" (Hold)
    confidence: float  # 0-100
    summary: str
    strengths: list[str]
    risks: list[str]
    technical_summary: str
    fundamental_summary: str
    sentiment_summary: str


class AIAnalysisService:
    """AI-powered stock analysis using language models."""

    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY") or os.getenv("ANTHROPIC_API_KEY")
        self.provider = "openai" if self.api_key and "OPENAI" in self.api_key.upper() else "anthropic"
        self.model = "gpt-4" if self.provider == "openai" else "claude-3-sonnet-20240229"
        self._cache: dict[str, tuple[AIAnalysisResult, datetime]] = {}
        self.cache_ttl_seconds = 3600  # 1 hour

    def _is_cache_valid(self, symbol: str) -> bool:
        """Check if cached result is still valid."""
        if symbol not in self._cache:
            return False
        _, timestamp = self._cache[symbol]
        age = (datetime.now() - timestamp).total_seconds()
        return age < self.cache_ttl_seconds

    async def analyze(
        self,
        symbol: str,
        price: float,
        change_percent: float,
        volume: int,
        market_cap: Optional[float],
        pe_ratio: Optional[float],
        week52_high: float,
        week52_low: float,
        avg_volume: int,
        rsi: Optional[float],
        macd: Optional[float],
        signal: Optional[float],
        sma_20: Optional[float],
        sma_50: Optional[float],
        price_history: list[dict],
        news_sentiment: Optional[float],
        fundamental_score: Optional[float],
    ) -> AIAnalysisResult:
        """
        Perform comprehensive AI analysis of a stock.

        Args:
            symbol: Stock symbol
            price: Current price
            change_percent: Daily change percentage
            volume: Trading volume
            market_cap: Market capitalization
            pe_ratio: P/E ratio
            week52_high: 52-week high
            week52_low: 52-week low
            avg_volume: Average volume
            rsi: RSI indicator
            macd: MACD indicator
            signal: MACD signal line
            sma_20: 20-day SMA
            sma_50: 50-day SMA
            price_history: Recent price data
            news_sentiment: News sentiment score (-100 to 100)
            fundamental_score: Fundamental analysis score (0-100)
        """
        # Check cache first
        if self._is_cache_valid(symbol):
            cached_result, _ = self._cache[symbol]
            logger.info(f"Returning cached AI analysis for {symbol}")
            return cached_result

        # If no API key, use rule-based analysis
        if not self.api_key:
            logger.info(f"No API key found, using rule-based analysis for {symbol}")
            result = self._rule_based_analysis(
                symbol, price, change_percent, volume, market_cap, pe_ratio,
                week52_high, week52_low, avg_volume, rsi, macd, signal,
                sma_20, sma_50, news_sentiment, fundamental_score
            )
        else:
            result = await self._llm_analysis(
                symbol, price, change_percent, volume, market_cap, pe_ratio,
                week52_high, week52_low, avg_volume, rsi, macd, signal,
                sma_20, sma_50, price_history, news_sentiment, fundamental_score
            )

        # Cache the result
        self._cache[symbol] = (result, datetime.now())
        return result

    def _rule_based_analysis(
        self,
        symbol: str,
        price: float,
        change_percent: float,
        volume: int,
        market_cap: Optional[float],
        pe_ratio: Optional[float],
        week52_high: float,
        week52_low: float,
        avg_volume: int,
        rsi: Optional[float],
        macd: Optional[float],
        signal: Optional[float],
        sma_20: Optional[float],
        sma_50: Optional[float],
        news_sentiment: Optional[float],
        fundamental_score: Optional[float],
    ) -> AIAnalysisResult:
        """Generate analysis using rule-based approach when no LLM API key is available."""
        bullish_signals = 0
        bearish_signals = 0
        neutral_signals = 0

        # RSI analysis
        rsi_summary = ""
        if rsi is not None:
            if rsi < 30:
                bullish_signals += 1
                rsi_summary = f"RSI aşırı satım bölgesinde ({rsi:.1f}) - Yükseliş sinyali"
            elif rsi > 70:
                bearish_signals += 1
                rsi_summary = f"RSI aşırı alım bölgesinde ({rsi:.1f}) - Düşüş sinyali"
            else:
                neutral_signals += 1
                rsi_summary = f"RSI nötr bölgede ({rsi:.1f})"

        # MACD analysis
        macd_summary = ""
        if macd is not None and signal is not None:
            if macd > signal:
                bullish_signals += 1
                macd_summary = "MACD sinyal çizgisinin üzerinde - Boğa sinyali"
            else:
                bearish_signals += 1
                macd_summary = "MACD sinyal çizgisinin altında - Ayı sinyali"

        # Price vs SMA analysis
        sma_summary = ""
        if sma_20 is not None and sma_50 is not None:
            if price > sma_20 > sma_50:
                bullish_signals += 1
                sma_summary = "Fiyat tüm SMA'ların üzerinde - Güçlü yükseliş trendi"
            elif price < sma_20 < sma_50:
                bearish_signals += 1
                sma_summary = "Fiyat tüm SMA'ların altında - Güçlü düşüş trendi"
            elif price > sma_20:
                bullish_signals += 1
                sma_summary = "Fiyat kısa vadeli SMA'nın üzerinde - Pozitif"
            else:
                bearish_signals += 1
                sma_summary = "Fiyat kısa vadeli SMA'nın altında - Negatif"

        # 52-week range analysis
        range_from_low = ((price - week52_low) / (week52_high - week52_low)) * 100 if week52_high > week52_low else 50
        range_summary = ""
        if range_from_low < 20:
            bullish_signals += 1
            range_summary = f"Fiyat 52-haftalık düşük seviyesine yakın - Potansiyel değer"
        elif range_from_low > 80:
            bearish_signals += 1
            range_summary = f"Fiyat 52-haftalık yüksek seviyesine yakın - Dikkat"
        else:
            neutral_signals += 1
            range_summary = f"Fiyat 52-haftalık aralığın ortasında ({range_from_low:.1f}%)"

        # Volume analysis
        volume_ratio = volume / avg_volume if avg_volume > 0 else 1
        volume_summary = ""
        if volume_ratio > 1.5:
            bullish_signals += 1
            volume_summary = f"Olağanüstü hacim artışı ({volume_ratio:.1f}x ortalaması)"
        elif volume_ratio < 0.5:
            bearish_signals += 1
            volume_summary = f"Düşük işlem hacmi ({volume_ratio:.1f}x ortalaması)"
        else:
            neutral_signals += 1
            volume_summary = f"Normal işlem hacmi ({volume_ratio:.1f}x ortalaması)"

        # Fundamental score
        fund_summary = ""
        if fundamental_score is not None:
            if fundamental_score > 70:
                bullish_signals += 1
                fund_summary = f"Güçlü temel skor ({fundamental_score:.0f}/100)"
            elif fundamental_score < 40:
                bearish_signals += 1
                fund_summary = f"Zayıf temel skor ({fundamental_score:.0f}/100)"
            else:
                neutral_signals += 1
                fund_summary = f"Orta düzey temel skor ({fundamental_score:.0f}/100)"

        # News sentiment
        sentiment_summary = ""
        if news_sentiment is not None:
            if news_sentiment > 30:
                bullish_signals += 1
                sentiment_summary = f"Pozitif haber akışı ({news_sentiment:.1f})"
            elif news_sentiment < -30:
                bearish_signals += 1
                sentiment_summary = f"Negatif haber akışı ({news_sentiment:.1f})"
            else:
                neutral_signals += 1
                sentiment_summary = f"Nötr haber akışı ({news_sentiment:.1f})"

        # Determine recommendation
        total_signals = bullish_signals + bearish_signals + neutral_signals
        if total_signals > 0:
            bullish_ratio = bullish_signals / total_signals
        else:
            bullish_ratio = 0.5

        if bullish_ratio >= 0.6:
            recommendation = "AL"
            confidence = min(95, 50 + bullish_ratio * 45)
        elif bullish_ratio <= 0.4:
            recommendation = "SAT"
            confidence = min(95, 50 + (1 - bullish_ratio) * 45)
        else:
            recommendation = "BEKLE"
            confidence = 50 + abs(0.5 - bullish_ratio) * 20

        # Build summaries
        technical_summary_parts = [rsi_summary, macd_summary, sma_summary, range_summary, volume_summary]
        technical_summary = ". ".join([s for s in technical_summary_parts if s])

        strengths = []
        risks = []

        if rsi and rsi < 30:
            strengths.append("Aşırı satım bölgesi - Yükseliş potansiyeli")
        if macd and signal and macd > signal:
            strengths.append("MACD boğa kesişimi")
        if price > sma_20:
            strengths.append("Kısa vadeli yükseliş trendi")
        if volume_ratio > 1.2:
            strengths.append("Güçlü işlem hacmi")
        if news_sentiment and news_sentiment > 20:
            strengths.append("Pozitif piyasa情绪")
        if fundamental_score and fundamental_score > 60:
            strengths.append("Güçlü temel göstergeler")

        if rsi and rsi > 70:
            risks.append("Aşırı alım bölgesi - Düşüş riski")
        if macd and signal and macd < signal:
            risks.append("MACD ayı kesişimi")
        if price < sma_20:
            risks.append("Kısa vadeli düşüş trendi")
        if volume_ratio < 0.8:
            risks.append("Düşük işlem hacmi - Likidite riski")
        if news_sentiment and news_sentiment < -20:
            risks.append("Negatif piyasa情绪")
        if fundamental_score and fundamental_score < 40:
            risks.append("Zayıf temel göstergeler")

        summary = f"{symbol} için {bullish_signals} boğa, {bearish_signals} ayı, {neutral_signals} nötr sinyal tespit edildi. "
        summary += f"Günlük değişim: {change_percent:+.2f}%. "
        if market_cap:
            summary += f"Piyasa değeri: ${market_cap/1e9:.2f}B. "

        return AIAnalysisResult(
            symbol=symbol,
            recommendation=recommendation,
            confidence=round(confidence, 1),
            summary=summary,
            strengths=strengths[:5],
            risks=risks[:5],
            technical_summary=technical_summary,
            fundamental_summary=fundamental_score,
            sentiment_summary=sentiment_summary if sentiment_summary else "Veri yok"
        )

    async def _llm_analysis(
        self,
        symbol: str,
        price: float,
        change_percent: float,
        volume: int,
        market_cap: Optional[float],
        pe_ratio: Optional[float],
        week52_high: float,
        week52_low: float,
        avg_volume: int,
        rsi: Optional[float],
        macd: Optional[float],
        signal: Optional[float],
        sma_20: Optional[float],
        sma_50: Optional[float],
        price_history: list[dict],
        news_sentiment: Optional[float],
        fundamental_score: Optional[float],
    ) -> AIAnalysisResult:
        """Use LLM API for analysis."""
        prompt = self._build_analysis_prompt(
            symbol, price, change_percent, volume, market_cap, pe_ratio,
            week52_high, week52_low, avg_volume, rsi, macd, signal,
            sma_20, sma_50, news_sentiment, fundamental_score
        )

        try:
            if self.provider == "openai":
                response = await self._call_openai(prompt)
            else:
                response = await self._call_anthropic(prompt)

            return self._parse_llm_response(response, symbol)
        except Exception as e:
            logger.error(f"LLM analysis failed for {symbol}: {e}")
            # Fallback to rule-based
            return self._rule_based_analysis(
                symbol, price, change_percent, volume, market_cap, pe_ratio,
                week52_high, week52_low, avg_volume, rsi, macd, signal,
                sma_20, sma_50, news_sentiment, fundamental_score
            )

    def _build_analysis_prompt(
        self,
        symbol: str,
        price: float,
        change_percent: float,
        volume: int,
        market_cap: Optional[float],
        pe_ratio: Optional[float],
        week52_high: float,
        week52_low: float,
        avg_volume: int,
        rsi: Optional[float],
        macd: Optional[float],
        signal: Optional[float],
        sma_20: Optional[float],
        sma_50: Optional[float],
        news_sentiment: Optional[float],
        fundamental_score: Optional[float],
    ) -> str:
        """Build the analysis prompt for LLM."""
        prompt = f"""Sen bir profesyonel borsa analistsin. Aşağıdaki {symbol} hisse senedi için kapsamlı bir teknik ve temel analiz yap.

## Güncel Veriler
- Fiyat: ${price:.2f}
- Günlük Değişim: {change_percent:+.2f}%
- İşlem Hacmi: {volume:,}
- Ortalama Hacim: {avg_volume:,}
- 52 Haftalık Yüksek: ${week52_high:.2f}
- 52 Haftalık Düşük: ${week52_low:.2f}
"""
        if market_cap:
            prompt += f"- Piyasa Değeri: ${market_cap/1e9:.2f}B\n"
        if pe_ratio:
            prompt += f"- P/E Oranı: {pe_ratio:.2f}\n"

        prompt += """
## Teknik Göstergeler
"""
        if rsi:
            prompt += f"- RSI(14): {rsi:.2f}"
            if rsi < 30:
                prompt += " (Aşırı Satım)\n"
            elif rsi > 70:
                prompt += " (Aşırı Alım)\n"
            else:
                prompt += "\n"
        if macd and signal:
            trend = "Boğa" if macd > signal else "Ayı"
            prompt += f"- MACD: {macd:.4f}, Sinyal: {signal:.4f} ({trend}趋势)\n"
        if sma_20 and sma_50:
            prompt += f"- SMA 20: ${sma_20:.2f}, SMA 50: ${sma_50:.2f}"
            if price > sma_20 > sma_50:
                prompt += " (Güçlü Yükseliş)\n"
            elif price < sma_20 < sma_50:
                prompt += " (Güçlü Düşüş)\n"
            else:
                prompt += "\n"

        prompt += "\n## Piyasa Analizi\n"
        if news_sentiment is not None:
            sentiment_label = "Pozitif" if news_sentiment > 30 else ("Negatif" if news_sentiment < -30 else "Nötr")
            prompt += f"- Haber Duygusu: {sentiment_label} ({news_sentiment:.1f})\n"
        if fundamental_score is not None:
            prompt += f"- Temel Skor: {fundamental_score:.0f}/100\n"

        prompt += f"""
## Görev
Türkçe olarak:
1. Hisse senedi için yatırım önerisi ver (AL/SAT/BEKLE)
2. Güven seviyesini yüzde olarak belirt (0-100)
3. Kısa ve öz bir özet yaz
4. 3-5 güçlü yan listele
5. 3-5 risk faktörü listele
6. Teknik analiz özeti yaz
7. Temel analiz özeti yaz

JSON formatında döndür:
{{
  "recommendation": "AL|SAT|BEKLE",
  "confidence": 0-100,
  "summary": "özet metni",
  "strengths": ["güçlü yan 1", "güçlü yan 2", ...],
  "risks": ["risk 1", "risk 2", ...],
  "technical_summary": "teknik özet",
  "fundamental_summary": "temel özet"
}}
"""
        return prompt

    async def _call_openai(self, prompt: str) -> str:
        """Call OpenAI API."""
        import openai
        client = openai.OpenAI(api_key=self.api_key)
        response = client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=2000
        )
        return response.choices[0].message.content

    async def _call_anthropic(self, prompt: str) -> str:
        """Call Anthropic Claude API."""
        import anthropic
        client = anthropic.Anthropic(api_key=self.api_key)
        response = client.messages.create(
            model=self.model,
            max_tokens=2000,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text

    def _parse_llm_response(self, response: str, symbol: str) -> AIAnalysisResult:
        """Parse LLM response into structured result."""
        import json
        import re

        # Extract JSON from response
        json_match = re.search(r'\{[\s\S]*\}', response)
        if not json_match:
            logger.warning(f"Could not parse LLM response for {symbol}, using fallback")
            return self._fallback_result(symbol)

        try:
            data = json.loads(json_match.group())
            return AIAnalysisResult(
                symbol=symbol,
                recommendation=data.get("recommendation", "BEKLE"),
                confidence=float(data.get("confidence", 50)),
                summary=data.get("summary", ""),
                strengths=data.get("strengths", []),
                risks=data.get("risks", []),
                technical_summary=data.get("technical_summary", ""),
                fundamental_summary=data.get("fundamental_summary", ""),
                sentiment_summary=data.get("sentiment_summary", "")
            )
        except (json.JSONDecodeError, KeyError) as e:
            logger.warning(f"Failed to parse LLM response: {e}")
            return self._fallback_result(symbol)

    def _fallback_result(self, symbol: str) -> AIAnalysisResult:
        """Return a basic fallback result."""
        return AIAnalysisResult(
            symbol=symbol,
            recommendation="BEKLE",
            confidence=50,
            summary=f"{symbol} için yeterli veri analiz edildi ancak detaylı öneri oluşturulamadı.",
            strengths=["Veri analizi tamamlandı"],
            risks=["Belirsiz piyasa koşulları"],
            technical_summary="Teknik göstergeler hesaplandı.",
            fundamental_summary="Veri mevcut.",
            sentiment_summary="Duygu analizi yapıldı."
        )


ai_analysis_service = AIAnalysisService()