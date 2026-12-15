import { useEffect, useRef, useState } from 'react'
import { createChart } from 'lightweight-charts'
import { api } from '../api'

export default function CandlestickChart({ symbol, range, refreshKey }) {
  const box = useRef(null)
  const chartRef = useRef(null)
  const seriesRef = useRef(null)
  const lines = useRef([])
  const [status, setStatus] = useState('')

  useEffect(() => {
    const chart = createChart(box.current, {
      autoSize: true, // built-in resize handling
      layout: { background: { color: '#ffffff' }, textColor: '#16202c', fontFamily: 'IBM Plex Sans, system-ui, sans-serif' },
      grid: { vertLines: { color: '#eef0f3' }, horzLines: { color: '#eef0f3' } },
      rightPriceScale: { borderColor: '#d5dae1' },
      timeScale: { borderColor: '#d5dae1' },
    })
    seriesRef.current = chart.addCandlestickSeries({
      upColor: '#0e8f63', downColor: '#c23b2e', borderVisible: false,
      wickUpColor: '#0e8f63', wickDownColor: '#c23b2e',
    })
    chartRef.current = chart
    return () => chart.remove()
  }, [])

  useEffect(() => {
    if (!symbol) return
    let cancelled = false
    setStatus('Loading…')
    api.candles(symbol, range)
      .then((d) => {
        if (cancelled) return
        seriesRef.current.setData(d.candles)
        lines.current.forEach((l) => seriesRef.current.removePriceLine(l))
        lines.current = []
        if (d.entry_price) lines.current.push(seriesRef.current.createPriceLine({ price: d.entry_price, color: '#16202c', lineStyle: 2, title: 'Entry' }))
        d.alerts.forEach((a) => lines.current.push(seriesRef.current.createPriceLine({ price: a.target_price, color: '#b7791f', lineStyle: 1, title: `Alert ${a.condition === 'BELOW' ? '≤' : '≥'}` })))
        chartRef.current.timeScale().fitContent()
        setStatus(d.data_source === 'live' ? '' : `Candles: ${d.data_source}`)
      })
      .catch((e) => !cancelled && setStatus(e.message))
    return () => { cancelled = true }
  }, [symbol, range, refreshKey])

  return (
    <section className="chart-wrap">
      <div ref={box} className="chart" />
      <div className="chart-foot">
        <span>{status}</span>
        <button onClick={() => chartRef.current?.timeScale().fitContent()}>Reset zoom</button>
      </div>
    </section>
  )
}
