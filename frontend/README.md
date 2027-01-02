# DZ-StageTrack – Frontend

## Présentation

DZ-StageTrack est une plateforme de gestion des offres
de stage et des candidatures destinée aux étudiants
et aux entreprises.

## Technologies utilisées

- React
- Vite
- JavaScript
- Tailwind CSS
- React Router DOM
- Lucide React

## Prérequis

- Node.js compatible avec la version de Vite utilisée
- npm
- Git

## Installation

Depuis la racine du projet :

```bash
cd frontend
npm ci
```

## Lancement de l'application

```bash
npm run dev
```

Ouvrir dans le navigateur l'adresse indiquée
dans le terminal, généralement :

http://localhost:5173

## Compilation

```bash
npm run build
```

Les fichiers compilés sont générés dans le dossier dist.

## Fonctionnalités

### Étudiant

- Tableau de bord
- Recherche des offres de stage
- Score de matching
- Vérification de l'admissibilité
- Envoi et suivi des candidatures
- Gestion du CV et du profil

### Entreprise

- Tableau de bord
- Publication et gestion des offres
- Gestion des candidatures reçues
- Consultation des CV
- Modification des statuts
- Gestion du profil entreprise

## Structure du frontend

- src/components : composants réutilisables
- src/pages : pages de l'application
- src/layouts : structures des interfaces
- src/context : gestion des données partagées
- src/assets : ressources graphiques
- src/App.jsx : configuration des routes
- src/main.jsx : point d'entrée

## Gestion des données

La version actuelle utilise React Context et
sessionStorage pour simuler les échanges entre
les espaces étudiant et entreprise.

## État du développement

- Design UI/UX : terminé
- Interfaces React : réalisées
- Tests fonctionnels manuels : effectués
- Compilation : réussie
- Intégration FastAPI : à réaliser
- Authentification réelle : à intégrer

## Contribution

Design UI/UX et développement frontend : Ibtissem.

Projet académique de génie logiciel – 1CS.
