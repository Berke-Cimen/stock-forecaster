interface IndicatorCardProps {
  name: string
  value: number | null | undefined
  unit?: string
  interpretation?: string
}

export default function IndicatorCard({ name, value, unit = '', interpretation }: IndicatorCardProps) {
  if (value === null || value === undefined) {
    return (
      <div className="bg-gray-800 rounded-lg p-4">
        <div className="text-gray-400 text-sm">{name}</div>
        <div className="text-gray-500">—</div>
      </div>
    )
  }

  return (
    <div className="bg-gray-800 rounded-lg p-4">
      <div className="text-gray-400 text-sm">{name}</div>
      <div className="text-xl font-semibold text-white">
        {value.toFixed(2)}{unit}
      </div>
      {interpretation && (
        <div className="text-xs text-gray-500 mt-1">{interpretation}</div>
      )}
    </div>
  )
}
