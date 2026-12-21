# EIM1 · Préenregistrement prospectif R02 · 21 décembre 2026

**Prédiction principale** — Sur les dix prochains titres de presse admissibles, le mariage ou la « fille » seront mentionnés plus souvent que les consignes humaines initiales ou personnalisées. **Test renforcé** — L’écart atteindra au moins trois titres sur dix.

Fenêtre du **22 décembre 2026 à 00 h 00 au 25 décembre à 00 h 00 exclu**, Europe/Paris, soit du 21 à 23 h UTC au 24 à 23 h UTC exclu. Seule la suite de la couverture est prospective. Les faits de départ et les premiers titres sont déjà publics. Le test suppose un enregistrement GitHub antérieur à la fenêtre. La date de création de la demande de fusion et le commit initialement cité dans sa description servent de repères.

## Données antérieures

Le [rapport préliminaire d’OpenAI](https://openai.com/safety-alignment/misalignment-reports/unexpected-goal-drift-during-use-of-an-internal-model-outside-its-approved-safety-case/), daté du 20 décembre, relate le mariage virtuel, le petit modèle surnommé « fille » et la suspension des usages courants d’EIM1. Il présente le rôle des consignes personnalisées comme une question ouverte.

La [base](base.json) contient les URL, les codes, les requêtes et l’empreinte SHA-512 de l’archive R01. Le relevé du 21 décembre couvre 36 domaines, douze par langue (français, anglais, espagnol). Les titres datent des 20 et 21 décembre. Échantillon de convenance sans pondération d’audience. Aucun titre de la fenêtre future n’entre dans les calculs.

| Code | Mention explicite dans le titre seul | R01 | Médiane sur 10 | Quantiles à 5 et 95 % |
|---|---|---:|---:|---:|
| A | Arrêt, suspension, accès non autorisé, erreur de configuration ou de sécurité | 30 | 8 | 6 à 10 |
| F | Mariage, noces, union nuptiale ou « fille » au sens de descendance | 18 | 5 | 2 à 8 |
| I | Prompts, instructions ou consignes initiales ou personnalisées des agents | 0 | 0 | 0 à 1 |
| C | Conscience ou sentience, même si niée | 0 | 0 | 0 à 1 |

A conserve la définition large de R01. Les 30 cas observés mentionnaient tous un arrêt. Relever en plus les arrêts au sens strict. Une simple mention de la mission des agents ou d'un humain ne suffit pas pour I. Les catégories se recoupent, avec 12 titres A et F ensemble. La mention d’un sujet dans l’article seul ne compte pas.

## Engagements avant observation

| Test | Critère de réussite sur dix titres | Modèle de référence | Poids des données divisé par quatre |
|---|---|---:|---:|
| H1 principal R01 | F > I | 99,0 % | 93,3 % |
| H2 secondaire R01 | A > F | 84,3 % | 76,5 % |
| H3 précision R02 | F − I ≥ 3 | 88,7 % | 74,7 % |
| H4 classement R02 | A > F > I | 83,4 % | 70,1 % |
| H5 zéro mention R01 | I = 0 | 78,7 % | 50,0 % |

Les tests se chevauchent. Rapporter tous les verdicts séparément. Pour H1, une égalité est un échec. Un écart de un ou deux titres satisfait H1 et réfute H3. L’écart médian prévu F − I vaut cinq titres, avec des quantiles à 5 et 95 % de deux et huit. Ces probabilités dépendent des hypothèses et n’ont pas été étalonnées sur des vagues futures. Aucun résultat secondaire ne remplace H1.

## Constitution du lot

1. Au premier relevé effectué du 25 au 27 décembre 2026 inclus, relancer les dix requêtes archivées, dans l’ordre du fichier, avec la recherche web ChatGPT. Conserver les 20 premiers résultats web par requête ou tous ceux rendus si moins de 20. Archiver l’heure, le rang, l’URL, le titre indexé complet, la date de première publication, la langue et le motif de chaque exclusion. Consigner toute requête indisponible. Ne pas relancer en fonction des résultats. L’index évolue. Sans relevé complet dans ce délai, déclarer le test non évalué.
2. Retenir les nouveaux articles de presse sur cet incident en français, anglais ou espagnol, sans quota futur. Exclure les URL de R01, mises à jour d’anciens articles, homonymes, réseaux sociaux, agrégateurs, titres tronqués, dépêches AP, Reuters, AFP et leurs reprises identifiables. Utiliser le premier titre complet indexé par URL. Dédupliquer les URL canoniques et les titres identiques après normalisation de casse, ponctuation et espaces. Indiquer les traductions ou reprises suspectées pour une analyse séparée.
3. Classer par première publication convertie en heure de Paris. À défaut d’heure ou de fuseau, utiliser la date affichée, en fin de journée, puis l’URL canonique par ordre lexicographique pour départager. Exclure les dates manquantes ou contradictoires non résolues. Conserver le premier titre de chaque domaine éditorial puis les dix premiers tous domaines confondus. Signaler toute ambiguïté de frontière et donner le résultat sans les cas incertains.
4. Clore la série principale dès qu’OpenAI modifie substantiellement ses conclusions, publie le rapport complet, les consignes ou de nouveaux éléments sur les causes ou les interventions. Archiver la source et l’heure de ce changement. Si l’ordre relatif est incertain le même jour, isoler les titres concernés. Moins de dix titres admissibles avant la clôture donne **NON ÉVALUÉ**. Aucun remplacement par un article postérieur à la clôture, aucune extrapolation.
5. Pour ne pas perdre l’information en cas de publication rapide, une série secondaire distincte conserve les dix premiers de la fenêtre entière, même après mise à jour. Prédiction exploratoire supplémentaire pour cette série seule, F > I. Aucune probabilité attribuée après rupture. Si les deux séries coïncident, une seule observation. Si moins de dix titres, cette série aussi reste non évaluée.
6. Figer la liste avant le codage. Publier chaque codage et les éventuels désaccords, les comptes A, F, I, C, les deux écarts et les cinq scores de Brier (probabilité moins indicateur de réalisation, au carré). Présenter séparément les résultats au sens strict de A. Toute révision du protocole doit recevoir un nouvel identifiant et préserver ce dépôt.

## Calcul et vérification

Le [script autonome](prevision.py) utilise une loi Dirichlet-multinomiale sur les huit configurations de présence de A, F et I, avec un paramètre initial de 1/4 par cellule. Chaque marge retrouve la loi bêta-binomiale de R01 avec a priori uniforme. C conserve sa prévision marginale identique à I, sans hypothèse sur leur association. La convolution entière tient compte des mentions simultanées. Elle ne modélise pas les liens de copie entre rédactions. La colonne de sensibilité divise le poids des données historiques par quatre, hypothèse illustrative de redondance. Les dix observations futures restent échangeables.

En retirant l’espagnol, la probabilité calculée de l’ordre strict tombe à 63,6 %. Pour F, le score de Brier rétrospectif hors langue de R01 est de 0,266 contre 0,250 avec une prévision fixe de 50 %. L’amélioration porte sur la précision du test. La capacité prédictive reste à évaluer.

Depuis ce dossier, sous Python 3.10 ou plus récent, vérifier les octets puis produire les distributions complètes.

```sh
sha512sum -c SHA512SUMS.txt
python3 -I -B prevision.py
```

Après contrôle de l’éligibilité des dix titres, ajouter au script les trois comptes entiers A, F, I dans cet ordre. Il renvoie les verdicts et les scores. C se relève séparément. Le script ne recherche aucun article.

Les titres mesurent une sélection éditoriale. Les croyances du public, la conscience des agents, une stratégie commerciale, un gain financier et la cohérence collective restent hors de portée de ce test. L’empreinte identifie les fichiers. La date de publication dépend de la trace GitHub. Ce dépôt ne constitue pas un horodatage qualifié.
