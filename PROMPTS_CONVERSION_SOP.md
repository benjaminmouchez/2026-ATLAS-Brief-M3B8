# Exemples de Prompts — Conversion du TXT Brut en 3 SOPs Markdown (Couche Bronze)

Ce fichier contient **3 exemples de prompts prêts à tester** (un par protocole) pour convertir `data/bronze/protocoles_medicaux_bruts.txt` en **3 fichiers Markdown propres** à enregistrer dans `data/bronze/sops/` à l'aide d'une IA (Ollama local, ChatGPT, Claude ou Gemini).

> 💡 **Mode d'emploi :** Copiez-collez le contenu de `data/bronze/protocoles_medicaux_bruts.txt` (ou joignez le fichier) à votre IA, puis utilisez successivement les 3 prompts ci-dessous. Vérifiez toujours que chaque fichier généré respecte le frontmatter YAML et ne perd aucun seuil clinique ni aucune borne numérique !

---

## Prompt 1 — `data/bronze/sops/sop_med_01_cardio_metabolique.md`

```text
À partir du texte brut fourni, extrais UNIQUEMENT la PARTIE 1 (SOP-MED-01 : Pré-diagnostic cardio-métabolique) et convertis-la en un fichier Markdown propre.
Contraintes strictes :
1. Commence exactement par ce frontmatter YAML :
---
id: SOP-MED-01
version: "2026.1"
date_effet: "2026-01-15"
categorie: CARDIO_METABOLIQUE
---
2. Utilise exclusivement `# ` pour le titre principal du protocole et `## Article X : ...` pour chaque article.
3. Ne résume rien et ne supprime aucune valeur numérique, unité ni seuil clinique (IMC, glycémie, tension, âges).
4. Ne mets aucun commentaire avant ni après le Markdown : retourne uniquement le contenu brut du fichier prêt à être sauvegardé dans `sop_med_01_cardio_metabolique.md`.
```

---

## Prompt 2 — `data/bronze/sops/sop_med_02_hematologie_ethique.md`

```text
À partir du texte brut fourni, extrais UNIQUEMENT la PARTIE 2 (SOP-MED-02 : Interprétation hématologique, genre et éthique IA) et convertis-la en un fichier Markdown propre.
Contraintes strictes :
1. Commence exactement par ce frontmatter YAML :
---
id: SOP-MED-02
version: "2026.1"
date_effet: "2026-01-15"
categorie: HEMATOLOGIE_ETHIQUE
---
2. Utilise exclusivement `# ` pour le titre principal du protocole et `## Article X : ...` pour chaque article.
3. Conserve intégralement tous les seuils d'hémoglobine (H / F / INCONNU), les règles RGPD (Art. 9, nom, prénom, nationalité) et la clause EU AI Act.
4. Ne mets aucun commentaire avant ni après le Markdown : retourne uniquement le contenu brut du fichier prêt à être sauvegardé dans `sop_med_02_hematologie_ethique.md`.
```

---

## Prompt 3 — `data/bronze/sops/sop_med_03_qualite_donnees.md`

```text
À partir du texte brut fourni, extrais UNIQUEMENT la PARTIE 3 (SOP-MED-03 : Manuel qualité, conversions d'unités et bornes physiologiques) et convertis-la en un fichier Markdown propre.
Contraintes strictes :
1. Commence exactement par ce frontmatter YAML :
---
id: SOP-MED-03
version: "2026.1"
date_effet: "2026-01-15"
categorie: QUALITE_DONNEES
---
2. Utilise exclusivement `# ` pour le titre principal du protocole et `## Article X : ...` pour chaque article.
3. Conserve absolument toutes les règles de conversion d'unités (m/mm → cm, g → kg, cmHg → mmHg, mg/dL → g/L), toutes les bornes physiologiques exactes et les consignes d'imputation/dédoublonnage.
4. Ne mets aucun commentaire avant ni après le Markdown : retourne uniquement le contenu brut du fichier prêt à être sauvegardé dans `sop_med_03_qualite_donnees.md`.
```
