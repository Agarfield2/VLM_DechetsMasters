import { NavLink } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'

const LINKS = [
  { to: '/', label: 'Accueil', icon: '🏠', end: true },
  { to: '/catalogue', label: 'Catalogue', icon: '🃏', end: false },
  { to: '/scan', label: 'Scan', icon: '📷', end: false },
  { to: '/collection', label: 'Collection', icon: '📚', end: false },
]

export default function Navbar() {
  const { user } = useAuth()
  const account = user
    ? { to: '/profil', label: user.username, icon: '👤', end: false }
    : { to: '/connexion', label: 'Connexion', icon: '👤', end: false }

  return (
    <nav className="nav" aria-label="Navigation principale">
      {[...LINKS, account].map((link) => (
        <NavLink key={link.to} to={link.to} end={link.end} className="nav__link">
          <span className="nav__icon" aria-hidden="true">{link.icon}</span>
          <span className="nav__label">{link.label}</span>
        </NavLink>
      ))}
    </nav>
  )
}
