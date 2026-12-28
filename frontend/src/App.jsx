import { Routes, Route, NavLink } from 'react-router-dom'
import { LayoutDashboard, PenSquare, Calendar, Users, BarChart3, Monitor, Recycle, Info } from 'lucide-react'
import Dashboard from './pages/Dashboard'
import Compose from './pages/Compose'
import CalendarPage from './pages/CalendarPage'
import Accounts from './pages/Accounts'
import Analytics from './pages/Analytics'
import Workspace from './pages/Workspace'
import Evergreen from './pages/Evergreen'
import About from './pages/About'

const NAV_MAIN = [
  { to: '/', icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/workspace', icon: Monitor, label: 'Workspace' },
  { to: '/compose', icon: PenSquare, label: 'Compose' },
  { to: '/calendar', icon: Calendar, label: 'Calendar' },
]
const NAV_MANAGE = [
  { to: '/evergreen', icon: Recycle, label: 'Evergreen' },
  { to: '/analytics', icon: BarChart3, label: 'Analytics' },
  { to: '/accounts', icon: Users, label: 'Accounts' },
  { to: '/about', icon: Info, label: 'About' },
]

export default function App() {
  return (
    <div className="layout">
      <aside className="sidebar">
        <div className="sidebar-logo">
          <svg width="26" height="26" viewBox="0 0 26 26" fill="none">
            <circle cx="13" cy="13" r="12" stroke="#6C5CE7" strokeWidth="2"/>
            <path d="M6 13 Q9 7, 13 13 Q17 19, 20 13" stroke="#6C5CE7" strokeWidth="2.5" fill="none" strokeLinecap="round"/>
          </svg>
          SocialPulse
        </div>
        <div className="sidebar-section">Content</div>
        {NAV_MAIN.map(n => (
          <NavLink key={n.to} to={n.to} end className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}>
            <n.icon size={17} /> {n.label}
          </NavLink>
        ))}
        <div className="sidebar-section">Manage</div>
        {NAV_MANAGE.map(n => (
          <NavLink key={n.to} to={n.to} end className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}>
            <n.icon size={17} /> {n.label}
          </NavLink>
        ))}
      </aside>
      <main className="main">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/workspace" element={<Workspace />} />
          <Route path="/compose" element={<Compose />} />
          <Route path="/compose/:postId" element={<Compose />} />
          <Route path="/calendar" element={<CalendarPage />} />
          <Route path="/evergreen" element={<Evergreen />} />
          <Route path="/analytics" element={<Analytics />} />
          <Route path="/accounts" element={<Accounts />} />
          <Route path="/about" element={<About />} />
        </Routes>
      </main>
    </div>
  )
}
