import { createElement } from 'react'
import { iconForCard, iconForFamily } from './icon-map'

/** Icone d'une carte dans une pastille teintee de la couleur de rarete (variable CSS --rarity). */
export function CardIcon({ slug, familySlug, size = 40 }: { slug: string; familySlug?: string; size?: number }) {
  return (
    <span className="card-icon" aria-hidden="true" style={{ width: size * 1.8, height: size * 1.8 }}>
      {createElement(iconForCard(slug, familySlug), { size, strokeWidth: 1.75 })}
    </span>
  )
}

export function FamilyIcon({ slug, size = 18 }: { slug: string; size?: number }) {
  return createElement(iconForFamily(slug), { className: 'inline-icon', size, strokeWidth: 2, 'aria-hidden': true })
}
