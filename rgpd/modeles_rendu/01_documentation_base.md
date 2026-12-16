# 01 · Documentation de la base

**Groupe :**
**Membres :**
**À remplir : lundi 14 (étapes 2 à 6)**

> Remplissez dans l'ordre. Remplacez chaque `…` par votre réponse. Ne supprimez pas les titres.

---

<a id="constats"></a>
## 1. Constats d'exploration (étape 2)

Nombre de lignes et de colonnes de `crm_clients.csv` : 1245 lignes et 18 colonnes<br>
Nombre de lignes et de colonnes de `journal_connexions.csv` : 3272 lignes et 6 colonnes

Colonnes avec des valeurs manquantes, et combien :

`crm_clients.csv` :<br>
- date_dernier_achat :        173
- consentement_newsletter :   136
- commentaire_conseiller :    792

`journal_connexions.csv` :<br>
- Aucune valeur manquante.

Problèmes repérés dans le CRM (un par ligne, avec un exemple d'`id_client`) :
- Les téléphones ne sont pas tous au même format (01 99 00 72 88, +33 6 39 98 61 33, 06.39.98.32.71)
- Certains email contiennent des majuscules
- …

Problèmes repérés dans les commentaires (au moins 50 lus) :
- Certains commentaires sont vides.
- Certains commentaires contiennent des numéros de téléphone, des emails, des informations confidentielles (tout ça constitue des données personnelles)

Problèmes repérés dans le journal des connexions :
- Certains "identifiant_saisi" sont manquantes (ligne 2424)

---

<a id="modele"></a>
## 2. Modèle (étape 3)

Lien vers le MCD mis à jour (image ou fichier dans le dépôt) :<br>
[Lien_image_MCD](../../Images/franck_MCD.png)<br>
![MCD](../../Images/franck_MCD.png) <br>

Lien vers le MPD mis à jour :<br>
[Lien_image_MPD](../../Images/franck_MCD.png)<br>
![MPD](../../Images/franck_MPD.png) <br>

Entité CLIENT
- Identifiant : `id_client`
- Lien avec les tables de votre projet (oui/non, lequel, pourquoi) : `non car nous n'avons pas de clients dans notre projet`

Entité UTILISATEUR
- Identifiant : `id_utilisateur`
- D'où viennent les utilisateurs : `Ce sont les comptes pouvant se connecter à notre application`

Entité CONNEXION
- Identifiant : `id_evenement`

Association UTILISATEUR — CONNEXION
- Cardinalité côté UTILISATEUR, avec la phrase qui la justifie : `N, car un utilisateur peut avoir plusieurs connexions`
- Cardinalité côté CONNEXION, avec la phrase qui la justifie : `1, car à une connexion correspond 1 seul utilisateur`
- Que fait-on d'une tentative avec un identifiant inconnu : `On rejette la connexion`

---

<a id="scripts"></a>
## 3. Scripts (étape 4)

Chemin du script SQL de création : [../SQL/franck_DB.sql](../SQL/franck_DB.sql)<br>
Chemin du script de chargement : [../SQL/franck_script.sql](../SQL/franck_script.sql)<br>
Commande pour tout recréer depuis zéro : ```py rgpd/SQL/franck_script.py``` <br>

Contraintes posées (clé primaire, clé étrangère, NOT NULL, CHECK…) et pourquoi :
- `PK table clients : id_client`<br>
- `PK table connexions : id_evenement`<br>
- `PK table utilisateurs : id_utilisateur`<br>
- `FK table connexions : identifiant_saisi`

- `civilite TEXT NOT NULL CHECK (civilite IN ('Mme', 'M.'))` pour vérifier que "civilité" appartient à l'ENUM {Mme, M.}
- `resultat TEXT NOT NULL CHECK (resultat IN ('succes', 'echec'))` pour vérifier que "resultat" appartient à {succes, echec}
- `role_utilisateur TEXT NOT NULL CHECK (role_utilisateur IN ('User', 'Manager', 'Admin'))` pour vérifier que "role_utilisateur" appartient à {user, Manager, Admin}

- `nom, prenom, email, telephone, date_naissance, adresse, code_postal, ville, date_creation, date_dernier_achat, date_dernier_contact, nb_achats, montant_total_eur,  consentement_newsletter, canal_acquisition, commentaire_conseiller` sont `NOT NULL` parce qu'ils sont tous présents dans le CSV clients.

Le script est-il rejouable ? Comment l'avez-vous vérifié : `OUI si on le rejoue il supprime le ficher .DB et recommence la création des tables puis le remplissage`

Nombre de lignes chargées :
- clients : 1245
- utilisateurs : 5
- connexions : 3272

Journalisation depuis l'application (étape 5)
- Fichier et fonction modifiés : `Fichier app.py`, `Fonction : journaliser`
- Ce qui est enregistré à chaque tentative : `Un id_evenement est créé, on eregistre : l'horodatage, l'identifiant_saisi, l'adresse_ip, le résultat (échec ou succès), et le navigateur`
- Ce qui n'est jamais enregistré, et pourquoi : `Les informations personnelles ne sont pas enregistrées pour des raisons RGPD`
- Limite connue (hébergement, redéploiement) : `...`

---

<a id="dictionnaire"></a>
## 4. Dictionnaire des données (étape 6)

> Une fiche par colonne. Copiez le bloc autant de fois que nécessaire.

### Table : clients

**Colonne :** `id_client`
- Type : `VARCHAR`
- Signification : `Identifiant unique d'un client`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Format : CLI + numéro à 5 chiffres`
- Donnée personnelle (oui/non) : `Non`

**Colonne :** `civilite`
- Type : `ENUM (Mme ou M.)` 
- Signification : `Civilité du client`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Format : Mme ou M.`
- Donnée personnelle (oui/non) : `Non`

**Colonne :** `nom`
- Type : `VARCHAR` 
- Signification : `Nom du client`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Chaine de caractères`
- Donnée personnelle (oui/non) : `Oui`

**Colonne :** `prenom`
- Type : `VARCHAR` 
- Signification : `Prénom du client`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Chaine de caractères`
- Donnée personnelle (oui/non) : `Oui`

**Colonne :** `email`
- Type : `VARCHAR` 
- Signification : `Email du client`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Format email`
- Donnée personnelle (oui/non) : `Oui`

**Colonne :** `telephone`
- Type : `VARCHAR` 
- Signification : `téléphone du client`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Il y a plusieurs formats différents dans le fichier CSV (parfois avec des espaces, parfois avec des points)`
- Donnée personnelle (oui/non) : `Oui`

**Colonne :** `date_naissance`
- Type : `DATE` 
- Signification : `Date de naissance du client`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Date`
- Donnée personnelle (oui/non) : `Oui`

**Colonne :** `adresse`
- Type : `VARCHAR` 
- Signification : `Adresse du client`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Chaine de caractères`
- Donnée personnelle (oui/non) : `Oui`

**Colonne :** `code postal`
- Type : `INTEGER` 
- Signification : `Code postal de l'adresse du client`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Numérique`
- Donnée personnelle (oui/non) : `Non`

**Colonne :** `ville`
- Type : `INTEGER` 
- Signification : `Ville dans l'adresse du client`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Chaine de caractère`
- Donnée personnelle (oui/non) : `Non`

**Colonne :** `date_creation`
- Type : `DATE` 
- Signification : `Date de création de la fiche client dans le registre`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Format Date`
- Donnée personnelle (oui/non) : `Non`

**Colonne :** `date_dernier_achat`
- Type : `DATE` 
- Signification : `Date de dernier achat du client`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Format Date`
- Donnée personnelle (oui/non) : `Non`

**Colonne :** `date_dernier_contact`
- Type : `DATE` 
- Signification : `Date de dernier contact avec le client`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Format Date`
- Donnée personnelle (oui/non) : `Non`

**Colonne :** `nb_achats`
- Type : `INTEGER` 
- Signification : `Nombre d'achats effectués par le client`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Entier (0 par défaut)`
- Donnée personnelle (oui/non) : `Non`

**Colonne :** `montant_total_euro`
- Type : `FLOAT` 
- Signification : `Montant total des achats effectués`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Numérique décimal (positif)`
- Donnée personnelle (oui/non) : `Non`

**Colonne :** `consentement_newsletter`
- Type : `BOOLEAN` 
- Signification : `Détermine si le client a autorisé l'envoi de la newsletter`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `True ou False`
- Donnée personnelle (oui/non) : `Non`

**Colonne :** `canal_acquisition`
- Type : `VARCHAR` 
- Signification : `Détermine comment le client a découvert la société (salon, recommandation etc.)`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Format texte`
- Donnée personnelle (oui/non) : `Non`

**Colonne :** `commentaire_conseiller`
- Type : `TEXT` 
- Signification : `Commentaire textes écrit par un conseiller (ou plusieurs conseillers) qui ont eu affaire au client`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Texte libre pour écrire ce que l'on souhaite`
- Donnée personnelle (oui/non) : `Non`


### Table : utilisateurs

**Colonne :** `email`
- Type : `VARCHAR` 
- Signification : `email de l'utilisateur`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Format email`
- Donnée personnelle (oui/non) : `Oui`

**Colonne :** `role_utilisateur`
- Type : `ENUM parmi : (User, Manager, Admin)` 
- Signification : `Détermine le rôle de l'utilisateur lorsqu'il se connecte à l'application, selon le rôle il n'aura pas accès aux mêmes fonctionnalités`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Format ENUM (choix dans une liste)`
- Donnée personnelle (oui/non) : `Non`


### Table : journal_connexions

**Colonne :** `id_evenement`
- Type : `VARCHAR` 
- Signification : `ID unique de l'évènement de connexion`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Format EVT + numéro`
- Donnée personnelle (oui/non) : `Non`

**Colonne :** `horodatage`
- Type : `DATETIME` 
- Signification : `Heure + date de la tentative de connexion`
- Brute ou calculée : `Brute (fournie dans le fichier CSV) puis lors de nouvelle connexion on le génère automatiquement pour l'ajouter en base`
- Valeurs possibles ou format : `Format EVT + numéro à 6 chiffres`
- Donnée personnelle (oui/non) : `Non`

**Colonne :** `identifiant_saisi`
- Type : `VARCHAR` 
- Signification : `Email saisi par la personne qui a essayé de se connecter à l'applicasion`
- Brute ou calculée : `Brute (fournie dans le fichier CSV) puis lors de nouvelle connexion on le récupère du portail Google pour l'ajouter en base`
- Valeurs possibles ou format : `Format EVT + numéro`
- Donnée personnelle (oui/non) : `Non`

**Colonne :** `adresse_ip`
- Type : `VARCHAR` 
- Signification : `Adresse IP de l'ordinateur de la personne ayant tenté de se connecter`
- Brute ou calculée : `Brute (fournie dans le fichier CSV) puis récupérer lors d'une tentative de connexion pour être ajouté en base`
- Valeurs possibles ou format : `XXX.XXX.XXX.XXX`
- Donnée personnelle (oui/non) : `Non`

**Colonne :** `resultat`
- Type : `ENUM (echec, succes)` 
- Signification : `détermine si la connexion est autorisée ou non`
- Brute ou calculée : `Brute (fournie dans le fichier CSV) puis déterminer par l'application pour autoriser ou non l'accès et finalement enregistré en base`
- Valeurs possibles ou format : `Parmi (succes, echec)`
- Donnée personnelle (oui/non) : `Non`

---

<a id="transformations"></a>
## 5. Transformations au chargement (étape 6)

> Une fiche par transformation. Les transformations des procédures de tri (mercredi) vont dans le fichier 03.

**Transformation 1**
- Ce qui est fait : …
- Pourquoi : …
- Colonnes concernées : …
- Nombre de lignes modifiées : …
- Où dans le code (fichier, fonction) : …

**Transformation 2**
- Ce qui est fait : …
- Pourquoi : …
- Colonnes concernées : …
- Nombre de lignes modifiées : …
- Où dans le code (fichier, fonction) : …
