# Application de Gestion de Tickets (Python + MySQL)

Application en ligne de commande développée en **Python** avec une base de données **MySQL** avec un système d'authentification et de rôles (ADMIN / UTILISATEUR).

---

## Fonctionnalités

### Authentification
- Inscription avec validation :
  - Email valide
  - Mot de passe sécurisé (8 caractères minimum, majuscule, minuscule, chiffre)
- Hashage des mots de passe avec `bcrypt`
- Connexion sécurisée

---

###  Utilisateur

Un utilisateur peut :

- Voir ses tickets
- Ajouter un ticket
- Modifier un ticket (seulement si statut = `En attente`)
- Supprimer un ticket (seulement si statut = `En attente`)

---

### Admin

Un administrateur peut :

- Voir tous les tickets
- Accès automatiquement bloqué si le rôle change en base de données

---

## Technologies utilisées

- Python 3
- mysql-connector
- bcrypt
- MySQL / MariaDB
- Regex pour validation

---

##  Structure de la base de données

### Table `utilisateurs`

| Champ          | Type                        | Contraintes                     |
| -------------- | --------------------------- | ------------------------------- |
| id_utilisateur | INT                         | PRIMARY KEY, AUTO_INCREMENT     |
| nom            | VARCHAR(50)                 | NOT NULL                        |
| prenom         | VARCHAR(50)                 | NOT NULL                        |
| email          | VARCHAR(100)                | UNIQUE, NOT NULL                |
| mot_de_passe   | VARCHAR(255)                | NOT NULL                        |
| role           | ENUM('ADMIN','UTILISATEUR') | NOT NULL, DEFAULT 'UTILISATEUR' |
| date_creation  | TIMESTAMP                   | DEFAULT CURRENT_TIMESTAMP       |

---

### Table `tickets`

| Champ          | Type                                   | Contraintes                                |
| -------------- | -------------------------------------- | ------------------------------------------ |
| id_ticket      | INT                                    | PRIMARY KEY, AUTO_INCREMENT                |
| titre          | VARCHAR(50)                            | NOT NULL                                   |
| description    | TEXT                                   | NOT NULL                                   |
| statut         | ENUM('En attente','En cours','Resolu') | DEFAULT 'En attente'                       |
| priorite       | ENUM('BASSE','MOYENNE','HAUTE')        | DEFAULT 'MOYENNE'                          |
| id_utilisateur | INT                                    | FOREIGN KEY → utilisateurs(id_utilisateur) |
| date_creation  | TIMESTAMP                              | DEFAULT CURRENT_TIMESTAMP                  |


---


##  Sécurité implémentée

- Mot de passe hashé avec `bcrypt`
- Vérification du rôle en base de données à chaque action admin
- Impossible de modifier/supprimer un ticket si :
  - Il ne vous appartient pas
  - Son statut n'est pas `En attente`

---

## Installation

###  Cloner le projet

```bash
git clone https://github.com/ton-projet/gestion-ticket.git
cd gestion-ticket
```

```bash
pip install mysql-connector-python bcrypt
```

```bash
CREATE DATABASE gestion_ticket;
```
