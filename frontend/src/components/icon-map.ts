import {
  Banana, BatteryFull, Bubbles, Cigarette, CircleDot, Coffee, Carrot, Cuboid, Cylinder, Disc, Droplets, Fuel,
  FlaskRound, Gem, LifeBuoy, Leaf, Lightbulb, Magnet, Milk, Network, Newspaper, Package, PackageOpen, Pipette,
  Receipt, Recycle, Shirt, ShoppingBag, Smartphone, SprayCan, Trash2, TriangleAlert, CupSoda, Utensils, Wine, Zap,
} from 'lucide-react'
import type { LucideIcon } from 'lucide-react'

/** Une icone par carte (les emoji de la base servent de repli de donnees, plus d'affichage). */
const CARD_ICONS: Record<string, LucideIcon> = {
  'bouteille-plastique': Milk,
  'sac-plastique': ShoppingBag,
  'bouchon-plastique': Disc,
  'gobelet-plastique': Coffee,
  'paille-plastique': Pipette,
  'couvert-plastique': Utensils,
  polystyrene: Cuboid,
  'filet-peche': Network,
  'canette-aluminium': CupSoda,
  'boite-conserve': Cylinder,
  aerosol: SprayCan,
  'capsule-cafe': CircleDot,
  'bouteille-verre': Wine,
  'bocal-verre': FlaskRound,
  'verre-casse': Gem,
  carton: PackageOpen,
  'papier-journal': Newspaper,
  'brique-alimentaire': Package,
  'ticket-caisse': Receipt,
  epluchure: Carrot,
  'peau-banane': Banana,
  pile: BatteryFull,
  ampoule: Lightbulb,
  electronique: Smartphone,
  'batterie-lithium': Zap,
  'bidon-hydrocarbures': Fuel,
  megot: Cigarette,
  'chewing-gum': Bubbles,
  textile: Shirt,
  pneu: LifeBuoy,
}

const FAMILY_ICONS: Record<string, LucideIcon> = {
  plastique: Droplets,
  metal: Magnet,
  verre: Wine,
  papier_carton: Package,
  organique: Leaf,
  dangereux: TriangleAlert,
  autre: Trash2,
}

export function iconForCard(slug: string, familySlug?: string): LucideIcon {
  return CARD_ICONS[slug] ?? (familySlug ? FAMILY_ICONS[familySlug] : undefined) ?? Recycle
}

export function iconForFamily(slug: string): LucideIcon {
  return FAMILY_ICONS[slug] ?? Recycle
}
