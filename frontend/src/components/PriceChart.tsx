import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts'
import type { PriceData } from '../types'

interface PriceChartProps {
  data: PriceData[]
  symbol: string
}

export default function PriceChart({ data, symbol }: PriceChartProps) {
  const chartData = data.map(d => ({
    date: new Date(d.date).toLocaleDateString('tr-TR', { month: 'short', day: 'numeric' }),
    price: d.close,
    volume: d.volume,
  }))

  return (
    <div className="bg-gray-800 rounded-lg p-4">
      <h3 className="text-lg font-bold mb-4">{symbol} Fiyat Grafiği</h3>
      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={chartData}>
            <XAxis dataKey="date" stroke="#6B7280" fontSize={12} />
            <YAxis stroke="#6B7280" fontSize={12} domain={['auto', 'auto']} />
            <Tooltip
              contentStyle={{ backgroundColor: '#1F2937', border: 'none', borderRadius: '8px' }}
              labelStyle={{ color: '#9CA3AF' }}
            />
            <Line type="monotone" dataKey="price" stroke="#10B981" strokeWidth={2} dot={false} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}
