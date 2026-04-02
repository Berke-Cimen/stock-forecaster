import { useState, useEffect, useCallback } from 'react'
import { portfolioApi } from '../services/api'
import type { Portfolio, PortfolioSuggestion, Holding } from '../types'

export function usePortfolio() {
  const [portfolio, setPortfolio] = useState<Portfolio | null>(null)
  const [suggestions, setSuggestions] = useState<PortfolioSuggestion[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const refresh = useCallback(async () => {
    setLoading(true)
    try {
      const [portfolioData, suggestionsData] = await Promise.all([
        portfolioApi.getPortfolio(),
        portfolioApi.getSuggestions(),
      ])
      setPortfolio(portfolioData)
      setSuggestions(suggestionsData)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Portföy yüklenemedi')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    refresh()
  }, [refresh])

  const addHolding = async (holding: Omit<Holding, 'id'>) => {
    await portfolioApi.addHolding(holding)
    await refresh()
  }

  const updateHolding = async (id: number, update: Partial<Holding>) => {
    await portfolioApi.updateHolding(id, update)
    await refresh()
  }

  const removeHolding = async (id: number) => {
    await portfolioApi.removeHolding(id)
    await refresh()
  }

  return {
    portfolio,
    suggestions,
    loading,
    error,
    addHolding,
    updateHolding,
    removeHolding,
    refresh
  }
}
