import { useCallback, useEffect, useRef, useState } from 'react'
import { api } from './api'
import Sidebar from './components/Sidebar.jsx'
import CandlestickChart from './components/CandlestickChart.jsx'
import AlertForm from './components/AlertForm.jsx'

const RANGES = ['1M', '3M', '6M', '1Y']

export default function App() {
  const [data, setData] = useState({ items: [], summary: null })
  const [selected, setSelected] = useState(null)
  const [sentiment, setSentiment] = useState(false)
  const [range, setRange] = useState('3M')
  const [error, setError] = useState(null)
  const reqId = useRef(0)

  const load = useCallback(async () => {
    const id = ++reqId.current
    try {
      const d = await api.watchlist(sentiment)
      if (id !== reqId.current) return
      setData(d)
      setError(null)
      setSelected((s) => s ?? d.items[0]?.symbol ?? null)
    } catch (e) {
      if (id === reqId.current) setError(e.message)
    }
  }, [sentiment])

  useEffect(() => {
    load()
    const t = setInterval(load, 15000)
    return () => clearInterval(t)
  }, [load])

  const act = (fn) => async (...a) => {
    try { await fn(...a); await load() } catch (e) { setError(e.message) }
  }

  const triggered = data.items.flatMap((i) => i.alerts.filter((a) => a.status === 'TRIGGERED'))
  const selectedItem = data.items.find((i) => i.symbol === selected)
  const synthetic = data.items.some((i) => ['mock', 'fallback'].includes(i.data_source))

  return (
    <div className="app">
      <Sidebar
        items={data.items}
        summary={data.summary}
        selected={selected}
        sentiment={sentiment}
        onSelect={setSelected}
        onToggleSentiment={() => setSentiment((s) => !s)}
        onAdd={act(api.addStock)}
        onRemove={act(async (s) => { await api.removeStock(s); if (s === selected) setSelected(null) })}
      />
      <main className="main">
        {synthetic && <div className="banner note">Showing simulated prices (mock or fallback data), not live market data.</div>}
        {error && <div className="banner error" role="alert">{error}</div>}
        {triggered.map((a) => (
          <div className="banner alert" key={a.id} role="status">
            <span>{a.message}</span>
            <button onClick={() => act(api.dismissAlert)(a.id)}>Dismiss</button>
          </div>
        ))}
        <header className="chart-head">
          <h1>{selected ?? 'Add a stock to begin'}</h1>
          {selectedItem && (
            <p className={selectedItem.change_pct >= 0 ? 'up' : 'down'}>
              {selectedItem.price.toFixed(2)} ({selectedItem.change_pct >= 0 ? '+' : ''}{selectedItem.change_pct}% today)
            </p>
          )}
          <div className="ranges" role="group" aria-label="Chart range">
            {RANGES.map((r) => (
              <button key={r} className={r === range ? 'on' : ''} onClick={() => setRange(r)}>{r}</button>
            ))}
          </div>
        </header>
        <CandlestickChart symbol={selected} range={range} refreshKey={data.items.length} />
        <AlertForm
          symbols={data.items.map((i) => i.symbol)}
          selected={selected}
          alerts={data.items.flatMap((i) => i.alerts).filter((a) => a.status === 'ACTIVE')}
          onCreate={act(api.addAlert)}
          onDelete={act(api.deleteAlert)}
        />
      </main>
    </div>
  )
}
