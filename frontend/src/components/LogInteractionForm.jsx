import { useState } from 'react'
import { useDispatch } from 'react-redux'
import { submitInteraction } from '../store/interactionsSlice'

const EMPTY_FORM = {
  hcp_name: '',
  interaction_type: 'Meeting',
  attendees: '',
  topics_discussed: '',
  materials_shared: [],
  samples_distributed: [],
  sentiment: 'neutral',
  outcomes: '',
  follow_up_actions: '',
}

export default function LogInteractionForm() {
  const dispatch = useDispatch()
  const [form, setForm] = useState(EMPTY_FORM)
  const [saving, setSaving] = useState(false)

  const update = (field) => (e) => setForm({ ...form, [field]: e.target.value })

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!form.hcp_name.trim()) return
    setSaving(true)
    try {
      await dispatch(submitInteraction(form)).unwrap()
      setForm(EMPTY_FORM)
    } finally {
      setSaving(false)
    }
  }

  return (
    <form className="panel" onSubmit={handleSubmit}>
      <div className="panel-title">Interaction Details</div>

      <div className="form-row">
        <div className="field">
          <label>HCP Name</label>
          <input
            type="text"
            placeholder="Search or select HCP..."
            value={form.hcp_name}
            onChange={update('hcp_name')}
            required
          />
        </div>
        <div className="field">
          <label>Interaction Type</label>
          <select value={form.interaction_type} onChange={update('interaction_type')}>
            <option>Meeting</option>
            <option>Call</option>
            <option>Email</option>
          </select>
        </div>
      </div>

      <div className="form-row">
        <div className="field">
          <label>Attendees</label>
          <input
            type="text"
            placeholder="Enter names or search..."
            value={form.attendees}
            onChange={update('attendees')}
          />
        </div>
        <div className="field">
          <label>Sentiment</label>
          <div className="sentiment-group">
            {['positive', 'neutral', 'negative'].map((s) => (
              <label key={s} className="sentiment-option">
                <input
                  type="radio"
                  name="sentiment"
                  value={s}
                  checked={form.sentiment === s}
                  onChange={update('sentiment')}
                />
                {s[0].toUpperCase() + s.slice(1)}
              </label>
            ))}
          </div>
        </div>
      </div>

      <div className="field" style={{ marginBottom: 14 }}>
        <label>Topics Discussed</label>
        <textarea
          placeholder="Enter key discussion points..."
          value={form.topics_discussed}
          onChange={update('topics_discussed')}
        />
      </div>

      <div className="field" style={{ marginBottom: 14 }}>
        <label>Outcomes</label>
        <textarea
          placeholder="Key outcomes or agreements..."
          value={form.outcomes}
          onChange={update('outcomes')}
        />
      </div>

      <div className="field" style={{ marginBottom: 14 }}>
        <label>Follow-up Actions</label>
        <textarea
          placeholder="Enter next steps or tasks..."
          value={form.follow_up_actions}
          onChange={update('follow_up_actions')}
        />
      </div>

      <button type="submit" className="btn btn-primary btn-full" disabled={saving}>
        {saving ? 'Logging...' : 'Log Interaction'}
      </button>
    </form>
  )
}
