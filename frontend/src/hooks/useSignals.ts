import { useState, useEffect } from 'react'
import { stockApi } from '../services/api'
import type { SignalSet, FullAnalysis } from '../types'

export function useSignals(symbol: string, exchange?: string) {
  const [signals, setSignals] = useState<SignalSet | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!symbol) return

    const fetchSignals = async () => {
      setLoading(true)
      try {
        const data = await stockApi.getSignals(symbol, exchange)
        setSignals(data)
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Sinyaller yüklenemedi')
      } finally {
        setLoading(false)
      }
    }

    fetchSignals()
    const interval = setInterval(fetchSignals, 5 * 60 * 1000)
    return () => clearInterval(interval)
  }, [symbol, exchange])

  return { signals, loading, error }
}

export function useAnalysis(symbol: string, exchange?: string) {
  const [analysis, setAnalysis] = useState<FullAnalysis | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!symbol) return

    const fetchAnalysis = async () => {
      setLoading(true)
      try {
        const data = await stockApi.getAnalysis(symbol, exchange)
        setAnalysis(data)
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Analiz yüklenemedi')
      } finally {
        setLoading(false)
      }
    }

    fetchAnalysis()
    const interval = setInterval(fetchAnalysis, 5 * 60 * 1000)
    return () => clearInterval(interval)
  }, [symbol, exchange])

  return { analysis, loading, error }
}
