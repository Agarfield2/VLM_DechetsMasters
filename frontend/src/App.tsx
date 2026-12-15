import { Route, Routes } from 'react-router-dom'
import ComingSoon from './components/ComingSoon'
import Layout from './components/Layout'
import ProtectedRoute from './components/ProtectedRoute'
import CardDetail from './pages/catalogue/CardDetail'
import Catalogue from './pages/catalogue/Catalogue'
import Login from './pages/auth/Login'
import Register from './pages/auth/Register'
import Home from './pages/Home'
import Profile from './pages/profile/Profile'
import Scan from './pages/scan/Scan'

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<Home />} />
        <Route path="catalogue" element={<Catalogue />} />
        <Route path="cartes/:slug" element={<CardDetail />} />
        <Route path="connexion" element={<Login />} />
        <Route path="inscription" element={<Register />} />
        <Route element={<ProtectedRoute />}>
          <Route path="collection" element={<ComingSoon icon="📚" title="Ma collection">Ta collection de cartes sera disponible bientôt.</ComingSoon>} />
          <Route path="scan" element={<Scan />} />
          <Route path="profil" element={<Profile />} />
        </Route>
        <Route path="*" element={<ComingSoon icon="🧭" title="Page introuvable">Cette page n'existe pas. Retourne à l'accueil pour continuer la chasse.</ComingSoon>} />
      </Route>
    </Routes>
  )
}
