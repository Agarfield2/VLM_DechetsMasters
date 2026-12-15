import { Link, Outlet } from 'react-router-dom'
import Navbar from './Navbar'

export default function Layout() {
  return (
    <div className="app">
      <header className="header">
        <div className="header__inner">
          <Link to="/" className="brand">
            <span className="brand__logo" aria-hidden="true">♻️</span>
            DechetsMasters
          </Link>
          <Navbar />
        </div>
      </header>
      <div className="app__content">
        <Outlet />
      </div>
      <footer className="footer">
        DechetsMasters, projet ISEN M2 : zéro déchet dans la rade de Brest. <Link to="/confidentialite">Confidentialité</Link>
      </footer>
    </div>
  )
}
