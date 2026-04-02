import { useState, useEffect, useCallback } from 'react'
import { alertApi } from '../services/api'

interface Alert {
  id: number
  symbol: string
  condition: string
  target_value: number
  is_active: boolean
}

export function useAlerts() {
  const [alerts, setAlerts] = useState<Alert[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const refresh = useCallback(async () => {
    setLoading(true)
    try {
      const data = await alertApi.getAlerts()
      setAlerts(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Alarmlar yüklenemedi')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    refresh()
  }, [refresh])

  const createAlert = async (alert: { symbol: string; condition: string; target_value: number }) => {
    await alertApi.createAlert(alert)
    await refresh()
  }

  const deleteAlert = async (id: number) => {
    await alertApi.deleteAlert(id)
    await refresh()
  }

  return { alerts, loading, error, createAlert, deleteAlert, refresh }
}
