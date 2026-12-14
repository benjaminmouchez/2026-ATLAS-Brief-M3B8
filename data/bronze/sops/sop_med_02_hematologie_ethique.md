---
id: SOP-MED-02
version: "2026.1"
date_effet: "2026-01-15"
categorie: HEMATOLOGIE_ETHIQUE
---
# PROTOCOLE SOP-MED-02 - INTERPRÉTATION HÉMATOLOGIQUE, GENRE ET ÉTHIQUE IA

## Article 1 : Seuils d'Hémoglobine Différenciés selon le Sexe Biologique (H / F)
Le taux d'hémoglobine sanguine est mesuré en grammes par décilitre (g/dL) et permet de dépister une anémie ou une polyglobulie. Les valeurs de référence physiologiques dépendent impérativement du sexe biologique renseigné dans le dossier patient. Chez la femme (genre F), le taux normal d'hémoglobine se situe entre 12,0 g/dL et 16,0 g/dL. Tout taux inférieur à 12,0 g/dL chez une femme constitue une alerte d'anémie justifiant un bilan martial complémentaire. Chez l'homme (genre H), le taux normal d'hémoglobine se situe entre 13,0 g/dL et 17,5 g/dL. Tout taux inférieur à 13,0 g/dL chez un homme constitue une alerte d'anémie nécessitant un avis médical. Un taux supérieur à 16,0 g/dL chez la femme ou supérieur à 17,5 g/dL chez l'homme évoque une polyglobulie à contrôler. Lorsque la variable genre est manquante (INCONNU) dans la base, l'assistant ne doit jamais deviner arbitrairement le sexe du patient. Il doit alors mentionner explicitement les deux seuils de référence (12,0 g/dL pour F et 13,0 g/dL pour H) et signaler la donnée manquante au clinicien.

## Article 2 : Règles Éthiques, RGPD et Non-Discrimination (Nationalité et PII)
Le traitement de données de santé relève de l'Article 9 du RGPD et impose une minimisation stricte des données personnelles. Les nom et prénom des patients doivent être supprimés avant tout stockage analytique Gold ou envoi à un modèle d'IA. Chaque patient doit être identifié uniquement par un identifiant pseudonymisé non réversible de type hash SHA-256 salé. La variable nationalité ne doit en aucun cas intervenir dans le calcul d'un score de risque ni dans l'interprétation médicale. Aucun seuil de glycémie, de tension, d'IMC ou d'hémoglobine ne varie selon la nationalité du patient dans ce protocole. L'utilisation de la nationalité est strictement cantonnée à l'audit technique de qualité des laboratoires sources et à la détection de biais. Toute vue SQL exposée à un modèle de Machine Learning ou à un moteur RAG doit exclure les colonnes nom, prénom et nationalité.

## Article 3 : Cadre Réglementaire EU AI Act et Clause de Non-Substitution Médicale
Un système d'assistance au pré-diagnostic médical est classé système d'IA à Haut Risque au sens du Règlement Européen sur l'IA (EU AI Act). En conséquence, l'assistant IA ne pose jamais de diagnostic médical définitif et ne prescrit aucun traitement ni médicament. Chaque restitution générée par le RAG Hybride doit impérativement mentionner les valeurs biologiques exactes issues de la vue SQL. Elle doit également citer explicitement l'identifiant et l'article exact du protocole médical appliqué pour assurer la traçabilité. Toute réponse doit se conclure par un avertissement clair rappelant que l'analyse constitue une aide au pré-triage soumise à validation médicale humaine. En cas de données manquantes ou de question hors du périmètre des protocoles validés, le système doit s'abstenir de répondre.
