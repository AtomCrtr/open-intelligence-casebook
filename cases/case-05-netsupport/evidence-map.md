# Carte des preuves - Case 05

Chaque ligne correspond à un `claim_id` de la [table de provenance](provenance.csv). Les numéros de paquet renvoient à la capture décrite dans les [sources](sources.md).

| ID | Affirmation publique | Preuve | Sources | Confiance | Limite déterminante |
|---|---|---|---|---|---|
| C5-PUB-001 | <a id="c5-pub-001"></a>Le poste en contact avec le serveur a l’adresse `10.2.28.88` et la MAC `00:19:d1:b2:4d:ad`. | paquets 2 et 2569 | S-002, S-003 | élevée | une MAC peut être modifiée |
| C5-PUB-002 | <a id="c5-pub-002"></a>Ce poste se nomme `DESKTOP-TEYQ2NR`. | paquets 2 et 243 | S-002, S-003 | élevée | nom déclaré par le poste |
| C5-PUB-003 | <a id="c5-pub-003"></a>Le compte `brolf` s’authentifie depuis ce poste à 19:55:23. | paquet 252 | S-002, S-003 | élevée | ne prouve ni le type de session, ni la personne présente |
| C5-PUB-004 | <a id="c5-pub-004"></a>L’annuaire associe ce compte au nom Becka Rolf. | paquet 339 | S-002, S-003 | élevée | nom inscrit dans l’annuaire, pas une identification de la personne |
| C5-PUB-005 | <a id="c5-pub-005"></a>Les échanges avec `45.131.214[.]85` utilisent NetSupport, en HTTP non chiffré sur le port 443. | paquets 2638 et 2639, alertes | S-002, S-003, S-004 | élevée | contenu encodé non déchiffré |
| C5-PUB-006 | <a id="c5-pub-006"></a>Le poste envoie 264 requêtes HTTP dans une seule connexion, à intervalle médian de 60,1 secondes. | paquets 2638 à 15499, journal HTTP | S-002, S-003 | élevée | le corrigé confirme le nombre, pas l’intervalle |
| C5-PUB-007 | <a id="c5-pub-007"></a>`vadusa[.]xyz` pointe vers le serveur de contrôle. | paquet 2566 | S-002 | élevée | non mentionné par le corrigé |
| C5-PUB-008 | <a id="c5-pub-008"></a>Après 19:55:51, le serveur n’envoie plus aucune donnée au poste. | 532 octets reçus, paquets 2639 et 2641 | S-002 | élevée | contenu des deux réponses non décodé ; n’exclut pas une instruction à ce moment-là |
| C5-PUB-009 | <a id="c5-pub-009"></a>Le programme était déjà présent sur le poste, ou un fichier l’a lancé à 19:55:50. | connexion 28 secondes après l’authentification ; paquets 1354 et 1559 à 0,33 seconde d’intervalle | S-002 | faible | la capture ne départage pas les deux hypothèses ; trafic en partie chiffré |
| C5-PUB-010 | <a id="c5-pub-010"></a>`/fakeurl.htm` est propre au logiciel NetSupport, pas à cet attaquant. | publications indépendantes | S-005, S-006 | élevée | sources de 2013 et 2020, avec d’autres serveurs |
| C5-PUB-011 | <a id="c5-pub-011"></a>Aucun transfert volumineux vers le serveur de contrôle n’est visible. | 61 523 octets envoyés ; 260 requêtes sur 264 identiques | S-002 | élevée | ce canal et cette période seulement ; contenu non décodé |

## Règle de lecture

Les niveaux de confiance sont définis dans le [rapport](report.md#échelle-de-confiance).

Le corrigé et la capture viennent du même auteur. Leur accord montre que l’exercice est résolu ; il ne constitue pas une corroboration indépendante.
