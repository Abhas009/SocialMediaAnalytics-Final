import React, { useState, useEffect } from 'react'
const API = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const Card = ({title, children}:{title:string, children:any}) => (
  <div style={{background:'#fff', borderRadius:16, padding:20, boxShadow:'0 10px 30px rgba(0,0,0,.08)', marginBottom:20}}>
    <h2 style={{marginTop:0}}>{title}</h2>{children}
  </div>
)

export default function App(){
  const [title,setTitle] = useState('NASA successfully tests first rocket engine powered by liquid methane and oxygen')
  const [text,setText] = useState('NASA engineers have completed the first full-duration test of a rocket engine fueled by liquid methane and liquid oxygen.')
  const [result,setResult] = useState<any>(null)
  const [busy,setBusy] = useState(false)
  const [terms,setTerms] = useState<any[]>([])
  const [items,setItems] = useState<any[]>([])

  const predict = async () => {
    setBusy(true); setResult(null)
    const r = await fetch(`${API}/predict`, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({title, text})})
    const j = await r.json(); setResult(j); setBusy(false)
  }
  const ingest = async () => {
    await fetch(`${API}/ingest`, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({title, text})})
    loadTerms(); loadItems(); alert('Saved (if Mongo configured)')
  }
  const loadTerms = async () => {
    const r = await fetch(`${API}/analytics/top-terms`); const j = await r.json(); setTerms(j.terms || [])
  }
  const loadItems = async () => {
    const r = await fetch(`${API}/articles`); const j = await r.json(); setItems(j)
  }
  useEffect(()=>{ loadTerms(); loadItems(); }, [])

  return (
    <div style={{maxWidth:1100, margin:'40px auto', fontFamily:'Inter, system-ui, sans-serif'}}>
      <h1>Social Media Analytics</h1>
      <Card title="Ingest / Predict">
        <input value={title} onChange={e=>setTitle(e.target.value)} placeholder="Title"
          style={{width:'100%', padding:12, borderRadius:10, border:'1px solid #ddd'}}/>
        <textarea value={text} onChange={e=>setText(e.target.value)} rows={7}
          style={{width:'100%', marginTop:12, padding:12, borderRadius:10, border:'1px solid #ddd'}}/>
        <div style={{display:'flex', gap:12, marginTop:12}}>
          <button onClick={predict} disabled={busy} style={{flex:1, padding:12, borderRadius:10, background:'#0f766e', color:'#fff', border:'none'}}>Predict</button>
          <button onClick={ingest} style={{flex:1, padding:12, borderRadius:10, background:'#115e59', color:'#fff', border:'none'}}>Ingest</button>
        </div>
      </Card>

      <div style={{display:'grid', gridTemplateColumns:'2fr 1fr', gap:20}}>
        <Card title="Latest Results">
          {items.length===0 && <div>No items yet.</div>}
          {items.map((i,idx)=>(
            <div key={idx} style={{borderBottom:'1px solid #eee', padding:'8px 0'}}>
              <div style={{fontWeight:600}}>{i.pred?.label || 'unknown'} — {i.title}</div>
              <div style={{fontSize:12, opacity:.8}}>{i.text}</div>
            </div>
          ))}
        </Card>
        <Card title="Trending Terms">
          {terms.length===0 && <div>No data</div>}
          {terms.map((t,idx)=>(<div key={idx} style={{display:'flex', justifyContent:'space-between', padding:'6px 0'}}>
            <span>{t.term}</span><span>{t.count}</span>
          </div>))}
        </Card>
      </div>

      <Card title="Prediction Result">
        {busy && <div>Running...</div>}
        {result && (
          <div>
            <div><b>Final Label:</b> {result.label} (conf {result.confidence})</div>
            <div style={{marginTop:6}}><b>Rationale:</b> {result.rationale}</div>
          </div>
        )}
        {!busy && !result && <div>Click Predict to classify.</div>}
      </Card>
    </div>
  )
}
