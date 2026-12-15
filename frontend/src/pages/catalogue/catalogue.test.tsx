import { screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, vi } from 'vitest'
import { jsonResponse, renderApp } from '../../test/helpers'
import type { Card, Rarity } from '../../types'

const PLASTIC = { slug: 'plastique', name: 'Plastiques', color: '#e8590c', icon: '🧴' }
const METAL = { slug: 'metal', name: 'Métaux', color: '#6c757d', icon: '🥫' }
const RARITIES: Rarity[] = [
  { code: 'commune', label: 'Commune', rank: 1, color: '#5f6b68', sharePct: 40, cardCount: 2 },
  { code: 'legendaire', label: 'Légendaire', rank: 4, color: '#c77800', sharePct: 10, cardCount: 1 },
]

function card(over: Partial<Card> & { slug: string; name: string }): Card {
  return {
    id: 1, icon: '🧴', description: 'Une description.', family: PLASTIC,
    rarity: RARITIES[0], degradation: { label: 'environ 450 ans', years: 450 },
    pollution: { level: 4, text: 'Se fragmente en microplastiques.' },
    bin: { code: 'jaune', label: 'Bac jaune (emballages)' }, recyclingTip: 'Vide-la et écrase-la.', ...over,
  }
}

const BOTTLE = card({ slug: 'bouteille-plastique', name: 'Bouteille en plastique' })
const CAN = card({ slug: 'canette-aluminium', name: 'Canette en aluminium', family: METAL, icon: '🥫' })
const NET = card({ slug: 'filet-peche', name: 'Filet de pêche fantôme', rarity: RARITIES[1] })

const fetchMock = vi.fn()

function api(cards: Card[]) {
  fetchMock.mockImplementation((url: string) => {
    const u = new URL(url, 'http://localhost')
    if (u.pathname === '/api/meta') return Promise.resolve(jsonResponse({ families: [PLASTIC, METAL], rarities: RARITIES }))
    if (u.pathname.startsWith('/api/cards/')) {
      const found = cards.find((c) => `/api/cards/${c.slug}` === u.pathname)
      return Promise.resolve(found ? jsonResponse({ card: found }) : jsonResponse({ error: 'Carte introuvable' }, 404))
    }
    const rarity = u.searchParams.get('rarity')
    const filtered = cards.filter((c) => !rarity || c.rarity.code === rarity)
    return Promise.resolve(jsonResponse({ count: filtered.length, cards: filtered }))
  })
}

beforeEach(() => {
  localStorage.clear()
  fetchMock.mockReset()
  vi.stubGlobal('fetch', fetchMock)
})
afterEach(() => vi.unstubAllGlobals())

const urls = () => fetchMock.mock.calls.map((c) => c[0] as string)

describe('catalogue', () => {
  it('affiche les cartes avec leur rareté et la légende', async () => {
    api([BOTTLE, CAN, NET])
    renderApp('/catalogue')

    expect(await screen.findByRole('heading', { name: 'Bouteille en plastique' })).toBeInTheDocument()
    expect(screen.getByText('3 cartes')).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: /niveaux de rareté/i })).toBeInTheDocument()
    expect(screen.getByText(/environ 10 % des apparitions/)).toBeInTheDocument()
  })

  it('filtre par rareté en appelant l\'API avec le bon paramètre', async () => {
    api([BOTTLE, CAN, NET])
    const user = userEvent.setup()
    renderApp('/catalogue')
    await screen.findByRole('heading', { name: 'Bouteille en plastique' })

    const group = screen.getByRole('group', { name: /filtrer par rareté/i })
    await user.click(within(group).getByRole('button', { name: /légendaire/i }))

    await waitFor(() => expect(screen.getByText('1 carte')).toBeInTheDocument())
    expect(urls().some((u) => u.includes('rarity=legendaire'))).toBe(true)
    expect(screen.queryByRole('heading', { name: 'Bouteille en plastique' })).not.toBeInTheDocument()
    expect(within(group).getByRole('button', { name: /légendaire/i })).toHaveAttribute('aria-pressed', 'true')
  })

  it('attend la fin de la saisie avant de lancer la recherche', async () => {
    api([BOTTLE])
    const user = userEvent.setup()
    renderApp('/catalogue')
    await screen.findByRole('heading', { name: 'Bouteille en plastique' })
    const before = urls().length

    await user.type(screen.getByLabelText(/rechercher une carte/i), 'bou')
    await waitFor(() => expect(urls().some((u) => u.includes('q=bou'))).toBe(true))

    const searchCalls = urls().slice(before).filter((u) => u.includes('q='))
    expect(searchCalls).toEqual(['/api/cards?q=bou&sort=name'])
  })

  it('propose d\'effacer les filtres quand rien ne correspond', async () => {
    api([])
    renderApp('/catalogue')
    expect(await screen.findByText(/aucune carte ne correspond/i)).toBeInTheDocument()
  })

  it('affiche une erreur avec un bouton Réessayer quand le serveur est injoignable', async () => {
    fetchMock.mockRejectedValue(new TypeError('network'))
    const user = userEvent.setup()
    renderApp('/catalogue')

    expect(await screen.findByRole('alert')).toHaveTextContent(/impossible de joindre le serveur/i)
    api([BOTTLE])
    await user.click(screen.getByRole('button', { name: /réessayer/i }))
    expect(await screen.findByRole('heading', { name: 'Bouteille en plastique' })).toBeInTheDocument()
  })
})

describe('fiche carte', () => {
  it('affiche dégradation, pollution, poubelle et conseil', async () => {
    api([BOTTLE])
    renderApp('/cartes/bouteille-plastique')

    expect(await screen.findByRole('heading', { level: 1, name: 'Bouteille en plastique' })).toBeInTheDocument()
    expect(screen.getByText('environ 450 ans')).toBeInTheDocument()
    expect(screen.getByRole('img', { name: 'Niveau de pollution 4 sur 5' })).toBeInTheDocument()
    expect(screen.getByText('Bac jaune (emballages)')).toBeInTheDocument()
    expect(screen.getByText('Vide-la et écrase-la.')).toBeInTheDocument()
    expect(screen.getByText('Commune')).toBeInTheDocument()
  })

  it('affiche « Carte introuvable » pour un slug inconnu', async () => {
    api([BOTTLE])
    renderApp('/cartes/n-existe-pas')
    expect(await screen.findByRole('heading', { name: 'Carte introuvable' })).toBeInTheDocument()
  })

  it('ouvre la fiche depuis le catalogue', async () => {
    api([BOTTLE])
    const user = userEvent.setup()
    renderApp('/catalogue')
    await user.click(await screen.findByRole('link', { name: /bouteille en plastique/i }))
    expect(await screen.findByRole('heading', { level: 1, name: 'Bouteille en plastique' })).toBeInTheDocument()
  })
})
