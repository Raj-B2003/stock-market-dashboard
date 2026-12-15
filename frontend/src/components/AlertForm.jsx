import { useEffect, useState } from 'react'

export default function AlertForm({ symbols, selected, alerts, onCreate, onDelete }) {
  const [symbol, setSymbol] = useState('')
  const [condition, setCondition] = useState('BELOW')
  const [target, setTarget] = useState('')

  useEffect(() => { if (selected) setSymbol(selected) }, [selected])

  const submit = async (e) => {
    e.preventDefault()
    await onCreate({ symbol, condition, target_price: Number(target) })
    setTarget('')
  }

  return (
    <section className="alerts">
      <h2>Price alerts</h2>
      <form onSubmit={submit}>
        <select value={symbol} onChange={(e) => setSymbol(e.target.value)} aria-label="Ticker">
          {symbols.map((s) => <option key={s}>{s}</option>)}
        </select>
        <select value={condition} onChange={(e) => setCondition(e.target.value)} aria-label="Condition">
          <option value="BELOW">falls to or below</option>
          <option value="ABOVE">rises to or above</option>
        </select>
        <input required type="number" step="any" min="0" placeholder="Target price" value={target} onChange={(e) => setTarget(e.target.value)} aria-label="Target price" />
        <button type="submit" disabled={!symbol}>Set alert</button>
      </form>
      <ul>
        {alerts.map((a) => (
          <li key={a.id}>
            <span><b>{a.symbol}</b> {a.condition === 'BELOW' ? '≤' : '≥'} {a.target_price}</span>
            <span className="muted">{a.distance_pct !== null && `${a.distance_pct > 0 ? '+' : ''}${a.distance_pct}% away`}</span>
            <button onClick={() => onDelete(a.id)}>Delete</button>
          </li>
        ))}
        {alerts.length === 0 && <li className="muted">No active alerts. Set a target above.</li>}
      </ul>
    </section>
  )
}
