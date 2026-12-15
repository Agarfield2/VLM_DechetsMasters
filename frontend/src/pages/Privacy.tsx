import { Link } from 'react-router-dom'

export default function Privacy() {
  return (
    <article className="prose">
      <h1>Confidentialité</h1>
      <p className="muted">
        DechetsMasters est un projet pédagogique (ISEN, M2) : il n'est pas exploité commercialement. Voici, simplement,
        ce que l'application fait de tes données.
      </p>

      <h2>Ce que nous enregistrons</h2>
      <ul>
        <li><strong>Ton compte</strong> : email, pseudo, date de création et date de ton consentement. Ton mot de passe n'est jamais stocké : seule une empreinte chiffrée (hachage) l'est.</li>
        <li><strong>Tes scans</strong> : le nom de la classe proposée par l'IA, son score de confiance, la carte retenue et la date.</li>
        <li><strong>Ta collection</strong> : les cartes que tu possèdes et leur nombre.</li>
      </ul>

      <h2>Ce que nous ne gardons pas</h2>
      <ul>
        <li><strong>Tes photos</strong> : elles sont envoyées pour analyse, puis supprimées. Elles ne sont ni enregistrées sur le serveur, ni dans la base de données.</li>
        <li><strong>Ta position</strong> : l'application ne demande ni n'utilise la géolocalisation.</li>
      </ul>

      <h2>Consentement</h2>
      <p>
        Nous te demandons ton accord à la création du compte, et avant chaque envoi de photo à l'analyse. Sans accord, aucune photo n'est envoyée.
      </p>

      <h2>Stockage dans ton navigateur</h2>
      <p>
        Pour te garder connecté, l'application garde un jeton de session dans le stockage local de ton navigateur. Il est effacé quand tu te déconnectes. Aucun cookie publicitaire, aucun outil de mesure d'audience et aucun service externe (polices, scripts) n'est utilisé.
      </p>

      <h2>Tes droits</h2>
      <ul>
        <li><strong>Effacement</strong> : depuis ton <Link to="/profil">profil</Link>, « Supprimer mon compte » efface ton compte, tes scans et ta collection, immédiatement et définitivement.</li>
        <li><strong>Accès et rectification</strong> : les informations enregistrées sont celles affichées sur ton profil ; pour toute autre demande, contacte l'équipe du projet.</li>
      </ul>

      <h2>Durée de conservation</h2>
      <p>Tes données sont conservées tant que ton compte existe, puis supprimées avec lui.</p>

      <h2>Qui est responsable ?</h2>
      <p>L'équipe du projet DechetsMasters : Maël Tournus, Vanille Le Ven, Armand Beharel et Elina Maugis.</p>
    </article>
  )
}
