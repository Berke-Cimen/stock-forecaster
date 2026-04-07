# 📈 Global Stock Forecasting System

Dünya borsaları için gelişmiş hisse senedi tahmin ve analiz platformu. Gerçek zamanlı fiyat takibi, teknik analiz göstergeleri, ML tabanlı tahminler, K-line patern tanıma, AI analiz ve ülke bazlı özel modüller.

**✨ Türkiye (BIST) · USA (NYSE/NASDAQ) · Avrupa (LSE/Euronext/XETRA) · Asya · Ve 60+ borsa!**

![Python](https://img.shields.io/badge/Python-3.11-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109-green.svg)
![React](https://img.shields.io/badge/React-18-61dafb.svg)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.4-orange.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 🚀 Yeni Özellikler (v2.0)

### 🕯️ K-Line Patern Tanıma (61 Patern)
Japon şamdan formasyonu analizi ile 61 farklı paterni otomatik olarak tanımlama:
- **Tek Mumlu Paternler**: Hammer, Doji, Marubozu, Spinning Top, Shooting Star, vb.
- **İkili Mumlu Paternler**: Engulfing, Piercing Line, Dark Cloud Cover, Harami, Tweezer Bottom/Top, vb.
- **Üçlü Mumlu Paternler**: Morning Star, Evening Star, Three White Soldiers, Three Black Crows, Abandoned Baby, vb.
- **Devam Paternleri**: Rising Three Methods, Falling Three Methods

### 🤖 AI Destekli Analiz
**Groq API** (ücretsiz, 500K token/gün) veya OpenAI/Claude ile:
- Kapsamlı teknik ve temel analiz
- AL/SAT/BEKLE önerileri
- Güven seviyesi hesaplama
- Güçlü yanlar ve risk faktörleri
- Türkçe açıklamalar

**HuggingFace BERT** ile Türkçe duygu analizi (KAP açıklamaları).

*(API key yoksa kural tabanlı fallback analiz kullanılır)*

### 💰 Fon Akışı Analizi
- Kurumsal (ana sermaye) giriş/çıkış analizi
- Bireysel (retail) yatırımcı akışı
- Chaikin Money Flow göstergesi
- Akış şiddeti ve yorumlama

### 📊 Maliyet Dağılımı (Chip Analizi)
- Fiyat seviyelerine göre hacim dağılımı
- Destek ve direnç seviyeleri
- Dominant maliyet alanı tespiti

### 👥 Ortaklık Analizi
- Büyük ortaklar listesi
- Kurumsal vs halka açık pay oranı
- İçeriden işlem (insider trading) analizi
- Sahiplik değişimleri

### 📈 K-Line (Candlestick) Grafikleri
ECharts ile profesyonel K-line grafikleri:
- Mum grafikleri (yeşil/kırmızı)
- Volume histogram
- SMA 20/50 overlay
- Zoom ve pan desteği

### ⚡ Backtesting
3 farklı strateji ile geçmiş performans testi:
- **SMA Crossover**: SMA 20/50 kesişimi
- **RSI**: Aşırı alım/satım (30/70) sinyalleri
- **MACD**: MACD/sinyal kesişimi

### 📰 Prophet Tahminleri
Facebook Prophet ile zaman serisi tahminleri:
- 5/10/30 günlük horizonlar
- Trend ve mevsimsellik analizi

### 🔄 WebSocket Gerçek Zamanlı Güncellemeler
Anlık fiyat değişiklikleri WebSocket üzerinden canlı olarak iletilir.

---

## 📊 Tüm Özellikler

### 📊 Gerçek Zamanlı Piyasa Takibi
Dünya genelinde 15'ten fazla borsa ve binlerce hisse senedi için anlık fiyat güncellemeleri.

### 📈 Teknik Analiz Göstergeleri
| Gösterge | Açıklama |
|-----------|----------|
| **RSI** | Göreceli Güç Endeksi - Aşırı alım/satım bölgeleri |
| **MACD** | Hareketli Ortalama Yakınsama/Iraksama |
| **Bollinger Bands** | Volatilite ve fiyat aralığı analizi |
| **SMA/EMA** | Basit ve Üstel Hareketli Ortalamalar |
| **VWAP** | Hacim Ağırlıklı Ortalama Fiyat |

### 🤖 ML Tahmin Modelleri
- **5/10/30 günlük** fiyat tahminleri (scikit-learn GradientBoostingRegressor)
- Prophet tabanlı zaman serisi tahminleri
- Güven aralıkları ile tahmin belirsizliği

### 🔔 Akıllı Sinyal Sistemi
Türkçe yorumlarla anlaşılır al/sat tavsiyeleri:
- RSI, MACD, Bollinger sinyalleri
- Destek/Direnç seviyeleri
- Hacim analizi
- Stop-loss ve hedef fiyat önerileri

### 💼 Portföy Yönetimi
- Çoklu hisse takibi
- Kar/Zarar hesaplama
- Performans analizi
- Portföy önerileri

### 🔔 Fiyat Alarmları
- Belirli fiyat seviyelerinde bildirim
- Kritik seviye uyarıları
- Trend değişim ikazları

## 🌍 Desteklenen Borsalar

| Bölge | Borsalar | Özel Modüller |
|-------|----------|---------------|
| 🇹🇷 **Türkiye** | BIST | KAP parser, Türkçe duygu analizi, BIST %10 limitleri, TCMB/TÜİK |
| 🇺🇸 **USA** | NYSE, NASDAQ, AMEX | YFinance, Finnhub |
| 🇬🇧 **Avrupa** | LSE, Euronext, XETRA | YFinance, Finnhub |
| 🇯🇵 **Asya** | TSE, SSE, HKEX, KOSPI, NSE | YFinance |
| 🇨🇳 **Çin** | Shanghai, Shenzhen | YFinance |
| 🌏 **Diğer** | TSX, ASX, B3, DFM | 60+ borsa destekli |

### 🇹🇷 Türkiye Özel Modülleri

```
turkey/
├── kap_service.py          # KAP - Kamuyu Aydınlatma Platformu
├── turkish_sentiment.py    # HuggingFace BERT Türkçe duygu analizi
├── bist_limits.py          # BIST %10 alt/üst limit kuralları
└── inflation_index.py     # TCMB döviz, TÜİK enflasyon
```

### 🌐 Ülke Servisleri

```
countries/
├── us_service.py    # ABD borsaları (NYSE, NASDAQ, AMEX)
└── eu_service.py   # Avrupa borsaları (LSE, Euronext, XETRA)
```

## 🤖 AI Entegrasyonu

### Çift AI API Desteği

| API | Model | Günlük Limit | Kullanım |
|-----|-------|---------------|----------|
| **Groq** | Llama 3.3 | 500K tokens | Hızlı, ücretsiz AI analiz |
| **HuggingFace** | Turkish BERT | - | Türkçe duygu analizi |

### Triple API Veri Kaynağı

```
┌─────────────────────────────────────┐
│         Veri Kaynakları              │
├─────────────┬───────────────────────┤
│  yFinance   │ Fiyatlar, tarihsel   │
│  Finnhub    │ Küresel arama, haber │
│  Alpha V.   │ FX, emtia, döviz     │
└─────────────┴───────────────────────┘
```

## 🏗️ Teknoloji Stack

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend                              │
│                    React 18 + Vite                          │
│               TailwindCSS + ECharts                          │
└────────────────────────────┬────────────────────────────────┘
                             │ REST API + WebSocket
┌────────────────────────────▼────────────────────────────────┐
│                         Backend                              │
│              Python 3.11 + FastAPI 0.109                     │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │  Stocks  │  │ Signals  │  │   ML     │  │Portfolio │   │
│  │  Routes  │  │ Service  │  │ Service  │  │ Service  │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │ Patterns │  │AI Analyze│  │Fund Flow │  │Backtest  │   │
│  │ Service  │  │ Service  │  │ Service  │  │ Service  │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │ Turkey   │  │ Country  │  │ Global   │  │  Groq    │   │
│  │ Service  │  │ Services │  │ Data     │  │ Service  │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└────────────────────────────┬────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────┐
│              Triple API: yFinance · Finnhub · Alpha Vantage │
└─────────────────────────────────────────────────────────────┘
```

## ⚡ Hızlı Başlangıç

### Manuel Kurulum

```bash
# Backend
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload

# Frontend (yeni terminal)
cd frontend
npm install
npm run dev
```

## 📡 API Kullanımı

### 🔎 Global Sembol Arama (Yahoo)
Tüm dünya borsalarında sembol/şirket araması:
```bash
GET /api/search?q=apple&limit=8
```

> İpucu: Yahoo Finance sembolü zaten suffix ile dönüyorsa (örn: `THYAO.IS`, `VOD.L`, `7203.T`), `exchange` parametresi vermeden direkt kullanabilirsiniz.

### Hisse Sorgulama
```bash
# Hisse bilgisi
GET /api/stocks/AAPL

# Anlık fiyat
GET /api/stocks/AAPL/price

# Tarihsel veri
GET /api/stocks/AAPL/history?period=3mo
```

### 🧩 MiniMax Prompt (Trade Plan)
MiniMax’e göndermek için hazır prompt + context üretir (MiniMax çağrısı yapmaz):
```bash
GET /api/stocks/AAPL/minimax-prompt
GET /api/stocks/THYAO/minimax-prompt?exchange=BIST
```

### K-Line Patern Analizi
```bash
# Tüm paternleri bul
GET /api/stocks/AAPL/patterns

# Son paternler
GET /api/stocks/AAPL/patterns/recent

# Özet sinyali
GET /api/stocks/AAPL/patterns/summary
```

### AI Analiz
```bash
# Kapsamlı AI analizi
GET /api/stocks/AAPL/ai-analysis

# Hızlı öneri
GET /api/stocks/AAPL/ai-analysis/quick
```

### Fon Akışı
```bash
# Fon akışı analizi
GET /api/stocks/AAPL/fund-flow

# Maliyet dağılımı
GET /api/stocks/AAPL/cost-distribution

# Para akışı göstergesi
GET /api/stocks/AAPL/money-flow
```

### Ortaklık Analizi
```bash
# Ortaklık bilgileri
GET /api/stocks/AAPL/shareholders

# Sahiplik değişimleri
GET /api/stocks/AAPL/ownership

# İçeriden işlemler
GET /api/stocks/AAPL/insider-trading
```

### Teknik Analiz
```bash
# Al/Sat sinyalleri
GET /api/stocks/AAPL/signals

# Tüm göstergeler
GET /api/stocks/AAPL/indicators

# Detaylı analiz raporu
GET /api/stocks/AAPL/analysis
```

### ML Tahminleri
```bash
# Fiyat tahmini (sklearn)
GET /api/stocks/AAPL/predictions?days=30

# Prophet tahminleri
GET /api/stocks/AAPL/predict/prophet

# Prophet tüm horizonlar
GET /api/stocks/AAPL/predict/prophet/all
```

### Backtesting
```bash
# Backtest çalıştır
GET /api/backtest/AAPL?strategy=sma_crossover&period=1y

# Stratejileri listele
GET /api/backtest/strategies
```

### Portföy
```bash
# Portföy oluştur
POST /api/portfolio
Content-Type: application/json
{"name": "My Portfolio", "stocks": ["AAPL", "GOOGL", "MSFT"]}

# Portföyü görüntüle
GET /api/portfolio

# Öneriler al
GET /api/portfolio/suggestions
```

## 📁 Proje Yapısı

```
stock-forecaster/
├── backend/
│   ├── app/
│   │   ├── api/routes/          # API endpointleri
│   │   │   ├── stocks.py        # Hisse verileri
│   │   │   ├── signals.py       # Teknik sinyaller
│   │   │   ├── predictions.py   # ML tahminleri
│   │   │   ├── portfolio.py     # Portföy yönetimi
│   │   │   ├── alerts.py        # Fiyat alarmları
│   │   │   ├── patterns.py      # K-line patern analizi
│   │   │   ├── ai_analysis.py   # AI destekli analiz
│   │   │   ├── fund_flow.py     # Fon akışı analizi
│   │   │   ├── shareholders.py  # Ortaklık analizi
│   │   │   ├── backtest.py      # Backtesting
│   │   │   └── prophet_predictions.py # Prophet tahminleri
│   │   ├── services/            # İş mantığı
│   │   │   ├── ml_service.py    # ML tahmin motoru (sklearn)
│   │   │   ├── signal_service.py # Sinyal hesaplama
│   │   │   ├── price_service.py  # Fiyat verileri
│   │   │   ├── pattern_service.py # 61 K-line patern tanıma
│   │   │   ├── ai_analysis_service.py # AI analiz
│   │   │   ├── fund_flow_service.py # Fon/maliyet analizi
│   │   │   ├── shareholder_service.py # Ortaklık analizi
│   │   │   ├── backtest_service.py # Backtesting
│   │   │   ├── prophet_service.py # Prophet tahmin
│   │   │   ├── sentiment_service.py # Duygu analizi
│   │   │   ├── global_data_service.py # Finnhub API
│   │   │   ├── groq_service.py   # Groq AI
│   │   │   ├── rag_service.py    # RAG context
│   │   │   ├── chat_memory.py   # Chat history
│   │   │   ├── countries/        # Ülke bazlı servisler
│   │   │   │   ├── us_service.py
│   │   │   │   └── eu_service.py
│   │   │   └── turkey/           # Türkiye özel
│   │   │       ├── kap_service.py
│   │   │       ├── turkish_sentiment.py
│   │   │       ├── bist_limits.py
│   │   │       └── inflation_index.py
│   │   └── models/              # Veri modelleri
│   │       ├── stock.py          # Stock + StockExchange
│   │       └── turkey_data.py    # BIST özel
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/           # UI bileşenleri
│   │   │   ├── CandlestickChart.tsx # K-line grafik
│   │   │   ├── PriceChart.tsx     # Fiyat grafiği
│   │   │   └── ...
│   │   ├── pages/               # Sayfalar
│   │   │   └── StockDetail.tsx  # Hisse detay (yeni sekmeler)
│   │   ├── hooks/               # Custom hooks
│   │   └── services/            # API servisleri
│   └── package.json
│
└── README.md
```

### Testler
```
tests/
└── unit/                    # Unit testler
    ├── test_price_service.py
    ├── test_turkey_services.py
    └── test_country_services.py
```

## 🎯 Signal Örnekleri

```json
{
  "indicator": "RSI",
  "signal": "AL",
  "value": 28.5,
  "message": "RSI: 28.5 - RSI aşırı satım bölgesinde. Fiyat 150$ın altına düşerse ALIM fırsatı olabilir.",
  "stop_loss": 142.5,
  "confidence": 0.8
}
```

## ⚙️ Konfigürasyon

### Ortam Değişkenleri

```env
# Backend (.env)
DEBUG=false
PORT=8000
CORS_ORIGIN=http://localhost

# AI API'leri (en az biri gerekli)
GROQ_API_KEY=gsk_...           # Groq - Ücretsiz, hızlı
OPENAI_API_KEY=sk-...          # OpenAI GPT-4
ANTHROPIC_API_KEY=sk-ant-...   # Claude

# Veri API'leri
FINNHUB_API_KEY=...            # Finnhub - Küresel veri
ALPHA_VANTAGE_API_KEY=...      # Alpha Vantage - FX/Emtia

# HuggingFace (Türkçe duygu analizi için)
HUGGINGFACE_API_KEY=hf_...

# Frontend (.env)
VITE_API_URL=http://localhost:8000
```

## 📊 Desteklenen Göstergeler ve Özellikler

| Özellik | Tip | Durum |
|---------|-----|-------|
| RSI | Momentum | ✅ |
| MACD | Trend | ✅ |
| Bollinger Bands | Volatilite | ✅ |
| SMA | Trend | ✅ |
| EMA | Trend | ✅ |
| VWAP | Hacim | ✅ |
| Volume | Hacim | ✅ |
| **K-Line Patterns** | Teknik | ✅ (61) |
| **AI Analysis** | Yapay Zeka | ✅ |
| **Fund Flow** | Analiz | ✅ |
| **Shareholders** | Analiz | ✅ |
| **Backtesting** | Strateji | ✅ |
| **Prophet** | Tahmin | ✅ |
| **WebSocket** | Real-time | ✅ |
| **Groq AI** | AI | ✅ |
| **Country Services** | Ülke | ✅ |
| **Turkey Modules** | Türkiye | ✅ |
| **K-Line Patterns** | Teknik | ✅ (61) |
| **AI Analysis** | Yapay Zeka | ✅ |
| **Fund Flow** | Analiz | ✅ |
| **Shareholders** | Analiz | ✅ |
| **Backtesting** | Strateji | ✅ |
| **Prophet** | Tahmin | ✅ |
| **WebSocket** | Real-time | ✅ |

## 📜 Lisans

MIT License - Detaylar için [LICENSE](LICENSE) dosyasına bakın.

---

**Yapımcı:** Berke Çimen

*Her yatırım risk içerir. Buradaki bilgiler yatırım tavsiyesi değildir.*
