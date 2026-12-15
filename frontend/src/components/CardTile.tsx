import { Link } from 'react-router-dom'
import type { CardTileData } from '../types'

interface Props {
  card: CardTileData
  /** Quand fourni, la vignette devient un lien vers la fiche de la carte. */
  to?: string
}

export default function CardTile({ card, to }: Props) {
  const body = (
    <>
      <div className="card-tile__icon" aria-hidden="true">{card.icon}</div>
      <h3 className="card-tile__name">{card.name}</h3>
      <span className="card-tile__family">{card.family.name}</span>
      <span className="badge">{card.rarity.label}</span>
    </>
  )
  return (
    <article className={`card-tile rarity-${card.rarity.code}`}>
      {to ? <Link to={to} className="card-tile__link">{body}</Link> : body}
    </article>
  )
}
