---
name: github-issue
description: Crée un ticket GitHub structuré (Contexte / Problème / Solution / Impact / Liens), le fait valider, crée l'issue sur le repo du projet courant et l'ajoute au GitHub Project configuré. Utilise ce skill quand l'utilisateur veut "créer un ticket", "ouvrir une issue", "documenter ce bug", "tracker cette dette", ou quand une dette ou un problème mérite d'être tracé.
---

# Ticket GitHub

## Configuration du projet

Lire `.claude/project.json` à la racine du dépôt (`git rev-parse --show-toplevel`), section `github` :

```json
{
  "github": {
    "repo": "owner/repo",
    "project_owner": "owner",
    "project_number": 3,
    "default_column": "Backlog"
  }
}
```

- `repo` absent : le déduire avec `gh repo view --json nameWithOwner -q .nameWithOwner`.
- Section absente : demander une fois le numéro du GitHub Project (ou « aucun ») et la colonne par défaut, puis proposer d'écrire le fichier sans toucher aux autres sections. Sans projet : `"project_number": null`, pour ne plus reposer la question.
- Ne jamais reprendre un repo ou un projet vu dans un autre dépôt.

## Workflow

### 1. Collecter
Titre, contexte, problème, pistes de solution, impact, PRs et tickets liés, labels. Déduire de la session ; sinon poser des questions ciblées.

### 2. Rédiger (en français)

```markdown
## Contexte
<2-3 lignes : d'où vient ce ticket.>

## Problème
<Comportement observé vs attendu, flux affecté.>

> **💡 Pour le PO** - <Seulement si le problème est technique : résumé métier en 1-2 phrases.>

## Solution / pistes de solution
- **Option A** - <description, avantage ou risque>

## Impact
<Modules, flux, utilisateurs, risque en production.>

## Liens externes
- PRs liées : <#NNN - titre>
- Tickets liés : <#NNN - titre>
```

2 à 5 lignes par section. Supprimer les sections vides.

### 3. Vérifier les doublons
`gh issue list --repo <repo> --search "<mots-clés>" --state open`. Doublon probable : le signaler.

### 4. Faire valider
Afficher repo cible, titre et corps. **Attendre une validation explicite.** Si le skill est déclenché de ta propre initiative, l'annoncer d'abord.

### 5. Créer
```bash
gh issue create --repo <repo> --title "<titre>" --body-file <fichier temporaire> [--label "<label>"]
```
Afficher l'URL.

### 6. Ajouter au GitHub Project (si `project_number` est renseigné)

```bash
gh project item-add <project_number> --owner <project_owner> --url <url issue> --format json   # .id = item
gh project view <project_number> --owner <project_owner> --format json                        # .id = projet
gh project field-list <project_number> --owner <project_owner> --format json                  # champ "Status" et ses options
gh project item-edit --id <item> --project-id <projet> --field-id <champ Status> --single-select-option-id <option default_column>
```

Colonne introuvable : lister les colonnes et demander. Erreur de scope : demander à l'utilisateur de lancer `gh auth refresh -s project`.
