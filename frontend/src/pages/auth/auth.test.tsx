import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, vi } from 'vitest'
import { jsonResponse, renderApp, USER } from '../../test/helpers'

const fetchMock = vi.fn()

beforeEach(() => {
  localStorage.clear()
  fetchMock.mockReset()
  vi.stubGlobal('fetch', fetchMock)
})
afterEach(() => vi.unstubAllGlobals())

describe('connexion', () => {
  it('connecte le joueur, stocke le jeton et affiche son pseudo dans la navigation', async () => {
    fetchMock.mockResolvedValueOnce(jsonResponse({ token: 'jeton-123', user: USER }))
    const user = userEvent.setup()
    renderApp('/connexion')

    await user.type(screen.getByLabelText('Email'), 'joueur@example.com')
    await user.type(screen.getByLabelText('Mot de passe'), 'motdepasse1')
    await user.click(screen.getByRole('button', { name: /se connecter/i }))

    await waitFor(() => expect(localStorage.getItem('dm_token')).toBe('jeton-123'))
    expect(fetchMock).toHaveBeenCalledWith(
      '/api/auth/login',
      expect.objectContaining({ method: 'POST', body: JSON.stringify({ email: 'joueur@example.com', password: 'motdepasse1' }) }),
    )
    const nav = await screen.findByRole('navigation', { name: /navigation principale/i })
    expect(nav).toHaveTextContent('joueur')
  })

  it("affiche le message du serveur quand les identifiants sont faux", async () => {
    fetchMock.mockResolvedValueOnce(jsonResponse({ error: 'Email ou mot de passe incorrect' }, 401))
    const user = userEvent.setup()
    renderApp('/connexion')

    await user.type(screen.getByLabelText('Email'), 'joueur@example.com')
    await user.type(screen.getByLabelText('Mot de passe'), 'mauvais')
    await user.click(screen.getByRole('button', { name: /se connecter/i }))

    expect(await screen.findByRole('alert')).toHaveTextContent('Email ou mot de passe incorrect')
    expect(localStorage.getItem('dm_token')).toBeNull()
  })

  it('redirige un visiteur non connecte vers la connexion quand il ouvre sa collection', () => {
    renderApp('/collection')
    expect(screen.getByRole('heading', { name: 'Connexion' })).toBeInTheDocument()
  })

  it('restaure la session depuis un jeton stocke', async () => {
    localStorage.setItem('dm_token', 'jeton-existant')
    fetchMock.mockResolvedValueOnce(jsonResponse({ user: USER }))
    renderApp('/profil')

    expect(await screen.findByRole('heading', { name: 'Mon profil' })).toBeInTheDocument()
    expect(fetchMock).toHaveBeenCalledWith('/api/auth/me', expect.objectContaining({
      headers: expect.objectContaining({ Authorization: 'Bearer jeton-existant' }),
    }))
  })

  it('efface un jeton refuse par le serveur', async () => {
    localStorage.setItem('dm_token', 'jeton-perime')
    fetchMock.mockResolvedValueOnce(jsonResponse({ error: 'Session invalide ou expirée' }, 401))
    renderApp('/profil')

    expect(await screen.findByRole('heading', { name: 'Connexion' })).toBeInTheDocument()
    expect(localStorage.getItem('dm_token')).toBeNull()
  })

  it('se deconnecte depuis le profil', async () => {
    localStorage.setItem('dm_token', 'jeton')
    fetchMock.mockResolvedValueOnce(jsonResponse({ user: USER }))
    const user = userEvent.setup()
    renderApp('/profil')

    await user.click(await screen.findByRole('button', { name: /se déconnecter/i }))
    expect(localStorage.getItem('dm_token')).toBeNull()
    expect(screen.getByRole('heading', { level: 1, name: /prochaines cartes/i })).toBeInTheDocument()
  })
})

describe('inscription', () => {
  it("bloque l'envoi sans consentement et n'appelle pas le serveur", async () => {
    const user = userEvent.setup()
    renderApp('/inscription')

    await user.type(screen.getByLabelText('Email'), 'a@b.fr')
    await user.type(screen.getByLabelText('Pseudo'), 'joueur')
    await user.type(screen.getByLabelText('Mot de passe'), 'motdepasse1')
    await user.click(screen.getByRole('button', { name: /créer mon compte/i }))

    expect(await screen.findByText(/consentement est obligatoire/i)).toBeInTheDocument()
    expect(fetchMock).not.toHaveBeenCalled()
  })

  it('affiche les erreurs par champ renvoyees par le serveur', async () => {
    fetchMock.mockResolvedValueOnce(jsonResponse({
      error: 'Compte déjà existant',
      fields: { email: 'Cet email est déjà utilisé' },
    }, 409))
    const user = userEvent.setup()
    renderApp('/inscription')

    await user.type(screen.getByLabelText('Email'), 'a@b.fr')
    await user.type(screen.getByLabelText('Pseudo'), 'joueur')
    await user.type(screen.getByLabelText('Mot de passe'), 'motdepasse1')
    await user.click(screen.getByLabelText(/j'accepte/i))
    await user.click(screen.getByRole('button', { name: /créer mon compte/i }))

    expect(await screen.findByText('Cet email est déjà utilisé')).toBeInTheDocument()
    expect(screen.getByLabelText('Email')).toHaveAttribute('aria-invalid', 'true')
  })

  it('cree le compte avec le consentement et connecte le joueur', async () => {
    fetchMock.mockResolvedValueOnce(jsonResponse({ token: 'nouveau', user: USER }, 201))
    const user = userEvent.setup()
    renderApp('/inscription')

    await user.type(screen.getByLabelText('Email'), 'joueur@example.com')
    await user.type(screen.getByLabelText('Pseudo'), 'joueur')
    await user.type(screen.getByLabelText('Mot de passe'), 'motdepasse1')
    await user.click(screen.getByLabelText(/j'accepte/i))
    await user.click(screen.getByRole('button', { name: /créer mon compte/i }))

    await waitFor(() => expect(localStorage.getItem('dm_token')).toBe('nouveau'))
    expect(JSON.parse(fetchMock.mock.calls[0][1].body)).toEqual({
      email: 'joueur@example.com', username: 'joueur', password: 'motdepasse1', consent: true,
    })
  })
})
