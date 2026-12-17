---
name: pr
description: Crée une Pull Request vers la branche d'intégration - vérifie la branche, lance les tests du projet, génère une description en français (Problème / Solution / Implémentation / Recette / Patch note) et ouvre la PR via gh. Utilise ce skill quand l'utilisateur veut "ouvrir une PR", "créer une pull request", "soumettre pour review", "pousser ma branche".
---

# Pull Request

## Configuration du projet

Lire `.claude/project.json` à la racine du dépôt (`git rev-parse --show-toplevel`), section `git` :

```json
{ "git": { "base_branch": "develop", "prod_branch": "main" } }
```

Si le fichier ou la section manque :
1. `prod_branch` = branche par défaut du remote (`git remote show origin | grep 'HEAD branch'`) ;
2. `base_branch` = `develop` si `git ls-remote --heads origin develop` la trouve, sinon `prod_branch` ;
3. annoncer les valeurs déduites et proposer de les écrire dans le fichier, sans toucher aux autres sections.

Dans la suite, `<base>` et `<prod>` désignent ces deux valeurs. Si elles sont identiques, le projet a un workflow à une seule branche protégée.

## Workflow

1. **Branche** : `git branch --show-current` et `git status --short`. Sur `<base>` ou `<prod>`, refuser et proposer une branche dédiée (voir `cdebray-git:git-flow`). Nom hors convention : avertir sans bloquer.
2. **Commits** : `git fetch origin`, puis `git log origin/<base>..HEAD --pretty=format:"%s"`. Vide : le signaler et s'arrêter. Hors Conventional Commits : avertir.
3. **Vérifications** : lancer les tests et le lint tels que le projet les définit (`CLAUDE.md`, `Makefile`, `package.json`...). En échec : ne pas ouvrir la PR. Aucune commande trouvée : le dire.
4. **Pousser** : `git push -u origin <branche courante>`.
5. **Analyser** : `git diff origin/<base>...HEAD --stat` et `git log origin/<base>..HEAD --pretty=format:"%s%n%b"`.
6. **Rédiger** avec le template ci-dessous et le faire valider.
7. **Créer** : écrire la description dans un fichier temporaire (`mktemp`), puis

```bash
gh pr create --base <base> --title "<type>(<scope>): <description en anglais>" --body-file <fichier>
```

Afficher l'URL.

## Template (en français)

```markdown
### Problème
<Problème métier ou technique résolu, et pourquoi.>

### Solution
<Approche choisie, et pourquoi celle-ci.>

### Implémentation
<Fichiers modifiés, nouvelles abstractions, migrations.>

### Reproduction en local
<Étapes numérotées : commandes, données, configuration, endpoints évoqués dans la session. Rien à dire : supprimer la section.>

### Recette
- [ ] <Étape de test manuelle>

### 🔗 Liens
- Tickets liés : <#NNN depuis le nom de branche ou la conversation - supprimer la section si aucun, ne pas inventer>

### Patch note
- <Une phrase courte par ajout, modification ou suppression>
```
