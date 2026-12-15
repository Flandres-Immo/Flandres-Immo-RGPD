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
- Fichier et fonction modifiés : …
- Ce qui est enregistré à chaque tentative : …
- Ce qui n'est jamais enregistré, et pourquoi : …
- Limite connue (hébergement, redéploiement) : …

---

<a id="dictionnaire"></a>
## 4. Dictionnaire des données (étape 6)

> Une fiche par colonne. Copiez le bloc autant de fois que nécessaire.

### Table : clients

**Colonne :** …
- Type : …
- Signification : …
- Brute ou calculée : …
- Valeurs possibles ou format : …
- Donnée personnelle (oui/non) : …

### Table : utilisateurs

**Colonne :** …
- Type : …
- Signification : …
- Brute ou calculée : …
- Valeurs possibles ou format : …
- Donnée personnelle (oui/non) : …

### Table : journal_connexions

**Colonne :** …
- Type : …
- Signification : …
- Brute ou calculée : …
- Valeurs possibles ou format : …
- Donnée personnelle (oui/non) : …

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
