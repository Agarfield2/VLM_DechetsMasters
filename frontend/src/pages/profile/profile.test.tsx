import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, vi } from 'vitest'
import { jsonResponse, renderApp, USER } from '../../test/helpers'

const fetchMock = vi.fn()

beforeEach(() => {
  localStorage.clear()
  localStorage.setItem('dm_token', 'jeton')
  fetchMock.mockReset()
  vi.stubGlobal('fetch', fetchMock)
})
afterEach(() => vi.unstubAllGlobals())

async function openDeleteForm(user: ReturnType<typeof userEvent.setup>) {
  renderApp('/profil')
  await user.click(await screen.findByRole('button', { name: /supprimer mon compte/i }))
}

describe('suppression du compte (RGPD)', () => {
  it('demande une confirmation explicite et le mot de passe avant de supprimer', async () => {
    fetchMock.mockResolvedValueOnce(jsonResponse({ user: USER }))
    const user = userEvent.setup()
    await openDeleteForm(user)

    expect(screen.getByRole('alert')).toHaveTextContent(/définitive/i)
    expect(screen.getByRole('button', { name: /supprimer définitivement/i })).toBeDisabled()
    expect(fetchMock).toHaveBeenCalledTimes(1) // seulement /auth/me : rien n'est supprimé sans mot de passe
  })

  it('peut être annulée sans rien supprimer', async () => {
    fetchMock.mockResolvedValueOnce(jsonResponse({ user: USER }))
    const user = userEvent.setup()
    await openDeleteForm(user)
    await user.click(screen.getByRole('button', { name: /annuler/i }))
    expect(screen.getByRole('button', { name: /supprimer mon compte/i })).toBeInTheDocument()
    expect(fetchMock).toHaveBeenCalledTimes(1)
  })

  it('affiche une erreur et garde le compte si le mot de passe est faux', async () => {
    fetchMock.mockResolvedValueOnce(jsonResponse({ user: USER })).mockResolvedValueOnce(jsonResponse({ error: 'Mot de passe incorrect' }, 403))
    const user = userEvent.setup()
    await openDeleteForm(user)
    await user.type(screen.getByLabelText(/confirme avec ton mot de passe/i), 'faux')
    await user.click(screen.getByRole('button', { name: /supprimer définitivement/i }))

    expect(await screen.findByText('Mot de passe incorrect')).toBeInTheDocument()
    expect(localStorage.getItem('dm_token')).toBe('jeton')
  })

  it('supprime le compte, efface la session et revient à l\'accueil', async () => {
    fetchMock.mockResolvedValueOnce(jsonResponse({ user: USER })).mockResolvedValueOnce(jsonResponse({ deleted: true }))
    const user = userEvent.setup()
    await openDeleteForm(user)
    await user.type(screen.getByLabelText(/confirme avec ton mot de passe/i), 'motdepasse1')
    await user.click(screen.getByRole('button', { name: /supprimer définitivement/i }))

    expect(await screen.findByRole('heading', { level: 1, name: /prochaines cartes/i })).toBeInTheDocument()
    expect(localStorage.getItem('dm_token')).toBeNull()
    const [url, init] = fetchMock.mock.calls[1]
    expect(url).toBe('/api/auth/me')
    expect(init.method).toBe('DELETE')
    expect(JSON.parse(init.body)).toEqual({ password: 'motdepasse1' })
  })
})

describe('page de confidentialité', () => {
  it('est accessible sans connexion et dit que les photos ne sont pas conservées', () => {
    localStorage.clear()
    renderApp('/confidentialite')
    expect(screen.getByRole('heading', { level: 1, name: 'Confidentialité' })).toBeInTheDocument()
    expect(screen.getByText(/elles sont envoyées pour analyse, puis supprimées/i)).toBeInTheDocument()
    expect(screen.getByText(/ne demande ni n'utilise la géolocalisation/i)).toBeInTheDocument()
  })

  it('est liée depuis le pied de page', () => {
    localStorage.clear()
    renderApp('/')
    expect(screen.getByRole('link', { name: 'Confidentialité' })).toHaveAttribute('href', '/confidentialite')
  })
})
