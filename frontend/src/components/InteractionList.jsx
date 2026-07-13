import { useEffect } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { loadInteractions } from '../store/interactionsSlice'

export default function InteractionList() {
  const dispatch = useDispatch()
  const { items, status } = useSelector((s) => s.interactions)

  useEffect(() => {
    dispatch(loadInteractions())
  }, [dispatch])

  return (
    <div className="panel interaction-list">
      <div className="panel-title">Recent Interactions</div>

      {status === 'loading' && <div className="empty-state">Loading...</div>}
      {status === 'succeeded' && items.length === 0 && (
        <div className="empty-state">No interactions logged yet.</div>
      )}

      {items.map((item) => (
        <div key={item.id} className="interaction-row">
          <div>
            <strong>{item.hcp_name}</strong> — {item.interaction_type}
            <div style={{ color: '#64748B', fontSize: 12 }}>
              {item.topics_discussed || 'No topics recorded'}
            </div>
          </div>
          <span className={`badge ${item.sentiment}`}>{item.sentiment}</span>
        </div>
      ))}
    </div>
  )
}
