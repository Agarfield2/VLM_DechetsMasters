import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, vi } from 'vitest'
import { jsonResponse, renderApp, USER } from '../../test/helpers'
import type { Collection, OwnedCard, Rarity } from '../../types'

const COMMUNE: Rarity = { code: 'commune', label: 'Commune', rank: 1, color: '#5f6b68' }
const LEGEND: Rarity = { code: 'legendaire', label: 'Légendaire', rank: 4, color: '#c77800' }
const PLASTIC = { slug: 'plastique', name: 'Plastiques', color: '#e8590c', icon: '🧴' }
const GLASS = { slug: 'verre', name: 'Verre', color: '#2b8a3e', icon: '🍾' }

function owned(slug: string, name: string, family = PLASTIC, quantity = 0, rarity = COMMUNE): OwnedCard {
  return {
    id: 1, slug, name, icon: '🧴', description: 'd', family, rarity,
    degradation: { label: '1 an', years: 1 }, pollution: { level: 1, text: 'p' },
    bin: { code: 'jaune', label: 'Bac jaune' }, recyclingTip: 't', quantity,
    firstObtainedAt: quantity ? '2026-12-15T08:00:00+01:00' : null,
  }
}

const DATA: Collection = {
  progress: { owned: 2, total: 4, percent: 50, duplicates: 2, totalCards: 4 },
  families: [{ ...PLASTIC, owned: 1, total: 2 }, { ...GLASS, owned: 1, total: 2 }],
  rarities: [{ ...COMMUNE, owned: 2, total: 3 }, { ...LEGEND, owned: 0, total: 1 }],
  cards: [
    owned('bouteille-plastique', 'Bouteille en plastique', PLASTIC, 3),
    owned('filet-peche', 'Filet de pêche fantôme', PLASTIC, 0, LEGEND),
    owned('bouteille-verre', 'Bouteille en verre', GLASS, 1),
    owned('bocal-verre', 'Bocal en verre', GLASS, 0),
  ],
}

const EMPTY: Collection = {
  ...DATA,
  progress: { owned: 0, total: 4, percent: 0, duplicates: 0, totalCards: 0 },
  cards: DATA.cards.map((c) => ({ ...c, quantity: 0, firstObtainedAt: null })),
}

const fetchMock = vi.fn()
function api(data: Collection | Response) {
  fetchMock.mockImplementation((url: string) => {
    if (url === '/api/auth/me') return Promise.resolve(jsonResponse({ user: USER }))
    if (url === '/api/collection') return Promise.resolve(data instanceof Response ? data : jsonResponse(data))
    return Promise.reject(new Error(`URL inattendue : ${url}`))
  })
}

beforeEach(() => {
  localStorage.clear()
  localStorage.setItem('dm_token', 'jeton')
  fetchMock.mockReset()
  vi.stubGlobal('fetch', fetchMock)
})
afterEach(() => vi.unstubAllGlobals())

describe('ma collection', () => {
  it('affiche la progression globale, par famille et par rareté', async () => {
    api(DATA)
    renderApp('/collection')

    expect(await screen.findByRole('heading', { name: 'Ma collection' })).toBeInTheDocument()
    const bar = screen.getByRole('progressbar', { name: /progression de la collection/i })
    expect(bar).toHaveAttribute('aria-valuenow', '2')
    expect(bar).toHaveAttribute('aria-valuemax', '4')
    expect(screen.getByText('(50 %)')).toBeInTheDocument()
    expect(screen.getByText('2 doublons au total')).toBeInTheDocument()
    const byFamily = screen.getByRole('heading', { name: 'Par famille' }).nextElementSibling as HTMLElement
    const plastics = within(byFamily).getByText(/Plastiques/).closest('li') as HTMLElement
    expect(within(plastics).getByText('1/2')).toBeInTheDocument()
    const byRarity = screen.getByRole('heading', { name: 'Par rareté' }).nextElementSibling as HTMLElement
    const legendary = within(byRarity).getByText('Légendaire').closest('li') as HTMLElement
    expect(within(legendary).getByText('0/1')).toBeInTheDocument()
  })

  it('montre les cartes possédées avec leurs exemplaires et masque celles à découvrir', async () => {
    api(DATA)
    renderApp('/collection')

    expect(await screen.findByRole('link', { name: /bouteille en plastique/i })).toHaveAttribute('href', '/cartes/bouteille-plastique')
    expect(screen.getByLabelText('3 exemplaires')).toHaveTextContent('×3')
    expect(screen.queryByLabelText('1 exemplaires')).not.toBeInTheDocument()
    expect(screen.getAllByLabelText('Carte à découvrir')).toHaveLength(2)
    expect(screen.queryByText('Filet de pêche fantôme')).not.toBeInTheDocument()
  })

  it('filtre : possédées, à découvrir, famille', async () => {
    api(DATA)
    const user = userEvent.setup()
    renderApp('/collection')
    await screen.findByRole('link', { name: /bouteille en plastique/i })

    const group = screen.getByRole('group', { name: 'Afficher' })
    await user.click(within(group).getByRole('button', { name: 'Possédées' }))
    expect(screen.queryByLabelText('Carte à découvrir')).not.toBeInTheDocument()
    expect(screen.getAllByRole('link', { name: /bouteille/i })).toHaveLength(2)

    await user.click(within(group).getByRole('button', { name: 'À découvrir' }))
    expect(screen.getAllByLabelText('Carte à découvrir')).toHaveLength(2)

    await user.click(within(group).getByRole('button', { name: 'Toutes' }))
    await user.selectOptions(screen.getByLabelText('Famille'), 'verre')
    expect(screen.getAllByRole('link', { name: /bouteille en verre/i })).toHaveLength(1)
    expect(screen.queryByRole('link', { name: /plastique/i })).not.toBeInTheDocument()
  })

  it('invite à scanner quand la collection est vide', async () => {
    api(EMPTY)
    renderApp('/collection')
    expect(await screen.findByText(/ta collection est vide/i)).toBeInTheDocument()
    expect(screen.getByRole('link', { name: /scanner un déchet/i })).toHaveAttribute('href', '/scan')
    expect(screen.getAllByLabelText('Carte à découvrir')).toHaveLength(4)
  })

  it('affiche une erreur avec Réessayer', async () => {
    api(jsonResponse({ error: 'Erreur interne du serveur' }, 500))
    const user = userEvent.setup()
    renderApp('/collection')
    expect(await screen.findByRole('alert')).toHaveTextContent('Erreur interne du serveur')

    api(DATA)
    await user.click(screen.getByRole('button', { name: /réessayer/i }))
    expect(await screen.findByRole('heading', { name: 'Ma collection' })).toBeInTheDocument()
  })

  it('exige une connexion', () => {
    localStorage.clear()
    renderApp('/collection')
    expect(screen.getByRole('heading', { name: 'Connexion' })).toBeInTheDocument()
  })

  it('affiche les cartes possédées avant celles à découvrir', async () => {
    api(DATA)
    renderApp('/collection')
    await screen.findByRole('heading', { name: 'Mes cartes' })
    const tiles = screen.getAllByRole('listitem').filter((li) => li.querySelector('.card-tile'))
    const owned = tiles.map((li) => li.querySelector('.card-tile--locked') === null)
    expect(owned).toEqual([true, true, false, false])
  })
})
