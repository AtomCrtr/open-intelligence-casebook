---
title: "NetSupport - identifier un poste contrôlé à distance - Case 05"
subtitle: "Exercice d’investigation réseau sur une capture d’entraînement"
author: "Emeline Cartier — Open Intelligence Casebook"
date: "1er janvier 2027"
lang: fr-FR
document-class: case-netsupport
---

<!-- READER_SUMMARY_START -->

# L’essentiel en deux minutes

**La question.** Un centre de surveillance reçoit des alertes vers un serveur suspect. Quel ordinateur est concerné, quel compte l’utilisait, et que s’est-il passé ?

**Ce que montre l’étude.** Le compte `brolf` s’est authentifié depuis le poste `DESKTOP-TEYQ2NR` ; l’annuaire l’associe au nom Becka Rolf. Ce poste a ensuite gardé une connexion ouverte pendant 4 h 20 avec un serveur NetSupport situé à l’adresse `45.131.214[.]85`, et y a envoyé 264 requêtes, environ une par minute. NetSupport Manager est un logiciel légitime de prise en main à distance, souvent détourné par des attaquants.

**La limite essentielle.** La capture ne montre pas comment le programme est arrivé sur le poste. Elle relie un compte à une machine ; elle ne dit pas qui était devant l’écran, et cette personne reste inconnue.

**À quoi sert cette analyse ?** Elle montre comment passer d’une alerte à un constat vérifiable, en reliant chaque réponse à un paquet précis.

**Les données.** Il s’agit d’un **exercice public** : l’entreprise, le compte et la personne appartiennent au scénario de Malware-Traffic-Analysis.net. Les cinq réponses demandées ont été comparées au corrigé de l’auteur et concordent.

**Pour vérifier.** Voir la [carte des preuves](evidence-map.md), les [sources](sources.md) et le [parcours de reproduction](REPRODUCE.md). L’analyse a été réalisée avec Claude ; le partage du travail est décrit dans la [transparence IA](../../AI_TRANSPARENCY.md).

<!-- READER_SUMMARY_END -->

# Repères de lecture

- **Capture (pcap)** : enregistrement des paquets échangés sur un réseau.
- **RAT** : outil d’accès à distance utilisé sans l’accord de la victime.
- **Serveur de contrôle (C2)** : serveur auquel le programme demande des instructions.
- **Zeek** : outil qui résume une capture en journaux de connexions.
- **Suricata** : outil qui signale les échanges correspondant à des règles connues.
- **DHCP, Kerberos, SAMR** : protocoles qui attribuent une adresse, authentifient un compte et interrogent l’annuaire Windows.

Toutes les heures sont en UTC. Les adresses malveillantes sont écrites avec `[.]` pour éviter un clic accidentel, y compris dans le graphe et la chronologie.

# 1. Pièce analysée

| Élément | Valeur |
|---|---|
| Source | [Exercice « Easy as 123 », 28 février 2026](https://www.malware-traffic-analysis.net/2026/02/28/index.html) |
| Fichier | `2026-02-28-traffic-analysis-exercise.pcap` |
| Taille | 6 581 991 octets, 15 512 paquets |
| Période | 2026-02-28 19:55:06 à 2026-03-01 00:16:35 |
| SHA-256 (capture) | `3dc470f5490ec15b4024c513e87c67e0b17caeae2a2ce3d83541be24ef407e61` |
| SHA-256 (archive) | `0094129842a61b175c9fd9d948c8f2f7d2f065de38226908c3cb5e8b4cfb7f71` |

La page de l’exercice ne donne pas d’empreinte officielle. Celles-ci permettent de vérifier que l’on travaille sur le même fichier, pas son authenticité. La capture n’est pas redistribuée dans ce dépôt.

# 2. Conclusions

| Question | Réponse | Preuve dans la capture | Confiance |
|---|---|---|---|
| Adresse IP | `10.2.28.88` | connexion au serveur, paquet 2569 | élevée |
| Adresse MAC | `00:19:d1:b2:4d:ad` | DHCP (paquet 2) et toutes les trames du poste | élevée |
| Nom du poste | `DESKTOP-TEYQ2NR` | DHCP (paquet 2), Kerberos (paquet 243) | élevée |
| Compte | `brolf` | authentification réussie, paquet 252 | élevée |
| Nom associé au compte | Becka Rolf | réponse de l’annuaire, paquet 339 | élevée |
| Outil de contrôle | NetSupport | les deux côtés s’identifient, paquets 2638 et 2639 | élevée |
| Origine de l’infection | inconnue | deux hypothèses, section 5 | sans objet |

## Échelle de confiance

- **Élevée** : le fait se lit dans un paquet cité, se recalcule directement depuis la capture, ou est confirmé par deux sources distinctes.
- **Modérée** : plusieurs indices vont dans le même sens, mais une autre explication reste possible.
- **Faible** : un seul indice, ou des explications aussi plausibles les unes que les autres.

Ces niveaux qualifient la solidité du constat. Ce ne sont pas des probabilités.

## Ce que prouve l’authentification

Le paquet 252 prouve que le contrôleur de domaine a accepté le compte `brolf` depuis l’adresse du poste. Aussitôt après, le poste demande un ticket pour lui-même. C’est compatible avec une ouverture de session, mais la capture n’en montre ni le type, ni l’auteur. Il faudrait les journaux Windows du poste.

La réponse de l’annuaire (paquet 339) donne deux dates utiles pour la suite : la dernière ouverture de session enregistrée pour `brolf`, à 19:55:22, et son dernier changement de mot de passe, le même jour à 18:16:45, soit 1 h 38 avant le début de la capture. La première concorde avec l’authentification observée ; elle ne dit pas non plus qui était présent.

Quatre éléments restent donc distincts : le nom inscrit dans l’annuaire, le compte authentifié, l’activité du poste et la personne présente. Seuls les trois premiers sont observés.

## Pourquoi il s’agit de NetSupport

Une alerte signale un motif ; elle ne suffit pas. Le contenu des échanges le confirme :

- le poste envoie `User-Agent: NetSupport Manager/1.3` et `CMD=POLL` ;
- le serveur répond `Server: NetSupport Gateway/1.92 (Windows NT)` ;
- les échanges suivants sont marqués `CMD=ENCD` et leur contenu n’est pas lisible.

Le port 443 est normalement celui du HTTPS. Ici, le trafic est du HTTP non chiffré, ce qui le rend anormal et repérable.

# 3. Chronologie

| Heure | Événement | Preuve |
|---|---|---|
| 19:55:06 | Début de la capture | paquet 1 |
| 19:55:10 | Le serveur DHCP confirme l’adresse `10.2.28.88`, que le poste demandait déjà | paquets 2 et 104 |
| 19:55:23 | Le compte `brolf` s’authentifie | paquet 252 |
| 19:55:23 | L’annuaire associe `brolf` à Becka Rolf | paquet 339 |
| 19:55:50 | Le poste résout `www.fmcsa.dot.gov` | paquet 1354 |
| 19:55:51 | Il résout `vadusa[.]xyz`, qui pointe vers `45.131.214[.]85` | paquets 1559 et 2566 |
| 19:55:51 | Il se connecte au serveur et échange ses premières données | paquets 2569 à 2641 |
| 00:16:28 | Dernière des 264 requêtes de cette même connexion | paquet 15499 |
| 00:16:35 | Fin de la capture, connexion encore ouverte | paquet 15512, journal des connexions de Zeek |

La [chronologie détaillée](data/chronologie.csv) est produite par le script d’analyse.

# 4. Relations

![Graphe d’enquête, décrit dans le texte qui suit](figures/graphe.svg)

**Lecture du graphe.** L’annuaire associe le compte `brolf` au nom Becka Rolf. Ce compte s’authentifie depuis le poste `DESKTOP-TEYQ2NR` (`10.2.28.88`). Le poste résout `vadusa[.]xyz`, qui pointe vers `45.131.214[.]85`, puis ouvre une connexion vers ce serveur et y envoie 264 requêtes. Trois règles Suricata s’y déclenchent, pour 530 alertes. En pointillé : la personne au clavier, inconnue, et le site `www.fmcsa.dot.gov`, dont le rôle n’est pas établi.

# 5. Analyse

**Un signal automatique et régulier.** Sur 263 intervalles entre deux requêtes d’une même connexion, 260 durent entre 59 et 61 secondes. Cette régularité indique un automatisme, pas une action humaine. On peut l’interpréter comme un programme qui signale sa présence et attend des instructions ; le contenu, encodé, ne permet pas de le vérifier.

**Peu de données envoyées au serveur.** Le poste lui envoie 61 523 octets en tout, et 260 des 264 requêtes sont strictement identiques. Aucun transfert volumineux vers ce serveur n’est donc visible. Le contenu des quatre premières requêtes, dont une de 440 octets (paquet 2640), n’est pas entièrement décodé.

**Plus aucune réponse après le début.** Le serveur n’a envoyé que 532 octets, dans deux réponses, à l’ouverture de la connexion (paquets 2639 et 2641). Après 19:55:51, il n’envoie plus aucune donnée au poste. Ces deux réponses sont en partie encodées : elles peuvent contenir une instruction. Rien n’est connu avant ni après la capture.

**Pas de propagation observée.** Sur le réseau interne, le poste ne contacte que le contrôleur de domaine, la passerelle et des adresses de diffusion ou de multidiffusion. La capture est centrée sur ce poste : elle ne permet pas d’exclure d’autres machines infectées.

## Deux hypothèses sur l’origine

La connexion au serveur part 28 secondes après l’authentification du compte. Deux explications restent possibles, et la capture ne permet pas de choisir (confiance faible pour chacune) :

- **Lancement automatique.** Le programme était déjà présent sur le poste et démarre avec la session. Aucun téléchargement suspect n’a été identifié avant la connexion, mais une partie du trafic est chiffrée.
- **Fichier ouvert à 19:55:50.** Une action sur le poste aurait à la fois affiché `www.fmcsa.dot.gov`, un site officiel américain, et lancé le programme. Les deux noms sont demandés à 0,33 seconde d’intervalle, après onze secondes presque sans trafic.

Deux indices précisent le lien avec ce site, sans trancher :

- Le poste en reçoit environ 1 Mo, dont 96 % **avant** la connexion au serveur malveillant. Ce contenu est chiffré.
- Les deux noms ne sont pas demandés de la même façon : types HTTPS et A pour le site officiel (paquets 1354 et 1355), type A seul pour `vadusa[.]xyz` (paquets 1559 et 1747). Deux programmes différents ont donc pu faire ces demandes.

Rien n’indique que `www.fmcsa.dot.gov` soit compromis. Le disque et les journaux du poste permettraient de départager les deux hypothèses.

## Limites

- Une seule capture, centrée sur un poste : ni disque, ni mémoire, ni journaux Windows.
- Les échanges NetSupport sont encodés et n’ont pas été déchiffrés.
- Le nom est lu par un script limité à un type de réponse, contenu dans un seul paquet. Il s’arrête si la réponse est incomplète ou si le nom est vide ou illisible. Ce n’est pas un décodeur général.
- Les règles Suricata datent du 1er janvier 2027, dix mois après les faits. Un analyste n’aurait pas forcément eu les mêmes alertes ce jour-là.
- Le premier paquet est une demande DHCP d’un autre appareil (`brads-MBP`). Il n’a pas d’autre trace dans la capture et n’a pas été étudié.

## Une erreur corrigée en cours d’enquête

Suricata a daté deux alertes de 19:55:06, soit 45 secondes avant la connexion. Elles portent en réalité sur la dernière requête, envoyée à 00:16:28 : Suricata les a émises à la fin de la lecture, avec l’heure du premier paquet. Une première analyse en avait déduit, à tort, que l’activité malveillante commençait dès le début. La comparaison avec Zeek a révélé l’erreur ; la chronologie utilise les heures de Zeek.

# 6. Comparaison avec le corrigé

Les conclusions ont été rédigées avant l’ouverture du [corrigé](https://www.malware-traffic-analysis.net/2026/02/28/page2.html). Cet ordre est déclaré par le projet ; un lecteur ne peut pas le vérifier.

| Question | Cette étude | Corrigé |
|---|---|---|
| Adresse IP | `10.2.28.88` | identique |
| Adresse MAC | `00:19:d1:b2:4d:ad` | identique |
| Nom du poste | `DESKTOP-TEYQ2NR` | identique |
| Compte | `brolf` | identique |
| Nom complet | Becka Rolf | identique |

Le corrigé montre aussi 264 requêtes vers le serveur, la première au paquet 2638.

**Deux chemins différents.** L’auteur lit la capture dans Wireshark : annonces NetBIOS pour le poste, filtre Kerberos pour le compte, recherche du texte « Rolf » pour la personne. Ici, des scripts exploitent DHCP, Kerberos et la réponse de l’annuaire. Pour une seule capture, la méthode du corrigé est plus rapide ; les scripts servent à recommencer l’analyse et à garder la trace des preuves.

**Ce que le corrigé ne confirme pas.** Il ne parle ni de `vadusa[.]xyz`, ni de `www.fmcsa.dot.gov`, ni de l’origine de l’infection. Les deux hypothèses de la section 5 restent donc sans confirmation.

# 7. Suites recommandées

1. Isoler `DESKTOP-TEYQ2NR` du réseau sans l’éteindre, pour préserver la mémoire.
2. Copier la mémoire et le disque, puis chercher le programme NetSupport et son mode de lancement.
3. Réinitialiser le mot de passe de `brolf` et vérifier ses connexions récentes.
4. Chercher les indicateurs ci-dessous sur tout le réseau, y compris avant le 28 février.
5. Échanger avec Becka Rolf, sans reproche, sur les pages ou fichiers ouverts récemment.

| Indicateur | Type | Usage |
|---|---|---|
| `45.131.214[.]85` | IP | bloquer et rechercher |
| `vadusa[.]xyz` | domaine | bloquer et rechercher |
| `NetSupport Manager/1.3` | User-Agent | rechercher ; légitime si l’entreprise utilise NetSupport |
| `/fakeurl.htm` | chemin HTTP | rechercher ; propre au logiciel, pas à cet attaquant |

Le chemin `/fakeurl.htm` apparaît aussi dans une [campagne sans rapport décrite en 2020](https://unit42.paloaltonetworks.com/cortex-xdr-detects-netsupport-manager-rat-campaign) et dans une [étude du logiciel légitime](https://pentestpartners.com/security-blog/how-to-reverse-engineer-a-protocol).

Techniques MITRE ATT&CK correspondantes : [T1219.002, Remote Desktop Software](https://attack.mitre.org/techniques/T1219/002/) ; [T1071.001, Web Protocols](https://attack.mitre.org/techniques/T1071/001/) ; [T1571, Non-Standard Port](https://attack.mitre.org/techniques/T1571/).

# 8. Méthode

| Outil | Version | Rôle |
|---|---|---|
| Zeek | 9.0.2 | journaux de connexions et de protocoles |
| Suricata | 8.0.9, 53 868 règles ET Open | alertes |
| DuckDB et NetworkX | 2.0.1 et 3.6.1 | croisement des données et graphe |

La capture est restée dans un volume Docker. Zeek, Suricata et la lecture des paquets ont tourné sans accès réseau, et aucun fichier contenu dans le trafic n’a été extrait ni exécuté. Zeek et Suricata sont reliés par le *Community ID*, un identifiant de connexion commun. Comme plusieurs connexions peuvent le partager, le script vérifie aussi les adresses, les ports et l’heure de début : chacune des 561 alertes correspond à une seule connexion Zeek. Parmi elles, 530 portent sur la connexion NetSupport ; les 31 autres concernent d’autres échanges, sans lien établi avec ce serveur.

Relancées dans un dossier vierge, sur le même ordinateur, les commandes redonnent la même chronologie et le même graphe. Les scripts sont aussi testés sur des données fabriquées, à chaque proposition de modification du dépôt. Les étapes sont dans le [parcours de reproduction](REPRODUCE.md).
