import { Route, Routes } from 'react-router-dom'
import ComingSoon from './components/ComingSoon'
import Layout from './components/Layout'
import Home from './pages/Home'
import Scan from './pages/scan/Scan'

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<Home />} />
        <Route path="catalogue" element={<ComingSoon icon="🃏" title="Catalogue">Le catalogue des cartes arrive au prochain sprint.</ComingSoon>} />
        <Route path="scan" element={<Scan />} />
        <Route path="collection" element={<ComingSoon icon="📚" title="Ma collection">Ta collection de cartes sera disponible bientôt.</ComingSoon>} />
        <Route path="connexion" element={<ComingSoon icon="👤" title="Connexion">La création de compte et la connexion arrivent au prochain sprint.</ComingSoon>} />
        <Route path="*" element={<ComingSoon icon="🧭" title="Page introuvable">Cette page n'existe pas. Retourne à l'accueil pour continuer la chasse.</ComingSoon>} />
      </Route>
    </Routes>
  )
}
