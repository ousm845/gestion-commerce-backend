-- Migration SQL for personnel app
-- Run this in MySQL to create the necessary tables

-- Table: personnel_fonction
CREATE TABLE IF NOT EXISTS `personnel_fonction` (
    `id` bigint NOT NULL AUTO_INCREMENT,
    `nom` varchar(100) NOT NULL,
    `description` text,
    `salaire_base` decimal(12,2) NOT NULL DEFAULT 0,
    `est_active` bool NOT NULL DEFAULT 1,
    PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Table: personnel_presence
CREATE TABLE IF NOT EXISTS `personnel_presence` (
    `id` bigint NOT NULL AUTO_INCREMENT,
    `salarie_id` bigint NOT NULL,
    `date` date NOT NULL,
    `heure_arrivee` time,
    `heure_depart` time,
    `statut` varchar(20) NOT NULL DEFAULT 'present',
    `notes` text,
    `enregistre_par_id` bigint NOT NULL,
    `date_creation` datetime NOT NULL,
    PRIMARY KEY (`id`),
    UNIQUE KEY `personnel_presence_salarie_date` (`salarie_id`, `date`),
    KEY `personnel_presence_salarie_id` (`salarie_id`),
    KEY `personnel_presence_date` (`date`),
    KEY `personnel_presence_statut` (`statut`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Table: personnel_affectation
CREATE TABLE IF NOT EXISTS `personnel_affectation` (
    `id` bigint NOT NULL AUTO_INCREMENT,
    `salarie_id` bigint NOT NULL,
    `stock_id` bigint,
    `zone_id` bigint,
    `fonction_id` bigint NOT NULL,
    `date_debut` date NOT NULL,
    `date_fin` date,
    `est_active` bool NOT NULL DEFAULT 1,
    `notes` text,
    `cree_par_id` bigint NOT NULL,
    `date_creation` datetime NOT NULL,
    PRIMARY KEY (`id`),
    KEY `personnel_affectation_salarie_id` (`salarie_id`),
    KEY `personnel_affectation_stock_id` (`stock_id`),
    KEY `personnel_affectation_zone_id` (`zone_id`),
    KEY `personnel_affectation_fonction_id` (`fonction_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Table: personnel_conge
CREATE TABLE IF NOT EXISTS `personnel_conge` (
    `id` bigint NOT NULL AUTO_INCREMENT,
    `salarie_id` bigint NOT NULL,
    `type_conge` varchar(20) NOT NULL DEFAULT 'annuel',
    `date_debut` date NOT NULL,
    `date_fin` date NOT NULL,
    `jours_ouvrables` int NOT NULL DEFAULT 0,
    `statut` varchar(20) NOT NULL DEFAULT 'en_attente',
    `motif` text,
    `approouve_par_id` bigint,
    `cree_par_id` bigint NOT NULL,
    `date_creation` datetime NOT NULL,
    PRIMARY KEY (`id`),
    KEY `personnel_conge_salarie_id` (`salarie_id`),
    KEY `personnel_conge_statut` (`statut`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Add foreign keys (if the referenced tables exist)
-- Note: You may need to adjust based on your actual foreign key constraints

