import { RARITY_LABELS } from '../types'
import type { CardPreview } from '../types'

export default function CardTile({ card }: { card: CardPreview }) {
  return (
    <article className={`card-tile rarity-${card.rarity}`}>
      <div className="card-tile__icon" aria-hidden="true">{card.icon}</div>
      <h3 className="card-tile__name">{card.name}</h3>
      <span className="card-tile__family">{card.family}</span>
      <span className="badge">{RARITY_LABELS[card.rarity]}</span>
    </article>
  )
}
