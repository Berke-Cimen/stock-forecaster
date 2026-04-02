import { useEffect, useRef } from 'react'
import * as echarts from 'echarts'
import type { PriceData } from '../types'

interface CandlestickChartProps {
  data: PriceData[]
  symbol: string
  width?: number | string
  height?: number
  showVolume?: boolean
  indicators?: {
    sma20?: number[]
    sma50?: number[]
  }
}

export default function CandlestickChart({
  data,
  symbol,
  width = '100%',
  height = 400,
  showVolume = true,
  indicators
}: CandlestickChartProps) {
  const chartRef = useRef<HTMLDivElement>(null)
  const chartInstance = useRef<echarts.ECharts | null>(null)

  useEffect(() => {
    if (!chartRef.current) return

    // Initialize chart
    chartInstance.current = echarts.init(chartRef.current)

    // Prepare candlestick data
    const dates = data.map(d => new Date(d.date).toLocaleDateString('tr-TR', { month: 'short', day: 'numeric' }))
    const candlestickData = data.map(d => [d.open, d.close, d.low, d.high])
    const volumeData = data.map(d => ({
      value: d.volume,
      itemStyle: {
        color: d.close >= d.open ? '#10B981' : '#EF4444'
      }
    }))

    // Prepare SMA data
    const sma20Data = indicators?.sma20?.map((v, i) => v ?? null) || []
    const sma50Data = indicators?.sma50?.map((v, i) => v ?? null) || []

    // Chart options
    const option: echarts.EChartsOption = {
      backgroundColor: '#1F2937',
      animation: true,
      tooltip: {
        trigger: 'axis',
        axisPointer: { type: 'cross' },
        backgroundColor: '#374151',
        borderColor: '#4B5563',
        textStyle: { color: '#F9FAFB' }
      },
      legend: {
        data: ['K-Line', 'SMA 20', 'SMA 50'],
        top: 10,
        textStyle: { color: '#9CA3AF' }
      },
      grid: [
        { left: '10%', right: '5%', top: '15%', height: showVolume ? '50%' : '70%' },
        { left: '10%', right: '5%', top: showVolume ? '70%' : '85%', height: showVolume ? '15%' : '10%' }
      ],
      xAxis: [
        {
          type: 'category',
          data: dates,
          gridIndex: 0,
          axisLine: { lineStyle: { color: '#4B5563' } },
          axisLabel: { color: '#9CA3AF', fontSize: 11 },
          axisTick: { show: false }
        },
        {
          type: 'category',
          data: dates,
          gridIndex: 1,
          axisLine: { lineStyle: { color: '#4B5563' } },
          axisLabel: { show: false },
          axisTick: { show: false }
        }
      ],
      yAxis: [
        {
          type: 'value',
          gridIndex: 0,
          scale: true,
          splitNumber: 4,
          axisLine: { lineStyle: { color: '#4B5563' } },
          axisLabel: { color: '#9CA3AF', fontSize: 11 },
          splitLine: { lineStyle: { color: '#374151' } }
        },
        {
          type: 'value',
          gridIndex: 1,
          scale: true,
          splitNumber: 2,
          axisLine: { show: false },
          axisLabel: { show: false },
          splitLine: { show: false }
        }
      ],
      series: [
        {
          name: 'K-Line',
          type: 'candlestick',
          data: candlestickData,
          xAxisIndex: 0,
          yAxisIndex: 0,
          itemStyle: {
            color: '#10B981',
            color0: '#EF4444',
            borderColor: '#10B981',
            borderColor0: '#EF4444'
          }
        },
        {
          name: 'SMA 20',
          type: 'line',
          data: sma20Data,
          xAxisIndex: 0,
          yAxisIndex: 0,
          smooth: true,
          lineStyle: { color: '#3B82F6', width: 1.5 },
          symbol: 'none'
        },
        {
          name: 'SMA 50',
          type: 'line',
          data: sma50Data,
          xAxisIndex: 0,
          yAxisIndex: 0,
          smooth: true,
          lineStyle: { color: '#F59E0B', width: 1.5 },
          symbol: 'none'
        },
        {
          name: 'Hacim',
          type: 'bar',
          data: volumeData,
          xAxisIndex: 1,
          yAxisIndex: 1,
          barWidth: '60%'
        }
      ],
      dataZoom: [
        {
          type: 'inside',
          xAxisIndex: [0, 1],
          start: 0,
          end: 100
        },
        {
          type: 'slider',
          xAxisIndex: [0, 1],
          bottom: 5,
          height: 20,
          start: 0,
          end: 100,
          dataBackground: {
            lineStyle: { color: '#4B5563' },
            areaStyle: { color: '#374151' }
          },
          fillerColor: 'rgba(59, 130, 246, 0.1)',
          handleStyle: { color: '#3B82F6' },
          textStyle: { color: '#9CA3AF' }
        }
      ]
    }

    chartInstance.current.setOption(option)

    // Handle resize
    const handleResize = () => {
      chartInstance.current?.resize()
    }
    window.addEventListener('resize', handleResize)

    return () => {
      window.removeEventListener('resize', handleResize)
      chartInstance.current?.dispose()
    }
  }, [data, showVolume, indicators])

  return (
    <div className="bg-gray-800 rounded-lg p-4">
      <div className="flex justify-between items-center mb-4">
        <h3 className="text-lg font-bold">{symbol} K-Line Grafiği</h3>
        <div className="flex gap-4 text-sm">
          <span className="flex items-center gap-1">
            <span className="w-3 h-3 bg-green-500 rounded-sm"></span>
            <span className="text-gray-400">Yükseliş</span>
          </span>
          <span className="flex items-center gap-1">
            <span className="w-3 h-3 bg-red-500 rounded-sm"></span>
            <span className="text-gray-400">Düşüş</span>
          </span>
        </div>
      </div>
      <div ref={chartRef} style={{ width, height }} />
    </div>
  )
}