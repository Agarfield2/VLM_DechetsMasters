import { NavLink } from 'react-router-dom'

const LINKS = [
  { to: '/', label: 'Accueil', icon: '🏠', end: true },
  { to: '/catalogue', label: 'Catalogue', icon: '🃏', end: false },
  { to: '/scan', label: 'Scan', icon: '📷', end: false },
  { to: '/collection', label: 'Collection', icon: '📚', end: false },
  { to: '/connexion', label: 'Connexion', icon: '👤', end: false },
]

export default function Navbar() {
  return (
    <nav className="nav" aria-label="Navigation principale">
      {LINKS.map((link) => (
        <NavLink key={link.to} to={link.to} end={link.end} className="nav__link">
          <span className="nav__icon" aria-hidden="true">{link.icon}</span>
          <span>{link.label}</span>
        </NavLink>
      ))}
    </nav>
  )
}
