import { Camera } from 'lucide-react'
import { Link } from 'react-router-dom'
import CardTile from '../components/CardTile'
import type { CardTileData } from '../types'

// Apercu statique : le catalogue reel (API) arrive au Sprint 2.
const SAMPLE_CARDS: (CardTileData)[] = [
  { slug: 'bouteille-plastique', name: 'Bouteille en plastique', family: { name: 'Plastiques', slug: 'plastique' }, rarity: { code: 'commune', label: 'Commune' } },
  { slug: 'canette-aluminium', name: 'Canette en aluminium', family: { name: 'Métaux', slug: 'metal' }, rarity: { code: 'commune', label: 'Commune' } },
  { slug: 'pile', name: 'Pile usagée', family: { name: 'Déchets dangereux', slug: 'dangereux' }, rarity: { code: 'rare', label: 'Rare' } },
  { slug: 'filet-peche', name: 'Filet de pêche fantôme', family: { name: 'Plastiques', slug: 'plastique' }, rarity: { code: 'legendaire', label: 'Légendaire' } },
]

export default function Home() {
  return (
    <>
      <section className="hero">
        <h1>Et si les déchets devenaient les prochaines cartes à collectionner ?</h1>
        <p>
          Pars à la chasse aux déchets, scanne tes trouvailles et débloque des cartes avec leurs propres
          caractéristiques. Certaines sont communes, d'autres beaucoup plus rares.
        </p>
        <div className="hero__actions">
          <Link to="/scan" className="btn btn--accent"><Camera size={20} aria-hidden="true" /> Scanner un déchet</Link>
          <Link to="/catalogue" className="btn btn--ghost">Voir le catalogue</Link>
        </div>
      </section>

      <h2>Comment ça marche</h2>
      <ol className="steps">
        <li><span><strong>Photographie</strong> un déchet ramassé.</span></li>
        <li><span><strong>L'IA l'identifie</strong> et te donne sa carte.</span></li>
        <li><span><strong>Apprends à le trier</strong> et complète ta collection.</span></li>
      </ol>

      <h2>Un aperçu des cartes</h2>
      <div className="card-grid">
        {SAMPLE_CARDS.map((card) => (
          <CardTile key={card.slug} card={card} />
        ))}
      </div>
    </>
  )
}
