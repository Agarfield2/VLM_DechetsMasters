import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, vi } from 'vitest'
import { jsonResponse, renderApp, USER } from '../../test/helpers'
import type { Card, Rarity, ScanResult } from '../../types'

const COMMUNE: Rarity = { code: 'commune', label: 'Commune', rank: 1, color: '#5f6b68' }

function card(slug: string, name: string, icon = '🧴'): Card {
  return {
    id: 1, slug, name, icon, description: `Description de ${name}.`,
    family: { slug: 'plastique', name: 'Plastiques', color: '#e8590c', icon: '🧴' },
    rarity: COMMUNE, degradation: { label: 'environ 450 ans', years: 450 },
    pollution: { level: 3, text: 'Pollue.' }, bin: { code: 'jaune', label: 'Bac jaune (emballages)' },
    recyclingTip: 'Trie-le bien.',
  }
}

const BOTTLE = card('bouteille-plastique', 'Bouteille en plastique')
const BUTT = card('megot', 'Mégot de cigarette', '🚬')
const BATTERY = card('pile', 'Pile usagée', '🔋')

const fetchMock = vi.fn()

/** Pile simulee : l'API repond selon l'URL ; `scanResponse` est la reponse de POST /scan. */
function stack(scanResponse: ScanResult | Response, resolved: Card = BUTT) {
  fetchMock.mockImplementation((url: string) => {
    if (url === '/api/auth/me') return Promise.resolve(jsonResponse({ user: USER }))
    if (url === '/api/scan') return Promise.resolve(scanResponse instanceof Response ? scanResponse : jsonResponse(scanResponse, 201))
    if (url.endsWith('/resolve')) return Promise.resolve(jsonResponse({ scan: { id: 7, status: 'confirmed', label: 'x', confidence: 0.4 }, card: resolved }))
    if (url.startsWith('/api/cards')) return Promise.resolve(jsonResponse({ count: 3, cards: [BATTERY, BOTTLE, BUTT] }))
    return Promise.reject(new Error(`URL inattendue : ${url}`))
  })
}

const result = (over: Partial<ScanResult> & Pick<ScanResult, 'scan'>): ScanResult => ({ card: null, suggestion: null, collection: null, ...over })
const calls = (suffix: string) => fetchMock.mock.calls.filter((c) => (c[0] as string).endsWith(suffix))

async function openScan(user: ReturnType<typeof userEvent.setup>) {
  localStorage.setItem('dm_token', 'jeton')
  renderApp('/scan')
  await screen.findByRole('heading', { name: 'Scanner un déchet' })
  return user
}

async function consentAndUpload(user: ReturnType<typeof userEvent.setup>, file = new File(['x'], 'megot.png', { type: 'image/png' })) {
  await user.click(screen.getByLabelText(/j'accepte que ma photo/i))
  await user.upload(screen.getByLabelText('Choisir un fichier image'), file)
  await user.click(screen.getByRole('button', { name: 'Analyser' }))
}

beforeEach(() => {
  localStorage.clear()
  fetchMock.mockReset()
  vi.stubGlobal('fetch', fetchMock)
  vi.stubGlobal('URL', Object.assign(URL, { createObjectURL: vi.fn(() => 'blob:apercu'), revokeObjectURL: vi.fn() }))
})
afterEach(() => vi.unstubAllGlobals())

describe('scan : accès et consentement', () => {
  it('renvoie un visiteur non connecté vers la connexion', () => {
    renderApp('/scan')
    expect(screen.getByRole('heading', { name: 'Connexion' })).toBeInTheDocument()
  })

  it("désactive la caméra, le fichier et l'analyse tant que le consentement n'est pas donné", async () => {
    stack(result({ scan: { id: 1, status: 'unknown', label: 'x', confidence: 0 } }))
    const user = await openScan(userEvent.setup())

    expect(screen.getByRole('button', { name: /prendre une photo/i })).toBeDisabled()
    expect(screen.getByRole('button', { name: /choisir un fichier/i })).toBeDisabled()
    expect(screen.getByRole('button', { name: 'Analyser' })).toBeDisabled()

    await user.click(screen.getByLabelText(/j'accepte que ma photo/i))
    expect(screen.getByRole('button', { name: /prendre une photo/i })).toBeEnabled()
  })

  it("propose la caméra arrière du téléphone via l'attribut capture", async () => {
    stack(result({ scan: { id: 1, status: 'unknown', label: 'x', confidence: 0 } }))
    await openScan(userEvent.setup())
    expect(screen.getByLabelText('Prendre une photo', { selector: 'input' })).toHaveAttribute('capture', 'environment')
  })
})

describe('scan : envoi', () => {
  it('envoie la photo en multipart avec le consentement et le jeton, sans fixer le Content-Type', async () => {
    stack(result({ scan: { id: 1, status: 'identified', label: 'plastic bottle', confidence: 0.91 }, card: BOTTLE }))
    const user = await openScan(userEvent.setup())
    await consentAndUpload(user)

    await screen.findByRole('heading', { name: /déchet identifié/i })
    const [, init] = calls('/scan')[0]
    expect(init.body).toBeInstanceOf(FormData)
    expect(init.body.get('consent')).toBe('true')
    expect((init.body.get('image') as File).name).toBe('megot.png')
    expect(init.headers.Authorization).toBe('Bearer jeton')
    expect(init.headers['Content-Type']).toBeUndefined()
  })

  it("refuse un fichier qui n'est pas une image sans appeler le serveur", async () => {
    stack(result({ scan: { id: 1, status: 'unknown', label: 'x', confidence: 0 } }))
    const user = await openScan(userEvent.setup({ applyAccept: false }))
    await user.click(screen.getByLabelText(/j'accepte que ma photo/i))
    await user.upload(screen.getByLabelText('Choisir un fichier image'), new File(['x'], 'note.pdf', { type: 'application/pdf' }))

    expect(await screen.findByRole('alert')).toHaveTextContent(/format non accepté/i)
    expect(screen.getByRole('button', { name: 'Analyser' })).toBeDisabled()
    expect(calls('/scan')).toHaveLength(0)
  })

  it('refuse une photo de plus de 10 Mo', async () => {
    stack(result({ scan: { id: 1, status: 'unknown', label: 'x', confidence: 0 } }))
    const user = await openScan(userEvent.setup())
    await user.click(screen.getByLabelText(/j'accepte que ma photo/i))
    const big = new File(['x'], 'grosse.png', { type: 'image/png' })
    Object.defineProperty(big, 'size', { value: 11 * 1024 * 1024 })
    await user.upload(screen.getByLabelText('Choisir un fichier image'), big)
    expect(await screen.findByRole('alert')).toHaveTextContent(/trop lourde/i)
  })

  it("affiche l'erreur du serveur et laisse réessayer", async () => {
    stack(jsonResponse({ error: 'Formats acceptés : JPEG, PNG et WebP' }, 415))
    const user = await openScan(userEvent.setup())
    await consentAndUpload(user)
    expect(await screen.findByRole('alert')).toHaveTextContent('Formats acceptés : JPEG, PNG et WebP')
    expect(screen.getByRole('button', { name: 'Analyser' })).toBeInTheDocument()
  })

  it("n'affiche plus l'aperçu de la photo une fois l'analyse terminée", async () => {
    stack(result({ scan: { id: 1, status: 'identified', label: 'plastic bottle', confidence: 0.91 }, card: BOTTLE }))
    const user = await openScan(userEvent.setup())
    await user.click(screen.getByLabelText(/j'accepte que ma photo/i))
    await user.upload(screen.getByLabelText('Choisir un fichier image'), new File(['x'], 'a.png', { type: 'image/png' }))
    expect(await screen.findByAltText('Aperçu de ta photo')).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Analyser' }))
    await screen.findByRole('heading', { name: /déchet identifié/i })
    expect(screen.queryByAltText('Aperçu de ta photo')).not.toBeInTheDocument()
  })
})

describe('scan : les trois issues', () => {
  it('identifié : affiche la carte et le pourcentage', async () => {
    stack(result({ scan: { id: 1, status: 'identified', label: 'plastic bottle', confidence: 0.91 }, card: BOTTLE }))
    const user = await openScan(userEvent.setup())
    await consentAndUpload(user)

    expect(await screen.findByRole('heading', { name: 'Déchet identifié (91 %)' })).toBeInTheDocument()
    expect(screen.getByRole('heading', { level: 1, name: 'Bouteille en plastique' })).toBeInTheDocument()
    expect(screen.getByText('Bac jaune (emballages)')).toBeInTheDocument()
  })

  it('incertain : propose la suggestion et la confirme', async () => {
    stack(result({ scan: { id: 7, status: 'uncertain', label: 'cigarette butt', confidence: 0.41 }, suggestion: BUTT }), BUTT)
    const user = await openScan(userEvent.setup())
    await consentAndUpload(user)

    expect(await screen.findByRole('heading', { name: 'Je ne suis pas sûr (41 %)' })).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: /oui, c'est cette carte/i }))

    expect(await screen.findByRole('heading', { name: 'Carte retenue' })).toBeInTheDocument()
    const [url, init] = calls('/resolve')[0]
    expect(url).toBe('/api/scans/7/resolve')
    expect(JSON.parse(init.body)).toEqual({ slug: 'megot' })
  })

  it('incertain : « Non » ouvre la liste pour choisir soi-même', async () => {
    stack(result({ scan: { id: 7, status: 'uncertain', label: 'cigarette butt', confidence: 0.41 }, suggestion: BUTT }), BATTERY)
    const user = await openScan(userEvent.setup())
    await consentAndUpload(user)
    await user.click(await screen.findByRole('button', { name: /non, je choisis moi-même/i }))

    await user.click(await screen.findByRole('button', { name: /pile usagée/i }))
    expect(await screen.findByRole('heading', { name: 'Carte retenue' })).toBeInTheDocument()
    expect(JSON.parse(calls('/resolve')[0][1].body)).toEqual({ slug: 'pile' })
  })

  it('inconnu : liste de correction avec recherche insensible aux accents', async () => {
    stack(result({ scan: { id: 8, status: 'unknown', label: 'spaceship', confidence: 0.9 } }), BUTT)
    const user = await openScan(userEvent.setup())
    await consentAndUpload(user)

    expect(await screen.findByRole('heading', { name: /je n'ai pas reconnu ce déchet/i })).toBeInTheDocument()
    await user.type(screen.getByLabelText(/chercher ton déchet/i), 'megot')
    const list = screen.getByRole('list')
    expect(within(list).getAllByRole('button')).toHaveLength(1)
    await user.click(within(list).getByRole('button', { name: /mégot/i }))
    expect(await screen.findByRole('heading', { name: 'Carte retenue' })).toBeInTheDocument()
  })

  it("panne de l'IA : le message est affiché et le choix manuel reste possible", async () => {
    stack(result({
      scan: { id: 9, status: 'unknown', label: 'unavailable', confidence: 0 },
      warning: 'Le service de reconnaissance est indisponible. Choisis la carte à la main.',
    }))
    const user = await openScan(userEvent.setup())
    await consentAndUpload(user)
    expect(await screen.findByText(/service de reconnaissance est indisponible/i)).toBeInTheDocument()
    expect(await screen.findByRole('button', { name: /bouteille en plastique/i })).toBeInTheDocument()
  })

  it('identifié : « Ce n\'est pas la bonne carte » permet de corriger', async () => {
    stack(result({ scan: { id: 1, status: 'identified', label: 'plastic bottle', confidence: 0.95 }, card: BOTTLE }), BATTERY)
    const user = await openScan(userEvent.setup())
    await consentAndUpload(user)
    await user.click(await screen.findByRole('button', { name: /ce n'est pas la bonne carte/i }))
    await user.click(await screen.findByRole('button', { name: /pile usagée/i }))

    await screen.findByRole('heading', { name: 'Carte retenue' })
    expect(screen.getByRole('heading', { level: 1, name: 'Pile usagée' })).toBeInTheDocument()
  })

  it('permet de scanner un autre déchet après le résultat', async () => {
    stack(result({ scan: { id: 1, status: 'identified', label: 'plastic bottle', confidence: 0.95 }, card: BOTTLE }))
    const user = await openScan(userEvent.setup())
    await consentAndUpload(user)
    await user.click(await screen.findByRole('button', { name: /scanner un autre déchet/i }))
    expect(await screen.findByRole('heading', { name: /prends ton déchet en photo/i })).toBeInTheDocument()
  })

  it('annonce une nouvelle carte ajoutée à la collection', async () => {
    stack(result({ scan: { id: 1, status: 'identified', label: 'plastic bottle', confidence: 0.95 }, card: BOTTLE, collection: { isNew: true, quantity: 1 } }))
    const user = await openScan(userEvent.setup())
    await consentAndUpload(user)
    expect(await screen.findByText(/nouvelle carte ajoutée à ta collection/i)).toBeInTheDocument()
    expect(screen.getByRole('link', { name: /voir ma collection/i })).toHaveAttribute('href', '/collection')
  })

  it('annonce un doublon avec le nombre d\'exemplaires', async () => {
    stack(result({ scan: { id: 1, status: 'identified', label: 'plastic bottle', confidence: 0.95 }, card: BOTTLE, collection: { isNew: false, quantity: 3 } }))
    const user = await openScan(userEvent.setup())
    await consentAndUpload(user)
    expect(await screen.findByText(/doublon : tu possèdes maintenant cette carte en 3 exemplaires/i)).toBeInTheDocument()
  })

  it('annonce l\'ajout après une correction manuelle', async () => {
    fetchMock.mockImplementation((url: string) => {
      if (url === '/api/auth/me') return Promise.resolve(jsonResponse({ user: USER }))
      if (url === '/api/scan') return Promise.resolve(jsonResponse(result({ scan: { id: 8, status: 'unknown', label: 'x', confidence: 0 } }), 201))
      if (url.endsWith('/resolve')) return Promise.resolve(jsonResponse({ scan: { id: 8, status: 'corrected', label: 'x', confidence: 0 }, card: BATTERY, collection: { isNew: true, quantity: 1 } }))
      return Promise.resolve(jsonResponse({ count: 1, cards: [BATTERY] }))
    })
    const user = await openScan(userEvent.setup())
    await consentAndUpload(user)
    await user.click(await screen.findByRole('button', { name: /pile usagée/i }))
    expect(await screen.findByText(/nouvelle carte ajoutée à ta collection/i)).toBeInTheDocument()
  })
})
