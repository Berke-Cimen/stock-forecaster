import axios from 'axios'
import type {
  SignalSet,
  TechnicalIndicators,
  Portfolio,
  PortfolioSuggestion,
  FullAnalysis,
  Prediction,
  Exchange,
  CurrentPrice,
  PriceData,
  Holding
} from '../types'

const api = axios.create({
  baseURL: '/api',
})

export const stockApi = {
  search: async (exchange?: string) => {
    const { data } = await api.get('/stocks', { params: { exchange } })
    return data
  },

  getPrice: async (symbol: string, exchange?: string): Promise<CurrentPrice> => {
    const { data } = await api.get(`/stocks/${symbol}/price`, { params: { exchange } })
    return data
  },

  getHistory: async (symbol: string, exchange?: string, period: string = '3mo'): Promise<PriceData[]> => {
    const { data } = await api.get(`/stocks/${symbol}/history`, { params: { exchange, period } })
    return data.prices
  },

  getIndicators: async (symbol: string, exchange?: string): Promise<TechnicalIndicators> => {
    const { data } = await api.get(`/stocks/${symbol}/indicators`, { params: { exchange } })
    return data
  },

  getSignals: async (symbol: string, exchange?: string): Promise<SignalSet> => {
    const { data } = await api.get(`/stocks/${symbol}/signals`, { params: { exchange } })
    return data
  },

  getAnalysis: async (symbol: string, exchange?: string): Promise<FullAnalysis> => {
    const { data } = await api.get(`/stocks/${symbol}/analysis`, { params: { exchange } })
    return data
  },

  getPrediction: async (symbol: string, exchange?: string, days: number = 5): Promise<Prediction> => {
    const { data } = await api.get(`/stocks/${symbol}/predict`, { params: { exchange, days } })
    return data
  },

  getAllPredictions: async (symbol: string, exchange?: string) => {
    const { data } = await api.get(`/stocks/${symbol}/predict/all`, { params: { exchange } })
    return data
  },

  getExchanges: async (): Promise<Exchange[]> => {
    const { data } = await api.get('/exchanges')
    return data.exchanges
  },
}

export const portfolioApi = {
  getPortfolio: async (): Promise<Portfolio> => {
    const { data } = await api.get('/portfolio')
    return data
  },

  addHolding: async (holding: Omit<Holding, 'id'>) => {
    const { data } = await api.post('/portfolio', holding)
    return data
  },

  updateHolding: async (id: number, update: Partial<Holding>) => {
    const { data } = await api.put(`/portfolio/${id}`, update)
    return data
  },

  removeHolding: async (id: number) => {
    const { data } = await api.delete(`/portfolio/${id}`)
    return data
  },

  getSuggestions: async (): Promise<PortfolioSuggestion[]> => {
    const { data } = await api.get('/portfolio/suggestions')
    return data
  },
}

export const alertApi = {
  getAlerts: async () => {
    const { data } = await api.get('/alerts')
    return data
  },

  createAlert: async (alert: { symbol: string; condition: string; target_value: number }) => {
    const { data } = await api.post('/alerts', alert)
    return data
  },

  deleteAlert: async (id: number) => {
    const { data } = await api.delete(`/alerts/${id}`)
    return data
  },
}
