# DATASHEET FOR DATASET — Pipeline Médical Médaillon & RAG Hybride (Brief 8)

> 📌 **Document vivant (à compléter du Jour 1 jusqu'au rendu final)**  
> Conformément aux attendus **C2 (Niveau 2)** et **C3 (Niveau 3 — niveau jury)** ainsi qu'au **Règlement Européen sur l'IA (EU AI Act)**, ce document trace l'ensemble du cycle de vie de vos données : de l'audit initial Bronze jusqu'à la couche Gold PostgreSQL + `pgvector`.

---

## 1. Identification & Contexte Métier (Jour 1 — Cadrage C1)
- **Auteur(s)** : *(À compléter)*
- **Date de création / Dernière mise à jour** : *(À compléter)*
- **Finalité métier** : Préparation multi-sources (3 laboratoires européens + 3 protocoles médicaux SOP) pour un futur modèle ML de pré-triage (`alerte_clinique`) et un assistant RAG Hybride d'aide au pré-diagnostic.
- **Classification réglementaire** :
  - **RGPD** : Données de santé = données sensibles (**Article 9 RGPD**).
  - **EU AI Act** : Système d'aide au pré-diagnostic médical = **IA à Haut Risque** (supervision humaine obligatoire, non-substitution au médecin).

---

## 2. Inventaire & Audit de la Couche BRONZE (Jour 1)
> *À remplir dès l'ouverture des 3 CSV bruts et du fichier texte des protocoles.*

| Source Bronze | Format | Nb lignes / taille | Problèmes identifiés (unités, NULL, outliers, doublons, PII) |
| :--- | :--- | :--- | :--- |
| `data/bronze/files/analyses_france.csv` | CSV | 243 lignes × 12 col. | Taille surtout en cm (15 valeurs en m), 26 tensions en cmHg, 17 âges impossibles, glycémies (999, 165, -0.8) et hémoglobines (84, 0, -3.5) aberrantes, NULL sur genre/glycémie/tension/hémoglobine, 3 doublons exacts, PII (nom, prénom, nationalité) |
| `data/bronze/files/analyses_allemagne.csv` | CSV | 243 lignes × 12 col. | Taille en mm, poids surtout en g (216 valeurs), 13 âges impossibles, glycémies et hémoglobines aberrantes, NULL sur genre/glycémie/tension/hémoglobine, 3 doublons exacts, PII |
| `data/bronze/files/analyses_royaume_uni.csv` | CSV | 243 lignes × 12 col. | Taille surtout en m (210 valeurs), 23 poids en g, 9 âges impossibles, glycémies et hémoglobines aberrantes, NULL sur genre/glycémie/tension/hémoglobine, 3 doublons exacts, PII |
| `data/bronze/protocoles_medicaux_bruts.txt` | TXT → 3 MD | 10 897 caractères, 3 protocoles × 3 articles | Texte non structuré (pas de titres Markdown ni de métadonnées), 3 SOPs mélangés dans un seul fichier |

- **Distribution initiale de la variable cible `alerte_clinique`** : 569 lignes à `0` et 160 à `1`, soit 21,9 % de classe minoritaire. Le modèle risque d'ignorer les alertes, d'où le besoin futur de SMOTE.
- **Prompt utilisé pour convertir le `.txt` en 3 SOPs Markdown Bronze** : j'ai utilisé les 3 prompts fournis dans `PROMPTS_CONVERSION_SOP.md` (un par SOP) avec le LLM local Ollama `qwen2.5:7b`. J'ai ensuite relu les 3 fichiers générés pour vérifier le frontmatter YAML, la structure `#` / `## Article X` et qu'aucun seuil médical n'avait été modifié.

---

## 3. Journal des Transformations SILVER (Nettoyage, Imputation, RGPD & Fairness)
> *À remplir au fil du notebook `01_bronze_to_silver.ipynb`.*

### 3.1 Règles Qualité appliquées (d'après `SOP-MED-03`)
- **Doublons exacts supprimés** : 9 (729 → 720 lignes, 3 par fichier CSV).
- **Conversions d'unités effectuées** :
  - Taille (`mm` / `m` → `cm`) : 453 valeurs converties (230 mm → cm, 223 m → cm)
  - Poids (`g` → `kg`) : 236 valeurs converties
  - Tension (`cmHg` → `mmHg`) : 26 valeurs converties
  - Glycémie (`mg/dL` éventuels → `g/L`) : 3 valeurs converties, 19 invalidées
- **Valeurs physiologiquement impossibles invalidées en `NaN`** : âge 39, taille 23, poids 18, glycémie 19, tension 15, hémoglobine 13 (soit 127 valeurs au total).
- **Détection multivariée (`IsolationForest`)** : 22 anomalies multivariées flaguées sur 720 lignes (`contamination = 0.03`, sur glycémie, tension, hémoglobine et IMC). On les flagge dans `anomalie_multivariee` sans les supprimer, car un profil atypique peut être un vrai cas clinique critique (diabète sévère, anémie profonde) que le modèle doit justement apprendre à reconnaître.
- **Stratégie d'imputation (`KNNImputer` / `IterativeImputer` + `genre`)** : `KNNImputer(n_neighbors=5)` après standardisation, appliqué sur les 6 variables numériques : 210 valeurs imputées (4,9 % des valeurs numériques). Il estime chaque valeur manquante à partir des 5 patients les plus proches sur l'ensemble des autres variables, contrairement à une moyenne globale qui ignore le profil du patient (âge, poids, taille, bilan biologique). Pour `genre`, 46 valeurs manquantes sur 49 ont été récupérées sur les autres visites du même patient, les 3 restantes (1 patient) sont encodées `INCONNU`, sans jamais inventer H ou F.

### 3.2 Conformité RGPD, Éthique & Audit de Biais (`C2 Niv 2`)
- **Pseudonymisation** : `patient_hash` est calculé avec SHA-256 sur `nom + prenom + nationalite` et un sel secret, et conservé sur 16 caractères. Il identifie 240 patients de façon non réversible. Les colonnes `nom` et `prenom` sont supprimées juste après le hachage, donc elles n'existent ni en Silver ni en Gold.
- **Traitement éthique de `nationalite`** : elle est **exclue** des features ML et de la Vue IA, car aucun seuil clinique des SOPs (glycémie, tension, IMC, hémoglobine) ne dépend de la nationalité (SOP-MED-02, Art. 2). Elle est cantonnée à `dim_laboratoires` pour l'audit qualité technique. L'audit montre un taux d'alerte de 26,7 % en Allemagne, 20,8 % au Royaume-Uni et 17,9 % en France (ratio min/max de 0,67) : cet écart justifie de la surveiller, et surtout de ne jamais l'utiliser comme variable de décision.
- **Résultats de l'audit Fairness (`Fairlearn`)** :
  - Taux d'alerte clinique de 19,3 % pour les femmes (`F`) et 24,4 % pour les hommes (`H`), soit un **Disparate Impact Ratio (DIR) de 0,79**. Il est juste en dessous du seuil de 0,80 de la règle des 80 % (plage `[0.80 ; 1.25]`) : on le signale comme alerte légère. Les seuils d'hémoglobine dépendent du sexe (SOP-MED-02), donc une partie de cet écart peut être cliniquement légitime, mais il doit être suivi.
  - Impact de **SMOTE** sur le Recall de la classe minoritaire (`alerte_clinique = 1`) : le Recall passe de 0,36 (baseline) à 0,60 et le F1 de 0,45 à 0,49. Un Faux Négatif est critique en médecine, car c'est un patient à risque que l'on ne détecte pas, donc le gain de Recall prime sur la précision.

### 3.3 Découpage des SOPs en Silver
- 18 chunks générés dans `data/silver/sops_chunks.json` (6 par SOP), avec `chunk_size = 800` et `chunk_overlap = 120`. Le découpage suit d'abord la structure Markdown (`# Titre` puis `## Article X`), puis un second découpage par caractères avec recouvrement coupe les articles trop longs. Métadonnées conservées : `sop_id`, `titre`, `version`, `date_effet`, `categorie`, `chunk_index`, `article_titre`. Aucun embedding n'est calculé à ce stade (il le sera en Gold).
- **Tables Silver (Parquet)** : `dim_patients` (240 lignes), `dim_laboratoires` (3 lignes) et `fact_analyses` (720 lignes). Aucune colonne `nom`, `prenom` ni `nationalite` dans les patients et les faits : la nationalité n'apparaît que comme `pays_origine` dans `dim_laboratoires`, pour l'audit qualité.

---

## 4. Architecture & Justification de la Couche GOLD (Rendu Final — `C3 Niv 3`)
> *À remplir au fil du notebook `02_silver_to_gold_bdd.ipynb`.*

- **Justification du choix de stockage (`PostgreSQL + pgvector` + index HNSW)** : une seule base gère les données tabulaires et les vecteurs. Les écritures sont atomiques (ACID : tout le schéma en étoile est validé par un seul `commit`), la requête hybride SQL + similarité se fait en une seule requête, et le pré-filtrage `WHERE statut = 'VALIDE'` s'applique directement dans la base. Avec des fichiers plats, il faudrait recoder les jointures et les droits d'accès. Avec une base vectorielle séparée, on dupliquerait les données médicales sensibles dans un second système à sécuriser. L'index HNSW (`vector_cosine_ops`, `m = 16`, `ef_construction = 64`) accélère la recherche par similarité cosinus, ce qui compte quand le volume de protocoles augmentera.
- **Schéma en Étoile retenu** :
  - `dim_patients` : 240 lignes
  - `dim_laboratoires` : 3 lignes
  - `fact_analyses` : 720 lignes
  - `med_sop_documents` & `med_sop_chunks` : 4 documents (3 `VALIDE` + `SOP-MED-OLD-2019` en `ARCHIVE`) et 19 vecteurs de 384 dimensions
- **Rôle de la Vue SQL `vw_ia_bilan_patient`** : elle masque les jointures entre `fact_analyses` et `dim_patients`, et sert de pare-feu RGPD. Elle n'expose que `patient_hash` et 12 colonnes cliniques : aucune colonne `nom`, `prenom`, `nationalite` ni `pays_origine`. En Gold, `nom` et `prenom` n'existent dans aucune table, et la nationalité n'existe que sous la forme `pays_origine` dans `dim_laboratoires`, hors de la vue. Le modèle ML et le RAG ne lisent que cette vue, donc l'absence de données personnelles est garantie par construction.
- **Preuve du pré-filtrage** : sur la question « Quel est le seuil d'anémie pour une femme ? », la recherche vectorielle pure renvoie en premier la SOP archivée de 2019 (similarité 0,65, seuil obsolète de 10,0 g/dL). Avec `WHERE statut = 'VALIDE'`, elle renvoie `SOP-MED-02, Article 1` (seuil de 12,0 g/dL pour F).
- **Limites connues & Recommandations avant mise en production** : les données sont synthétiques et le mini-test SMOTE a pu mettre des visites d'un même patient à la fois en entraînement et en test, ce qui peut gonfler un peu les métriques. Le DIR de 0,79 sur le genre est juste sous le seuil de 0,80 et doit être surveillé. Une supervision médicale humaine reste obligatoire (EU AI Act, système à haut risque). Il faudra aussi sortir le sel de hachage du code (variable d'environnement ou coffre de secrets), mettre en place un suivi du drift (Module 6), et gérer les droits d'accès PostgreSQL pour que l'IA n'ait accès qu'à la vue.
