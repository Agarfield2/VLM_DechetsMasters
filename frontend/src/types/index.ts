export type RarityCode = 'commune' | 'peu_commune' | 'rare' | 'legendaire'

export interface Rarity {
  code: RarityCode
  label: string
  rank: number
  color: string
  sharePct?: number
  cardCount?: number
}

export interface Family {
  slug: string
  name: string
  color: string
  icon: string
  cardCount?: number
}

export type BinCode = 'jaune' | 'verre' | 'compost' | 'ordures' | 'decheterie' | 'collecte'

/** Carte telle que renvoyee par l'API (GET /api/cards). */
export interface Card {
  id: number
  slug: string
  name: string
  icon: string
  description: string
  family: Family
  rarity: Rarity
  degradation: { label: string; years: number }
  pollution: { level: number; text: string }
  bin: { code: BinCode; label: string }
  recyclingTip: string
}

export interface User {
  id: number
  email: string
  username: string
  createdAt: string
}

/** Sous-ensemble suffisant pour afficher une vignette de carte. */
export type CardTileData = Pick<Card, 'slug' | 'name'> & {
  family: Pick<Family, 'name'> & { slug?: string }
  rarity: Pick<Rarity, 'code' | 'label'>
}

export type ScanStatus = 'identified' | 'uncertain' | 'unknown' | 'confirmed' | 'corrected'

export interface ScanInfo {
  id: number
  status: ScanStatus
  label: string
  confidence: number
  threshold?: number
}

/** Reponse de POST /api/scan. */
export interface ScanResult {
  scan: ScanInfo
  card: Card | null
  suggestion: Card | null
  collection: CollectionGain | null
  warning?: string
}

/** Resultat d'un ajout a la collection : nouvelle carte ou doublon. */
export interface CollectionGain {
  isNew: boolean
  quantity: number
}

export interface OwnedCard extends Card {
  quantity: number
  firstObtainedAt: string | null
}

export interface Collection {
  progress: { owned: number; total: number; percent: number; duplicates: number; totalCards: number }
  families: (Family & { owned: number; total: number })[]
  rarities: (Rarity & { owned: number; total: number })[]
  cards: OwnedCard[]
}
