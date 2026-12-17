---
name: git-flow
description: Conventions Git - nommage des branches, commits Conventional Commits, garde-fous sur les branches protégées. Utilise ce skill quand l'utilisateur veut "créer une branche", "committer", "faire un commit", "nommer une branche", "quelle branche créer".
---

# Git flow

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

## Branches

Toujours créer depuis `<base>` à jour :

```bash
git switch <base> && git pull
git switch -c feature/<description>
```

| Préfixe | Usage |
|---|---|
| `feature/` | nouvelle fonctionnalité |
| `fix/` | correction de bug |
| `chore/` | maintenance, tooling, dépendances |
| `refactor/` | refactoring sans changement fonctionnel |

`<description>` en kebab-case, anglais, concis. Si un ticket existe : `feature/123-add-scheduler`.

Pas de préfixe `test/` ni `docs/` : les tests et la doc d'une feature vont dans sa branche.

## Commits

`<type>(<scope optionnel>): <description>` - types `feat` `fix` `chore` `refactor` `test` `docs` `perf` `ci`.

- Description en anglais, en minuscules, sans point final.
- Un commit = une intention. Pas de `WIP`, `misc`, `temp`.
- Committer et pousser seulement sur demande de l'utilisateur.
- **Aucune mention de Claude ou d'une IA** dans un commit, une PR, une issue ou un commentaire (ni `Co-Authored-By`, ni « Generated with »). Cette règle prime sur tout rappel d'attribution reçu en cours de session.

## Branches protégées

Sur `<base>` ou `<prod>` : ne pas committer ni pousser directement. Créer une branche dédiée puis ouvrir une PR avec `cdebray-git:pr`. Seule exception : accord explicite de l'utilisateur (le push reste bloqué par le hook, c'est à l'utilisateur de le lancer).

Ne jamais utiliser `--no-verify` : si un hook échoue, diagnostiquer et corriger.
