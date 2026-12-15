export type Rarity = 'commune' | 'peu_commune' | 'rare' | 'legendaire'

export const RARITY_LABELS: Record<Rarity, string> = {
  commune: 'Commune',
  peu_commune: 'Peu commune',
  rare: 'Rare',
  legendaire: 'Légendaire',
}

/** Version simplifiee d'une carte, suffisante pour l'aperçu (l'API complete arrive au Sprint 2). */
export interface CardPreview {
  slug: string
  name: string
  family: string
  rarity: Rarity
  icon: string
}
