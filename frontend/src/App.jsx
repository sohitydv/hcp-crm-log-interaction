import LogInteractionForm from './components/LogInteractionForm'
import ChatAssistant from './components/ChatAssistant'
import InteractionList from './components/InteractionList'

export default function App() {
  return (
    <div className="app-shell">
      <div className="app-header">
        <h1>Log HCP Interaction</h1>
      </div>

      <div className="main-grid">
        <div>
          <LogInteractionForm />
          <InteractionList />
        </div>
        <ChatAssistant />
      </div>
    </div>
  )
}
