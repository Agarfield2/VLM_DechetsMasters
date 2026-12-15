import { Camera, Library, House, LayoutGrid, User } from 'lucide-react'
import type { LucideIcon } from 'lucide-react'
import { NavLink } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'

interface NavItem {
  to: string
  label: string
  icon: LucideIcon
  end: boolean
}

const LINKS: NavItem[] = [
  { to: '/', label: 'Accueil', icon: House, end: true },
  { to: '/catalogue', label: 'Catalogue', icon: LayoutGrid, end: false },
  { to: '/scan', label: 'Scan', icon: Camera, end: false },
  { to: '/collection', label: 'Collection', icon: Library, end: false },
]

export default function Navbar() {
  const { user } = useAuth()
  const account: NavItem = user
    ? { to: '/profil', label: user.username, icon: User, end: false }
    : { to: '/connexion', label: 'Connexion', icon: User, end: false }

  return (
    <nav className="nav" aria-label="Navigation principale">
      {[...LINKS, account].map(({ to, label, icon: Icon, end }) => (
        <NavLink key={to} to={to} end={end} className="nav__link">
          <Icon className="nav__icon" size={22} strokeWidth={1.9} aria-hidden="true" />
          <span className="nav__label">{label}</span>
        </NavLink>
      ))}
    </nav>
  )
}
