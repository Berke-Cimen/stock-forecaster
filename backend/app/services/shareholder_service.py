import logging
from typing import Optional
from dataclasses import dataclass
import pandas as pd

logger = logging.getLogger(__name__)


@dataclass
class ShareholderData:
    """Shareholder analysis data."""
    symbol: str
    major_shareholders: list[dict]
    insider_transactions: list[dict]
    institutional_holding_percent: float
    public_shares_percent: float
    float_shares: int
    ownership_summary: str
    insider_sentiment: str  # "positive", "negative", "neutral"


@dataclass
class OwnershipChange:
    """Ownership change data."""
    period: str
    institutional_shares: float  # As percentage
    public_shares: float
    change_type: str  # "increased", "decreased", "unchanged"
    change_amount: float
    interpretation: str


class ShareholderService:
    """Service for shareholder and ownership analysis."""

    def __init__(self):
        self._cache: dict = {}
        self.cache_ttl = 3600  # 1 hour

    async def get_shareholder_info(self, symbol: str) -> ShareholderData:
        """
        Get comprehensive shareholder information.

        Args:
            symbol: Stock symbol

        Returns:
            ShareholderData with ownership information
        """
        import yfinance as yf

        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info

            # Extract major shareholders
            major_holders = self._get_major_holders(ticker, info)
            insider_transactions = self._get_insider_transactions(ticker)

            # Calculate ownership percentages
            total_holders = info.get('totalholders', 0)
            if total_holders == 0:
                # Estimate from available data
                institutional = info.get('institutional_holders', 0)
                public = 100 - institutional if institutional else 0
            else:
                institutional = 0  # Will use major_holders data

            # Use major_holders data if available
            if major_holders:
                inst_pct = sum(h.get('percentage', 0) for h in major_holders if h.get('type') == 'institutional')
                inst_pct = max(0, min(100, inst_pct))
            else:
                inst_pct = info.get('institutional_holding_percent', 0) * 100 if info.get('institutional_holding_percent') else 0

            public_pct = 100 - inst_pct

            # Float shares
            shares_outstanding = info.get('shares_outstanding', 0)
            related_to_shares = info.get('related_to_shares', 0)
            float_shares = related_to_shares if related_to_shares > 0 else int(shares_outstanding * 0.85)

            # Insider sentiment
            insider_sentiment = self._calculate_insider_sentiment(insider_transactions)

            # Ownership summary
            ownership_summary = self._generate_ownership_summary(
                major_holders, inst_pct, public_pct, insider_sentiment
            )

            return ShareholderData(
                symbol=symbol,
                major_shareholders=major_holders[:10],  # Top 10
                insider_transactions=insider_transactions[:20],  # Last 20
                institutional_holding_percent=round(inst_pct, 2),
                public_shares_percent=round(public_pct, 2),
                float_shares=float_shares,
                ownership_summary=ownership_summary,
                insider_sentiment=insider_sentiment
            )

        except Exception as e:
            logger.error(f"Error getting shareholder info for {symbol}: {e}")
            return self._empty_shareholder_data(symbol)

    def _get_major_holders(self, ticker, info: dict) -> list[dict]:
        """Get major shareholders from yfinance."""
        major_holders = []

        try:
            # Try to get major holders from yfinance
            holders = ticker.major_holders
            if holders is not None and not holders.empty:
                if len(holders) >= 2:
                    # Format: [0] = Holder name, [1] = Shares/Percentage
                    for idx, row in holders.iterrows():
                        if len(row) >= 2:
                            major_holders.append({
                                "holder": str(row.iloc[0]).replace('%', '').strip(),
                                "shares": float(row.iloc[1]) if pd.notna(row.iloc[1]) else 0,
                                "percentage": float(row.iloc[1]) if pd.notna(row.iloc[1]) else 0,
                                "type": "institutional" if idx < 5 else "other"
                            })
        except Exception as e:
            logger.debug(f"Could not get major holders: {e}")

        # If no data, use info
        if not major_holders:
            try:
                # Try to extract from info
                major_shareholders = info.get('major_shareholders', [])
                if major_shareholders:
                    for holder in major_shareholders[:10]:
                        major_holders.append({
                            "holder": holder.get('name', 'Unknown'),
                            "shares": holder.get('shares', 0),
                            "percentage": holder.get('percentage', 0),
                            "type": "institutional"
                        })
            except Exception:
                pass

        return major_holders

    def _get_insider_transactions(self, ticker) -> list[dict]:
        """Get insider transactions from yfinance."""
        transactions = []

        try:
            # Try to get insider transactions
            insider = ticker.insider_transactions
            if insider is not None and not insider.empty:
                for idx, row in insider.iterrows():
                    transaction = {
                        "name": str(row.get('Name', row.get('name', 'Unknown'))),
                        "shares": float(row.get('Shares', 0)),
                        "price": float(row.get('Price', 0)),
                        "date": str(row.get('Date', row.get('date', ''))),
                        "type": "BUY" if row.get('Transaction', '').upper() in ['BUY', 'PURCHASE', 'J', 'J-5'] else "SELL",
                        "value": float(row.get('Value', 0))
                    }
                    transactions.append(transaction)
        except Exception as e:
            logger.debug(f"Could not get insider transactions: {e}")

        # If still empty, try alternative approach
        if not transactions:
            try:
                # Try to get insider purchases directly
                purchases = ticker.insider_purchases
                if purchases is not None and not purchases.empty:
                    for idx, row in purchases.iterrows():
                        transactions.append({
                            "name": str(row.get('Name', 'Unknown')),
                            "shares": float(row.get('Shares', 0)),
                            "price": float(row.get('Price', 0)),
                            "date": str(row.get('Date', '')),
                            "type": "BUY",
                            "value": float(row.get('Value', 0))
                        })
            except Exception:
                pass

        return transactions

    def _calculate_insider_sentiment(self, transactions: list[dict]) -> str:
        """Calculate insider trading sentiment."""
        if not transactions:
            return "neutral"

        buy_count = sum(1 for t in transactions if t.get('type') == 'BUY')
        sell_count = sum(1 for t in transactions if t.get('type') == 'SELL')

        buy_shares = sum(t.get('shares', 0) for t in transactions if t.get('type') == 'BUY')
        sell_shares = sum(t.get('shares', 0) for t in transactions if t.get('type') == 'SELL')

        total_transactions = len(transactions)
        if total_transactions == 0:
            return "neutral"

        # Weighted analysis based on shares and transaction count
        buy_ratio = buy_count / total_transactions
        share_buy_ratio = buy_shares / (buy_shares + sell_shares) if (buy_shares + sell_shares) > 0 else 0.5

        # Combined score
        combined = (buy_ratio + share_buy_ratio) / 2

        if combined > 0.6:
            return "positive"
        elif combined < 0.4:
            return "negative"
        else:
            return "neutral"

    def _generate_ownership_summary(
        self,
        major_holders: list[dict],
        institutional_pct: float,
        public_pct: float,
        insider_sentiment: str
    ) -> str:
        """Generate a human-readable ownership summary."""
        parts = []

        if institutional_pct > 70:
            parts.append(f"Yüksek kurumsal sahiplik (%{institutional_pct:.0f}) - uzun vadeli yatırımcılar ağırlıklı")
        elif institutional_pct > 40:
            parts.append(f"Orta düzey kurumsal sahiplik (%{institutional_pct:.0f})")
        else:
            parts.append(f"Düşük kurumsal sahiplik (%{institutional_pct:.0f}) - bireysel yatırımcı ağırlıklı")

        if insider_sentiment == "positive":
            parts.append("İçeriden satın alma aktivitesi gözlemleniyor - yönetim güveni yüksek")
        elif insider_sentiment == "negative":
            parts.append("İçeriden satış aktivitesi gözlemleniyor - temkinli olunmalı")
        else:
            parts.append("Önemli içeriden işlem aktivitesi yok")

        if major_holders and len(major_holders) > 0:
            top_holder = major_holders[0].get('holder', 'Bilinmiyor')
            top_pct = major_holders[0].get('percentage', 0)
            parts.append(f"En büyük paydaş: {top_holder} (%{top_pct:.1f})")

        return ". ".join(parts)

    def _empty_shareholder_data(self, symbol: str) -> ShareholderData:
        """Return empty shareholder data."""
        return ShareholderData(
            symbol=symbol,
            major_shareholders=[],
            insider_transactions=[],
            institutional_holding_percent=0,
            public_shares_percent=100,
            float_shares=0,
            ownership_summary="Veri bulunamadı.",
            insider_sentiment="neutral"
        )

    async def get_ownership_changes(self, symbol: str) -> list[OwnershipChange]:
        """
        Get historical ownership changes.

        Args:
            symbol: Stock symbol

        Returns:
            List of OwnershipChange data for different periods
        """
        # Note: yfinance provides limited historical ownership data
        # This returns estimated changes based on available information
        import yfinance as yf

        changes = []

        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info

            # Get current state
            current_inst = info.get('institutional_holding_percent', 0) * 100 or 50

            # Historical comparison is limited in yfinance
            # We'll provide a simplified estimation based on quarter-over-quarter changes
            quarterly_changes = [
                {
                    "period": "Son Çeyrek",
                    "institutional": current_inst,
                    "public": 100 - current_inst,
                    "change": 0,
                    "interpretation": "Mevcut çeyrek verileri"
                }
            ]

            # Create estimated changes
            # Note: Real implementation would require a data provider with historical ownership data
            changes.append(OwnershipChange(
                period="Son Çeyrek",
                institutional_shares=current_inst,
                public_shares=100 - current_inst,
                change_type="unchanged",
                change_amount=0,
                interpretation="Kurumsal sahiplik stabil seyrediyor"
            ))

        except Exception as e:
            logger.error(f"Error getting ownership changes for {symbol}: {e}")

        return changes


shareholder_service = ShareholderService()