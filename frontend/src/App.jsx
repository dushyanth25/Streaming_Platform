import { Routes, Route } from 'react-router-dom'
import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import StrategyDesigner from './pages/StrategyDesigner'
import ScenarioSimulator from './pages/ScenarioSimulator'
import AnalysisResults from './pages/AnalysisResults'
import ExplainabilityView from './pages/ExplainabilityView'
import AuditHistory from './pages/AuditHistory'

function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/strategies" element={<StrategyDesigner />} />
        <Route path="/scenarios" element={<ScenarioSimulator />} />
        <Route path="/analysis" element={<AnalysisResults />} />
        <Route path="/explainability" element={<ExplainabilityView />} />
        <Route path="/audit" element={<AuditHistory />} />
      </Routes>
    </Layout>
  )
}

export default App
