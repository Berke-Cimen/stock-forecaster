import { useState, useEffect } from 'react'
import { useParams, useSearchParams } from 'react-router-dom'
import { useAnalysis } from '../hooks/useSignals'
import { usePortfolio } from '../hooks/usePortfolio'
import SignalCard from '../components/SignalCard'
import IndicatorCard from '../components/IndicatorCard'
import PriceChart from '../components/PriceChart'
import CandlestickChart from '../components/CandlestickChart'
import { useStock } from '../hooks/useStock'

const API_BASE = 'http://localhost:8000/api'

type TabType = 'overview' | 'patterns' | 'ai' | 'flow' | 'shareholders'

interface PatternData {
  bullish_signals: Array<{ date: string; pattern: string; type: string }>
  bearish_signals: Array<{ date: string; pattern: string; type: string }>
  neutral_signals: Array<{ date: string; pattern: string; type: string }>
}

interface AIData {
  recommendation: string
  confidence: number
  summary: string
  strengths: string[]
  risks: string[]
  technical_summary: string
  fundamental_summary: string
  sentiment_summary: string
}

interface FundFlowData {
  main_inflow: number
  main_outflow: number
  net_main_flow: number
  net_retail_flow: number
  flow_intensity: number
  direction: string
  interpretation: string
}

interface ShareholderData {
  major_shareholders: Array<{ holder: string; percentage: number; type: string }>
  institutional_holding_percent: number
  public_shares_percent: number
  insider_sentiment: string
  ownership_summary: string
}

export default function StockDetail() {
  const { symbol } = useParams<{ symbol: string }>()
  const [searchParams] = useSearchParams()
  const exchange = searchParams.get('exchange') || undefined

  const { analysis, loading, error } = useAnalysis(symbol!, exchange)
  const { history } = useStock(symbol!, exchange)
  const { addHolding } = usePortfolio()

  const [activeTab, setActiveTab] = useState<TabType>('overview')
  const [patterns, setPatterns] = useState<PatternData | null>(null)
  const [aiAnalysis, setAIAnalysis] = useState<AIData | null>(null)
  const [fundFlow, setFundFlow] = useState<FundFlowData | null>(null)
  const [shareholders, setShareholders] = useState<ShareholderData | null>(null)
  const [loadingNew, setLoadingNew] = useState(false)

  // Fetch new data when tab changes
  useEffect(() => {
    if (!symbol) return

    const fetchData = async () => {
      setLoadingNew(true)
      try {
        if (activeTab === 'patterns') {
          const res = await fetch(`${API_BASE}/stocks/${symbol}/patterns${exchange ? `?exchange=${exchange}` : ''}`)
          if (res.ok) setPatterns(await res.json())
        } else if (activeTab === 'ai') {
          const res = await fetch(`${API_BASE}/stocks/${symbol}/ai-analysis${exchange ? `?exchange=${exchange}` : ''}`)
          if (res.ok) setAIAnalysis(await res.json())
        } else if (activeTab === 'flow') {
          const res = await fetch(`${API_BASE}/stocks/${symbol}/fund-flow`)
          if (res.ok) setFundFlow(await res.json())
        } else if (activeTab === 'shareholders') {
          const res = await fetch(`${API_BASE}/stocks/${symbol}/shareholders`)
          if (res.ok) setShareholders(await res.json())
        }
      } catch (e) {
        console.error('Error fetching data:', e)
      } finally {
        setLoadingNew(false)
      }
    }

    fetchData()
  }, [symbol, exchange, activeTab])

  if (loading) {
    return <div className="text-center py-20 text-gray-400">Yükleniyor...</div>
  }

  if (error || !analysis) {
    return <div className="text-center py-20 text-red-400">{error || 'Hisse bulunamadı'}</div>
  }

  const verdictColors: Record<string, string> = {
    'ALIM_DUSUN': 'bg-green-500',
    'SAT': 'bg-red-500',
    'TUT': 'bg-blue-500',
    'UZAK_DUR': 'bg-gray-500',
    'BEKLE': 'bg-yellow-500',
  }

  const tabs: { id: TabType; label: string }[] = [
    { id: 'overview', label: 'Genel Bakış' },
    { id: 'patterns', label: 'Paternler' },
    { id: 'ai', label: 'AI Analiz' },
    { id: 'flow', label: 'Fon Akışı' },
    { id: 'shareholders', label: 'Ortaklık' },
  ]

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gray-800 rounded-lg p-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold">{analysis.symbol}</h1>
            <p className="text-gray-400">{analysis.exchange}</p>
          </div>
          <div className="text-right">
            <div className="text-3xl font-bold">${analysis.current_price.toFixed(2)}</div>
            <div className={`text-lg ${analysis.change_percent >= 0 ? 'text-green-400' : 'text-red-400'}`}>
              {analysis.change_percent >= 0 ? '+' : ''}{analysis.change_percent.toFixed(2)}%
            </div>
          </div>
        </div>
      </div>

      {/* Tabs */}
      <div className="bg-gray-800 rounded-lg">
        <div className="flex border-b border-gray-700">
          {tabs.map(tab => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`px-6 py-3 font-medium transition-colors ${
                activeTab === tab.id
                  ? 'text-green-400 border-b-2 border-green-400'
                  : 'text-gray-400 hover:text-white'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        <div className="p-6">
          {loadingNew ? (
            <div className="text-center py-10 text-gray-400">Yükleniyor...</div>
          ) : (
            <>
              {activeTab === 'overview' && (
                <>
                  {/* Overall Verdict */}
                  <div className={`${verdictColors[analysis.verdict.action] || 'bg-gray-500'} rounded-lg p-6 mb-6`}>
                    <div className="flex items-center justify-between">
                      <div>
                        <h2 className="text-xl font-bold">
                          {analysis.verdict.action === 'ALIM_DUSUN' ? '⬆️ ALIM DÜŞÜN' :
                           analysis.verdict.action === 'SAT' ? '⬇️ SATIM' :
                           analysis.verdict.action === 'TUT' ? '💼 TUT' :
                           analysis.verdict.action === 'UZAK_DUR' ? '⛔ UZAK DUR' :
                           '⏸️ BEKLE'}
                        </h2>
                        <p className="mt-2 text-lg">{analysis.verdict.reason}</p>
                      </div>
                      <div className="text-right text-sm opacity-80">
                        Güven: %{Math.round(analysis.verdict.confidence * 100)}
                      </div>
                    </div>
                  </div>

                  {/* Price Levels */}
                  <div className="bg-gray-700 rounded-lg p-6 mb-6">
                    <h3 className="text-lg font-bold mb-4">Fiyat Seviyeleri</h3>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                      <div className="bg-gray-600 rounded-lg p-4">
                        <div className="text-gray-400 text-sm">Destek</div>
                        <div className="text-xl font-bold text-green-400">${analysis.price_levels.support}</div>
                      </div>
                      <div className="bg-gray-600 rounded-lg p-4">
                        <div className="text-gray-400 text-sm">Direnç</div>
                        <div className="text-xl font-bold text-red-400">${analysis.price_levels.resistance}</div>
                      </div>
                      <div className="bg-gray-600 rounded-lg p-4">
                        <div className="text-gray-400 text-sm">Stop-Loss</div>
                        <div className="text-xl font-bold text-red-400">${analysis.price_levels.stop_loss}</div>
                      </div>
                      <div className="bg-gray-600 rounded-lg p-4">
                        <div className="text-gray-400 text-sm">Hedef</div>
                        <div className="text-xl font-bold text-green-400">${analysis.price_levels.target}</div>
                      </div>
                    </div>
                    {analysis.suggestions.risk_reward && (
                      <div className="mt-4 text-center">
                        <span className="text-gray-400">Risk/Ödül: </span>
                        <span className="font-bold text-white">{analysis.suggestions.risk_reward}</span>
                      </div>
                    )}
                  </div>

                  {/* Chart */}
                  {history.length > 0 && (
                    <>
                      <PriceChart data={history} symbol={analysis.symbol} />
                      <CandlestickChart data={history} symbol={analysis.symbol} height={350} />
                    </>
                  )}

                  {/* Signals */}
                  <div className="bg-gray-700 rounded-lg p-6 mt-6">
                    <h3 className="text-lg font-bold mb-4">Teknik Sinyaller</h3>
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                      {analysis.signals.signals.map((signal, i) => (
                        <SignalCard key={i} signal={signal} />
                      ))}
                    </div>
                    <div className="mt-4 p-4 bg-gray-600 rounded-lg">
                      <p className="text-center text-lg font-semibold">{analysis.signals.summary}</p>
                    </div>
                  </div>

                  {/* Technical Indicators */}
                  <div className="bg-gray-700 rounded-lg p-6 mt-6">
                    <h3 className="text-lg font-bold mb-4">Teknik Göstergeler</h3>
                    <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-4">
                      <IndicatorCard
                        name="RSI"
                        value={analysis.indicators.rsi}
                        interpretation={analysis.indicators.rsi ? (
                          analysis.indicators.rsi < 30 ? 'Aşırı satım' :
                          analysis.indicators.rsi > 70 ? 'Aşırı alım' : 'Nötr'
                        ) : undefined}
                      />
                      <IndicatorCard name="MACD" value={analysis.indicators.macd} />
                      <IndicatorCard name="MACD Sinyal" value={analysis.indicators.macd_signal} />
                      <IndicatorCard name="Bollinger Üst" value={analysis.indicators.bollinger_upper} />
                      <IndicatorCard name="Bollinger Orta" value={analysis.indicators.bollinger_middle} />
                      <IndicatorCard name="Bollinger Alt" value={analysis.indicators.bollinger_lower} />
                      <IndicatorCard name="SMA 20" value={analysis.indicators.sma_20} />
                      <IndicatorCard name="SMA 50" value={analysis.indicators.sma_50} />
                      <IndicatorCard name="SMA 200" value={analysis.indicators.sma_200} />
                      <IndicatorCard name="EMA 12" value={analysis.indicators.ema_12} />
                      <IndicatorCard name="EMA 26" value={analysis.indicators.ema_26} />
                      <IndicatorCard name="VWAP" value={analysis.indicators.vwap} />
                    </div>
                  </div>

                  {/* Predictions */}
                  <div className="bg-gray-700 rounded-lg p-6 mt-6">
                    <h3 className="text-lg font-bold mb-4">ML Tahminleri</h3>
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                      {(['5_day', '10_day', '30_day'] as const).map(horizon => {
                        const pred = analysis.predictions[horizon]
                        return (
                          <div key={horizon} className="bg-gray-600 rounded-lg p-4">
                            <div className="text-gray-400 text-sm">
                              {horizon === '5_day' ? '5 Gün' : horizon === '10_day' ? '10 Gün' : '30 Gün'}
                            </div>
                            <div className={`text-2xl font-bold mt-1 ${
                              pred.change_percent >= 0 ? 'text-green-400' : 'text-red-400'
                            }`}>
                              {pred.change_percent >= 0 ? '+' : ''}{pred.change_percent}%
                            </div>
                            <div className="text-sm text-gray-400 mt-1">
                              Hedef: ${pred.predicted_price}
                            </div>
                            <div className="text-xs text-gray-500 mt-1">
                              Aralık: ${pred.confidence_low} - ${pred.confidence_high}
                            </div>
                          </div>
                        )
                      })}
                    </div>
                  </div>
                </>
              )}

              {activeTab === 'patterns' && patterns && (
                <div className="space-y-6">
                  <h3 className="text-xl font-bold">K-Line Patern Analizi</h3>

                  {/* Summary */}
                  <div className="grid grid-cols-3 gap-4">
                    <div className="bg-green-900/30 border border-green-600 rounded-lg p-4 text-center">
                      <div className="text-3xl font-bold text-green-400">{patterns.bullish_signals?.length || 0}</div>
                      <div className="text-gray-400">Boğa Paterni</div>
                    </div>
                    <div className="bg-red-900/30 border border-red-600 rounded-lg p-4 text-center">
                      <div className="text-3xl font-bold text-red-400">{patterns.bearish_signals?.length || 0}</div>
                      <div className="text-gray-400">Ayı Paterni</div>
                    </div>
                    <div className="bg-gray-700 rounded-lg p-4 text-center">
                      <div className="text-3xl font-bold text-gray-400">{patterns.neutral_signals?.length || 0}</div>
                      <div className="text-gray-400">Nötr Paterni</div>
                    </div>
                  </div>

                  {/* Bullish Patterns */}
                  {patterns.bullish_signals && patterns.bullish_signals.length > 0 && (
                    <div className="bg-gray-700 rounded-lg p-4">
                      <h4 className="text-green-400 font-bold mb-3">⬆️ Boğa Paternleri</h4>
                      <div className="space-y-2">
                        {patterns.bullish_signals.slice(0, 10).map((p, i) => (
                          <div key={i} className="flex justify-between items-center bg-gray-600 rounded p-2">
                            <span className="text-white">{p.pattern}</span>
                            <span className="text-gray-400 text-sm">{p.date}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Bearish Patterns */}
                  {patterns.bearish_signals && patterns.bearish_signals.length > 0 && (
                    <div className="bg-gray-700 rounded-lg p-4">
                      <h4 className="text-red-400 font-bold mb-3">⬇️ Ayı Paternleri</h4>
                      <div className="space-y-2">
                        {patterns.bearish_signals.slice(0, 10).map((p, i) => (
                          <div key={i} className="flex justify-between items-center bg-gray-600 rounded p-2">
                            <span className="text-white">{p.pattern}</span>
                            <span className="text-gray-400 text-sm">{p.date}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Neutral Patterns */}
                  {patterns.neutral_signals && patterns.neutral_signals.length > 0 && (
                    <div className="bg-gray-700 rounded-lg p-4">
                      <h4 className="text-gray-400 font-bold mb-3">⚪ Nötr Paternler</h4>
                      <div className="space-y-2">
                        {patterns.neutral_signals.slice(0, 10).map((p, i) => (
                          <div key={i} className="flex justify-between items-center bg-gray-600 rounded p-2">
                            <span className="text-white">{p.pattern}</span>
                            <span className="text-gray-400 text-sm">{p.date}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              )}

              {activeTab === 'ai' && aiAnalysis && (
                <div className="space-y-6">
                  <h3 className="text-xl font-bold">AI Destekli Analiz</h3>

                  {/* Recommendation */}
                  <div className={`rounded-lg p-6 ${
                    aiAnalysis.recommendation === 'AL' ? 'bg-green-600' :
                    aiAnalysis.recommendation === 'SAT' ? 'bg-red-600' : 'bg-yellow-600'
                  }`}>
                    <div className="flex items-center justify-between">
                      <div>
                        <h2 className="text-2xl font-bold">
                          {aiAnalysis.recommendation === 'AL' ? '✅ ALIM ÖNERİSİ' :
                           aiAnalysis.recommendation === 'SAT' ? '❌ SATIM ÖNERİSİ' : '⏸️ BEKLE'}
                        </h2>
                        <p className="mt-2 text-lg">{aiAnalysis.summary}</p>
                      </div>
                      <div className="text-right">
                        <div className="text-4xl font-bold">{aiAnalysis.confidence}%</div>
                        <div className="text-sm opacity-80">Güven</div>
                      </div>
                    </div>
                  </div>

                  {/* Strengths & Risks */}
                  <div className="grid grid-cols-2 gap-6">
                    <div className="bg-gray-700 rounded-lg p-4">
                      <h4 className="text-green-400 font-bold mb-3">💪 Güçlü Yanlar</h4>
                      <ul className="space-y-2">
                        {aiAnalysis.strengths?.map((s, i) => (
                          <li key={i} className="flex items-start gap-2">
                            <span className="text-green-400">•</span>
                            <span className="text-white">{s}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                    <div className="bg-gray-700 rounded-lg p-4">
                      <h4 className="text-red-400 font-bold mb-3">⚠️ Risk Faktörleri</h4>
                      <ul className="space-y-2">
                        {aiAnalysis.risks?.map((r, i) => (
                          <li key={i} className="flex items-start gap-2">
                            <span className="text-red-400">•</span>
                            <span className="text-white">{r}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  </div>

                  {/* Technical & Fundamental Summary */}
                  <div className="grid grid-cols-2 gap-6">
                    <div className="bg-gray-700 rounded-lg p-4">
                      <h4 className="text-blue-400 font-bold mb-3">📊 Teknik Özet</h4>
                      <p className="text-gray-300">{aiAnalysis.technical_summary || 'Veri yok'}</p>
                    </div>
                    <div className="bg-gray-700 rounded-lg p-4">
                      <h4 className="text-purple-400 font-bold mb-3">📈 Temel Özet</h4>
                      <p className="text-gray-300">{aiAnalysis.fundamental_summary || 'Veri yok'}</p>
                    </div>
                  </div>
                </div>
              )}

              {activeTab === 'flow' && fundFlow && (
                <div className="space-y-6">
                  <h3 className="text-xl font-bold">Fon Akışı Analizi</h3>

                  {/* Flow Direction */}
                  <div className={`rounded-lg p-6 ${
                    fundFlow.direction === 'inflow' ? 'bg-green-900/30 border border-green-600' :
                    fundFlow.direction === 'outflow' ? 'bg-red-900/30 border border-red-600' :
                    'bg-gray-700'
                  }`}>
                    <div className="text-center">
                      <div className={`text-4xl font-bold ${
                        fundFlow.direction === 'inflow' ? 'text-green-400' :
                        fundFlow.direction === 'outflow' ? 'text-red-400' : 'text-gray-400'
                      }`}>
                        {fundFlow.direction === 'inflow' ? '⬆️ FON GİRİŞİ' :
                         fundFlow.direction === 'outflow' ? '⬇️ FON ÇIKIŞI' : '➡️ NÖTR'}
                      </div>
                      <div className="text-2xl font-bold mt-2 text-white">
                        Şiddet: %{fundFlow.flow_intensity}
                      </div>
                      <p className="mt-4 text-lg">{fundFlow.interpretation}</p>
                    </div>
                  </div>

                  {/* Flow Details */}
                  <div className="grid grid-cols-2 gap-6">
                    <div className="bg-gray-700 rounded-lg p-4">
                      <h4 className="text-blue-400 font-bold mb-3">Kurumsal (Ana) Akış</h4>
                      <div className="space-y-3">
                        <div className="flex justify-between">
                          <span className="text-gray-400">Giriş:</span>
                          <span className="text-green-400">${fundFlow.main_inflow?.toFixed(2) || 0}M</span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-gray-400">Çıkış:</span>
                          <span className="text-red-400">${fundFlow.main_outflow?.toFixed(2) || 0}M</span>
                        </div>
                        <div className="border-t border-gray-600 pt-2 flex justify-between">
                          <span className="text-white font-bold">Net:</span>
                          <span className={fundFlow.net_main_flow >= 0 ? 'text-green-400' : 'text-red-400'}>
                            ${fundFlow.net_main_flow?.toFixed(2) || 0}M
                          </span>
                        </div>
                      </div>
                    </div>
                    <div className="bg-gray-700 rounded-lg p-4">
                      <h4 className="text-purple-400 font-bold mb-3">Bireysel (Retail) Akış</h4>
                      <div className="space-y-3">
                        <div className="flex justify-between">
                          <span className="text-gray-400">Giriş:</span>
                          <span className="text-green-400">${(fundFlow.net_main_flow * 0.3)?.toFixed(2) || 0}M</span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-gray-400">Çıkış:</span>
                          <span className="text-red-400">${(fundFlow.net_main_flow * 0.1)?.toFixed(2) || 0}M</span>
                        </div>
                        <div className="border-t border-gray-600 pt-2 flex justify-between">
                          <span className="text-white font-bold">Net:</span>
                          <span className={fundFlow.net_retail_flow >= 0 ? 'text-green-400' : 'text-red-400'}>
                            ${fundFlow.net_retail_flow?.toFixed(2) || 0}M
                          </span>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              )}

              {activeTab === 'shareholders' && shareholders && (
                <div className="space-y-6">
                  <h3 className="text-xl font-bold">Ortaklık Yapısı</h3>

                  {/* Ownership Summary */}
                  <div className="bg-gray-700 rounded-lg p-6">
                    <p className="text-lg">{shareholders.ownership_summary}</p>
                  </div>

                  {/* Ownership Split */}
                  <div className="grid grid-cols-2 gap-6">
                    <div className="bg-blue-900/30 border border-blue-600 rounded-lg p-6 text-center">
                      <div className="text-4xl font-bold text-blue-400">
                        %{shareholders.institutional_holding_percent?.toFixed(1) || 0}
                      </div>
                      <div className="text-gray-400 mt-2">Kurumsal Sahiplik</div>
                    </div>
                    <div className="bg-purple-900/30 border border-purple-600 rounded-lg p-6 text-center">
                      <div className="text-4xl font-bold text-purple-400">
                        %{shareholders.public_shares_percent?.toFixed(1) || 0}
                      </div>
                      <div className="text-gray-400 mt-2">Halka Açık Pay</div>
                    </div>
                  </div>

                  {/* Insider Sentiment */}
                  <div className={`rounded-lg p-4 ${
                    shareholders.insider_sentiment === 'positive' ? 'bg-green-900/30 border border-green-600' :
                    shareholders.insider_sentiment === 'negative' ? 'bg-red-900/30 border border-red-600' :
                    'bg-gray-700'
                  }`}>
                    <div className="text-center">
                      <span className="text-2xl">
                        {shareholders.insider_sentiment === 'positive' ? '🟢 POZITIF' :
                         shareholders.insider_sentiment === 'negative' ? '🔴 NEGATIF' : '⚪ NÖTR'}
                      </span>
                      <span className="text-gray-400 ml-2">İçeriden İşlem Duygusu</span>
                    </div>
                  </div>

                  {/* Major Shareholders */}
                  {shareholders.major_shareholders && shareholders.major_shareholders.length > 0 && (
                    <div className="bg-gray-700 rounded-lg p-4">
                      <h4 className="text-lg font-bold mb-4">Büyük Ortaklar</h4>
                      <div className="space-y-2">
                        {shareholders.major_shareholders.slice(0, 10).map((h, i) => (
                          <div key={i} className="flex justify-between items-center bg-gray-600 rounded p-3">
                            <span className="text-white">{h.holder}</span>
                            <span className={`font-bold ${
                              h.type === 'institutional' ? 'text-blue-400' : 'text-gray-400'
                            }`}>
                              %{h.percentage?.toFixed(2) || 0}
                            </span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              )}
            </>
          )}
        </div>
      </div>

      {/* Add to Portfolio */}
      <div className="bg-gray-800 rounded-lg p-6">
        <h3 className="text-lg font-bold mb-4">Portföye Ekle</h3>
        <form
          onSubmit={async (e) => {
            e.preventDefault()
            const form = e.target as HTMLFormElement
            const quantity = parseFloat((form.quantity as HTMLInputElement).value)
            const avgPrice = parseFloat((form.avgPrice as HTMLInputElement).value)
            if (quantity && avgPrice) {
              await addHolding({
                symbol: analysis.symbol,
                exchange: analysis.exchange,
                quantity,
                avg_price: avgPrice
              })
              form.reset()
            }
          }}
          className="flex gap-4"
        >
          <input name="quantity" type="number" step="any" placeholder="Adet"
            className="flex-1 bg-gray-700 rounded-lg px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-green-500" />
          <input name="avgPrice" type="number" step="any" placeholder="Alış Fiyatı"
            className="flex-1 bg-gray-700 rounded-lg px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-green-500" />
          <button type="submit"
            className="bg-green-500 hover:bg-green-600 text-white px-6 py-3 rounded-lg font-semibold">
            Ekle
          </button>
        </form>
      </div>
    </div>
  )
}