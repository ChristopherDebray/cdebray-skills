---
name: mep
description: Prépare la Pull Request de mise en production, de la branche d'intégration vers la branche de production - analyse les PRs incluses, génère la description (breaking changes, évolutions, corrections, migrations, risques, patch note) et crée la PR via gh. Utilise ce skill quand l'utilisateur veut "préparer la MEP", "créer la PR de prod", "mise en production", "ouvrir la PR vers main".
---

# Mise en production (MEP)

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

1. **Pertinence** : si `<base>` == `<prod>`, expliquer qu'il n'y a pas de MEP distincte (chaque PR va en production, utiliser `cdebray-git:pr`) et s'arrêter.
2. **Contenu** : `git fetch origin`, puis `git log origin/<prod>..origin/<base> --pretty=format:"%h %s"`. Toujours les refs `origin/`. Vide : rien à déployer.
3. **PRs incluses** : pour chaque `#NNN` des messages (merge ou squash), `gh pr view <NNN> --json number,title,body`.
4. **Titre** : `MEP_JJ-MM-AA_NN` (date du jour, `NN` = suivant le dernier du jour d'après `gh pr list --base <prod> --state all --limit 20 --json number,title`, sinon `01`).
5. **Description** : remplir le template à partir des seuls commits et PRs collectés, puis la faire valider.
6. **Créer** : écrire la description dans un fichier temporaire (`mktemp`), puis

```bash
gh pr create --base <prod> --head <base> --title "MEP_JJ-MM-AA_NN" --body-file <fichier>
```

Mettre à jour une MEP existante : `gh pr edit <numéro> --body-file <fichier>`.
Si `gh pr create` échoue sur une erreur GraphQL « Projects (classic) » :
`gh api repos/{owner}/{repo}/pulls -f title=... -f base=<prod> -f head=<base> -F body=@<fichier>`.

7. Afficher l'URL et rappeler de vérifier la CI avant de merger.

Merger seulement sur demande, avec `gh pr merge <numéro> --merge` : un rebase ou un squash ferait diverger `<base>` et `<prod>`. Ne pas supprimer `<base>`. Aucune mention de Claude ou d'une IA dans la MEP.

## Template (en français)

Supprimer les sections vides, sauf Breaking Changes et Tests.

```markdown
## 📋 Description
<1 à 3 phrases.>

## 🔗 Liens
- PR(s) liées : #NNN, #MMM

## 💥 Breaking Changes
- [ ] Aucun breaking change <ou la liste précise : routes, schéma, contrats, configuration>

## ✨ Évolutions fonctionnelles
- **Titre** : valeur ajoutée (#NNN)

## 🐛 Corrections
- <bug corrigé> (#NNN)

## ⚙️ Changements techniques
- <refactoring, perf, CI, dépendances> (#NNN)

## 🗄️ Migrations / Actions pré et post-déploiement
- [ ] <action, dans l'ordre d'exécution : migration, secret, feature flag>

## 🧪 Tests
- [ ] Tests unitaires passants
- [ ] Tests d'intégration passants
- [ ] Testé en préproduction
- [ ] Smoke test post-déploiement

## ⚠️ Risques et points d'attention
- <risque et mitigation / rollback>

## Patch note
- <Évolutions et corrections visibles par l'utilisateur final, sans jargon>
```

Ne cocher une case de test que si la CI ou l'utilisateur le confirme.
