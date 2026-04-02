import { useState, useEffect } from 'react'
import { stockApi } from '../services/api'
import type { CurrentPrice, PriceData, TechnicalIndicators } from '../types'

export function useStock(symbol: string, exchange?: string) {
  const [price, setPrice] = useState<CurrentPrice | null>(null)
  const [history, setHistory] = useState<PriceData[]>([])
  const [indicators, setIndicators] = useState<TechnicalIndicators | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!symbol) return

    const fetchData = async () => {
      setLoading(true)
      setError(null)
      try {
        const [priceData, historyData, indicatorsData] = await Promise.all([
          stockApi.getPrice(symbol, exchange),
          stockApi.getHistory(symbol, exchange),
          stockApi.getIndicators(symbol, exchange),
        ])
        setPrice(priceData)
        setHistory(historyData)
        setIndicators(indicatorsData)
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Veri yüklenemedi')
      } finally {
        setLoading(false)
      }
    }

    fetchData()

    // Refresh every 5 minutes
    const interval = setInterval(fetchData, 5 * 60 * 1000)
    return () => clearInterval(interval)
  }, [symbol, exchange])

  return { price, history, indicators, loading, error }
}
