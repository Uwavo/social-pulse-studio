import { Routes, Route, NavLink } from 'react-router-dom'
import { LayoutDashboard, PenSquare, Calendar, Users, BarChart3 } from 'lucide-react'
import Dashboard from './pages/Dashboard'
import Compose from './pages/Compose'
import CalendarPage from './pages/CalendarPage'
import Accounts from './pages/Accounts'
import Analytics from './pages/Analytics'

const NAV = [
  { to: '/', icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/compose', icon: PenSquare, label: 'Compose' },
  { to: '/calendar', icon: Calendar, label: 'Calendar' },
  { to: '/accounts', icon: Users, label: 'Accounts' },
  { to: '/analytics', icon: BarChart3, label: 'Analytics' },
]

export default function App() {
  return (
    <div className="layout">
      <aside className="sidebar">
        <div className="sidebar-logo">
          <svg width="28" height="28" viewBox="0 0 28 28" fill="none">
            <circle cx="14" cy="14" r="13" stroke="#2D1A29" strokeWidth="2"/>
            <path d="M7 14 Q10 8, 14 14 Q18 20, 21 14" stroke="#E7FF56" strokeWidth="2.5" fill="none" strokeLinecap="round"/>
          </svg>
          SocialPulse
        </div>
        {NAV.map(n => (
          <NavLink key={n.to} to={n.to} end className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}>
            <n.icon size={18} /> {n.label}
          </NavLink>
        ))}
      </aside>
      <main className="main">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/compose" element={<Compose />} />
          <Route path="/compose/:postId" element={<Compose />} />
          <Route path="/calendar" element={<CalendarPage />} />
          <Route path="/accounts" element={<Accounts />} />
          <Route path="/analytics" element={<Analytics />} />
        </Routes>
      </main>
    </div>
  )
}
