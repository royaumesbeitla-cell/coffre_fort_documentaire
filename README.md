# Coffre-Fort Documentaire

Une solution complète de gestion documentaire sécurisée, conteneurisée et enrichie par l'IA.

## Architecture

```mermaid
graph TD
    Client[Client Web / Mobile] -->|HTTP/REST| Frontend[Frontend React]
    Frontend -->|API Calls| Backend[Backend FastAPI]
    
    subgraph "Docker Network (Privé)"
        Backend -->|Auth & Docs| Mayan[Mayan EDMS]
        Backend -->|Analyse Texte| AI[Service IA Local]
        
        Mayan -->|Stockage| DB[(PostgreSQL)]
        Mayan -->|Broker| Redis[(Redis)]
    end
```

## Fonctionnalités
- **Gestion Documentaire** : Basée sur Mayan EDMS (puissant, open-source).
- **IA Locale** : Résumé automatique et extraction de mots-clés (sans fuite de données).
- **Interface Moderne** : UI React/TailwindCSS responsive et esthétique.
- **Sécurité** : Données 100% locales, conteneurisation stricte.

## Installation

### Pré-requis
- Docker
- Docker Compose

### Démarrage Rapide
Le projet est conçu pour être lancé en une seule commande.

1.  Clonez ce dépôt (ou téléchargez les fichiers).
2.  Lancez l'environnement :
    ```bash
    docker-compose up -d --build
    ```
3.  Attendez quelques minutes que Mayan EDMS s'initialise (la première fois peut être longue).

## Utilisation

### Accès
- **Frontend** : [http://localhost:3000](http://localhost:3000)
- **Mayan EDMS** (Admin Panel) : [http://localhost:8080](http://localhost:8080)
- **Backend API** (Docs) : [http://localhost:8000/docs](http://localhost:8000/docs)

### Identifiants par défaut
- **Utilisateur** : `admin`
- **Mot de passe** : `admin` (pour le Frontend)
- **Mayan Admin** : `admin` / `adminpass` (configuré dans `.env`)

### Scénario de Test
1.  Connectez-vous au Frontend avec `admin` / `admin`.
2.  Cliquez sur "Upload Document" et sélectionnez un fichier PDF ou Texte.
3.  Le document sera envoyé à Mayan EDMS et analysé par l'IA.
4.  Une fois l'upload terminé, le document apparaîtra dans la liste avec son résumé et ses mots-clés.

## Structure des Dossiers
- `/backend` : API Gateway et logique métier.
- `/frontend` : Interface utilisateur React.
- `/ai-service` : Micro-service d'intelligence artificielle.
- `docker-compose.yml` : Orchestration des services.
