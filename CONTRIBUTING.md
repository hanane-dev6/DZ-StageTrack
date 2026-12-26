# Guide de contribution - DZ-StageTrack

Ce document fixe les règles de travail du groupe sur GitHub. Il sert aussi de preuve
de la répartition du travail et de la revue de code.

## 1. Répartition des modules

| Membre | Module | Responsabilités |
|---|---|---|
| Tinhinane | Auth et profils | JWT, RBAC, CV, import des spécialités, tests sécurité |
| Hanane | Offres et candidatures | Offres, établissements, bouton Postuler, statuts, espace entreprise |
| Ibtissem | Matching et GitHub | Tags, score, API GitHub et cache, interface des scores, CI |

Tous les membres relisent les Pull Requests des autres et participent aux diagrammes UML,
à la base de données et à la documentation.

## 2. Règles de base

- Personne ne pousse directement sur `main`. Tout passe par une Pull Request.
- Chaque Pull Request est relue et approuvée par au moins un autre membre avant fusion.
- Une branche = une fonctionnalité. Exemples : `feat/auth`, `feat/offers`, `feat/matching`, `fix/cv-validation`.
- Configurez votre identité Git avec le même e-mail que votre compte GitHub :
  ```bash
  git config --global user.name "Votre Nom"
  git config --global user.email "votre-email-github@example.com"
  ```
- Ne commitez jamais `.env`, des mots de passe ou des clés.

## 3. Flux de travail

```bash
git checkout main
git pull
git checkout -b feat/nom-de-la-fonctionnalite
# ... travail ...
git add .
git commit -m "feat(auth): ajouter la connexion JWT"
git push -u origin feat/nom-de-la-fonctionnalite
```

Puis ouvrez une Pull Request sur GitHub vers `main`, remplissez le modèle, et demandez
une relecture à un autre membre.

## 4. Messages de commit

Format : `type(module): description courte à l'impératif`

| Type | Usage |
|---|---|
| `feat` | nouvelle fonctionnalité |
| `fix` | correction de bug |
| `test` | ajout ou modification de tests |
| `docs` | documentation, diagrammes |
| `refactor` | réorganisation sans changement de comportement |
| `chore` | configuration, dépendances, CI |

Exemples : `feat(offers): ajouter la publication d'une offre`, `test(matching): couvrir le cas 3 sur 4`.

## 5. Revue de code

Le relecteur vérifie : le code fait ce que dit la Pull Request, les tests passent, aucun
secret n'est présent, les règles du rapport sont respectées (RBAC, propriété, transitions).
Commentez directement sur le code. Ne fusionnez pas votre propre Pull Request sans relecture.

## 6. Suivi du travail

- Un ticket (issue) par tâche, assigné à la personne qui la réalise.
- Tableau Kanban GitHub Projects : À faire, En cours, En revue, Terminé.
- Un ticket est fermé par la Pull Request qui le résout (`Closes #12` dans la description).

## 7. Documentation par sprint

Chaque membre rédige la partie de `SPRINT_1.md` et `SPRINT_2.md` concernant son module :
objectifs, contributions, obstacles, changements de cap et leçons apprises.
