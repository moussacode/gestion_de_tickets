CREATE TABLE utilisateurs (
    id_utilisateur INT AUTO_INCREMENT PRIMARY KEY,
    nom VARCHAR(50) NOT NULL,
    prenom VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    mot_de_passe VARCHAR(255) NOT NULL,
    role ENUM('ADMIN', 'UTILISATEUR') NOT NULL DEFAULT 'UTILISATEUR',
    date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP 
);

CREATE TABLE tickets (
    id_ticket INT AUTO_INCREMENT PRIMARY KEY,
    titre VARCHAR(50) NOT NULL,
    description TEXT NOT NULL,
    statut ENUM('En attente', 'En cours', 'Resolu') DEFAULT 'En attente',
    priorite ENUM('BASSE', 'MOYENNE', 'HAUTE') DEFAULT 'MOYENNE',
    id_utilisateur INT,
    date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_utilisateur) REFERENCES utilisateurs(id_utilisateur)
);

