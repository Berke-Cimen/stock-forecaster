import re
import logging

logger = logging.getLogger(__name__)


class SentimentService:
    def __init__(self):
        # Comprehensive Turkish financial sentiment lexicon
        self.positive_words = {
            # Strong positive (weight: 1.0)
            "yükseliş": 1.0, "yükseldi": 1.0, "yükselecek": 1.0, "yükseliyor": 1.0,
            "artış": 0.9, "arttı": 0.9, "artacak": 0.9, "artıyor": 0.9,
            "kar": 0.8, "kar etti": 1.0, "kar artışı": 1.0, "karlı": 0.8,
            "büyüme": 0.9, "büyüdü": 0.9, "büyüyecek": 0.9, "büyüyor": 0.9,
            "pozitif": 0.7, "pozitif sonuç": 0.8,
            "güçlü": 0.7, "güçlendi": 0.8, "güçlenecek": 0.8, "güçleniyor": 0.8,
            "kazanç": 0.8, "kazandı": 0.8, "kazanacak": 0.9,
            "rekor": 0.9, "rekor kırdı": 1.0, "rekor tazeledi": 1.0,
            "zirve": 0.9, "en yüksek": 0.8,
            "fiyat": 0.3, "fiyat artışı": 0.8,
            "yatırım": 0.4, "yatırım yap": 0.6,
            "başarılı": 0.7, "başarı": 0.7,
            "umut": 0.5, "umut verici": 0.7,
            "iyimser": 0.6, "iyimserlik": 0.6,
            "dünya": 0.2,  # neutral context marker
            "borsa": 0.2, "endeks": 0.2,
            "yukarı": 0.5, "yukarı yönlü": 0.7,
            "al": 0.4, "alım": 0.5, "alım fırsatı": 0.7,
            "tut": 0.3, "tutulmalı": 0.4,
            "hedef": 0.3, "hedef fiyat": 0.5,
            "beklenti": 0.3, "pozitif beklenti": 0.6,
            "çıkış": 0.5, "yukarı çıkış": 0.7,
            "kazan": 0.6, "kazanma": 0.6,
            "değer": 0.3, "değer kazandı": 0.7,
            "favori": 0.4,
            "öneri": 0.3, "alım önerisi": 0.7,
        }

        self.negative_words = {
            # Strong negative (weight: -1.0)
            "düşüş": -1.0, "düştü": -1.0, "düşecek": -1.0, "düşüyor": -1.0,
            "çöküş": -1.0, "çöktü": -1.0, "çökecek": -1.0,
            "zarar": -0.9, "zarar etti": -1.0, "zarar etti": -1.0, "zararlı": -0.8,
            "negatif": -0.7, "negatif sonuç": -0.8,
            "zayıf": -0.6, "zayıfladı": -0.7, "zayıflayacak": -0.7,
            "kayıp": -0.8, "kaybetti": -0.8, "kaybedecek": -0.9,
            "risk": -0.5, "riskli": -0.6, "yüksek risk": -0.8,
            "düşük": -0.3, "en düşük": -0.5,
            "aşağı": -0.5, "aşağı yönlü": -0.7,
            "sat": -0.4, "satım": -0.5, "satış": -0.5, "satış baskısı": -0.7,
            "kaçış": -0.6, "sermaye kaçışı": -0.9,
            "korku": -0.6, "panik": -0.7, "tedirginlik": -0.5,
            "belirsizlik": -0.5, "belirsiz": -0.5,
            "jeopolitik": -0.4,
            "kriz": -0.8, "kriz dönemi": -0.9,
            "durgunluk": -0.7, "resesyon": -0.8,
            "iflas": -1.0, "iflasa": -1.0,
            "borç": -0.5, "borçlanma": -0.6,
            "enolasyon": -0.4, "faiz": -0.3,
            "uyarı": -0.4, "kırmızı": -0.5,
            "düşüş riski": -0.8, "satım fırsatı": -0.6,
            "negatif ayrışma": -0.7,
            "para kaybı": -0.8,
            "batık": -0.8,
        }

        # Negation words that flip sentiment
        self.negation_words = {"değil", "yok", "hayır", "hiç", "olumsuz", "artık", "kadar"}

        # Intensifier words
        self.intensifiers = {
            "çok": 1.3, "oldukça": 1.2, "son derece": 1.4,
            "aşırı": 1.4, "son derece": 1.4, " son": 1.2,
            "biraz": 0.8, "oldu": 0.9, "görece": 0.9
        }

    def analyze_sentiment(self, text: str) -> dict:
        """Analyze sentiment of Turkish financial text."""
        if not text or not isinstance(text, str):
            return {"sentiment": "nötr", "score": 0.0}

        text_lower = text.lower()
        words = re.findall(r'\b\w+\b', text_lower)

        pos_score = 0.0
        neg_score = 0.0
        pos_count = 0
        neg_count = 0

        for i, word in enumerate(words):
            # Check negation context
            negation = False
            if i > 0 and words[i-1] in self.negation_words:
                negation = True

            # Check for positive matches
            if word in self.positive_words:
                weight = self.positive_words[word]

                # Check if preceded by intensifier
                if i > 0 and words[i-1] in self.intensifiers:
                    weight *= self.intensifiers[words[i-1]]

                # Apply negation
                if negation:
                    weight *= -0.5

                pos_score += weight
                pos_count += 1

            # Check for negative matches
            if word in self.negative_words:
                weight = self.negative_words[word]

                if i > 0 and words[i-1] in self.intensifiers:
                    weight *= self.intensifiers[words[i-1]]

                # Negation flips negative to positive
                if negation:
                    weight *= -0.5

                neg_score += abs(weight)
                neg_count += 1

        # Calculate final score
        total = pos_count + neg_count
        if total == 0:
            return {"sentiment": "nötr", "score": 0.0}

        # Net score
        net_score = (pos_score - neg_score) / total

        # Normalize to -1 to 1 range
        net_score = max(-1, min(1, net_score))

        # Determine sentiment label
        if net_score > 0.2:
            sentiment = "pozitif"
        elif net_score < -0.2:
            sentiment = "negatif"
        else:
            sentiment = "nötr"

        return {
            "sentiment": sentiment,
            "score": round(net_score, 2),
            "details": {
                "pos_count": pos_count,
                "neg_count": neg_count,
                "pos_score": round(pos_score, 2),
                "neg_score": round(neg_score, 2)
            }
        }

    def batch_analyze(self, texts: list[str]) -> list[dict]:
        """Analyze sentiment for multiple texts."""
        return [self.analyze_sentiment(text) for text in texts]


sentiment_service = SentimentService()
