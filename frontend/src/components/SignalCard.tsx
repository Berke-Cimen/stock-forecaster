import type { Signal } from '../types'

interface SignalCardProps {
  signal: Signal
}

export default function SignalCard({ signal }: SignalCardProps) {
  const bgColor = {
    'AL': 'bg-green-500/20 border-green-500',
    'SAT': 'bg-red-500/20 border-red-500',
    'BEKLE': 'bg-yellow-500/20 border-yellow-500',
  }[signal.signal]

  const textColor = {
    'AL': 'text-green-400',
    'SAT': 'text-red-400',
    'BEKLE': 'text-yellow-400',
  }[signal.signal]

  return (
    <div className={`rounded-lg p-4 border ${bgColor}`}>
      <div className="flex items-center justify-between mb-2">
        <span className="font-semibold">{signal.indicator}</span>
        <span className={`text-2xl font-bold ${textColor}`}>
          {signal.signal === 'AL' ? '⬆️ AL' : signal.signal === 'SAT' ? '⬇️ SAT' : '⏸️ BEKLE'}
        </span>
      </div>
      <p className="text-gray-300 text-sm">{signal.message}</p>
      {signal.target_price && (
        <div className="mt-2 text-sm">
          <span className="text-gray-400">Hedef: </span>
          <span className="text-green-400">${signal.target_price}</span>
        </div>
      )}
      {signal.stop_loss && (
        <div className="text-sm">
          <span className="text-gray-400">Zarar: </span>
          <span className="text-red-400">${signal.stop_loss}</span>
        </div>
      )}
      <div className="mt-2 text-xs text-gray-500">
        Güven: %{Math.round(signal.confidence * 100)}
      </div>
    </div>
  )
}
