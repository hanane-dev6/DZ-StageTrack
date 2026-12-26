-- =====================================================================
-- DZ-StageTrack - schéma PostgreSQL aligné sur le Rapport final
-- Sources : section 3.2 (classes), 3.3 (états), 4.5 (modèle), 4.6 (contraintes),
-- 5.6 (cache GitHub), 7.2 (tests T10-T14).
-- Ce fichier sert de référence. La base réelle est créée par Alembic.
-- =====================================================================

-- ---------- Référentiels ----------
CREATE TABLE wilayas (
    id    SERIAL PRIMARY KEY,
    code  CHAR(2)     NOT NULL UNIQUE,
    nom   VARCHAR(80) NOT NULL UNIQUE
);

CREATE TABLE universities (
    id         SERIAL PRIMARY KEY,
    nom        VARCHAR(150) NOT NULL UNIQUE,
    wilaya_id  INT NOT NULL REFERENCES wilayas(id)
);
CREATE INDEX ix_universities_wilaya ON universities(wilaya_id);

CREATE TABLE specialities (
    id   SERIAL PRIMARY KEY,
    nom  VARCHAR(150) NOT NULL UNIQUE
);

CREATE TABLE skills (
    id   SERIAL PRIMARY KEY,
    -- Compétence normalisée : minuscules, sans espaces superflus (rapport 4.2)
    nom  VARCHAR(60) NOT NULL UNIQUE CHECK (nom = lower(trim(nom)))
);

-- ---------- Comptes et profils ----------
CREATE TABLE users (
    id             SERIAL PRIMARY KEY,
    email          VARCHAR(255) NOT NULL UNIQUE,
    password_hash  VARCHAR(255) NOT NULL,              -- jamais de mot de passe en clair (3.2)
    role           VARCHAR(20)  NOT NULL CHECK (role IN ('ETUDIANT', 'ENTREPRISE')),
    is_active      BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at     TIMESTAMP    NOT NULL DEFAULT now()
);

CREATE TABLE students (
    id               SERIAL PRIMARY KEY,
    user_id          INT NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,  -- 0..1 (3.2)
    nom              VARCHAR(100) NOT NULL,
    prenom           VARCHAR(100) NOT NULL,
    telephone        VARCHAR(20),                       -- facultatif (1.5)
    wilaya_id        INT REFERENCES wilayas(id),
    university_id    INT REFERENCES universities(id),
    speciality_id    INT REFERENCES specialities(id),
    niveau           VARCHAR(30) NOT NULL,              -- ex. 1CS, L3, M1 (maquette 5)
    presentation     TEXT,
    github_username  VARCHAR(39)                        -- pseudo GitHub (max 39 caractères)
);
CREATE INDEX ix_students_university ON students(university_id);
CREATE INDEX ix_students_speciality ON students(speciality_id);

CREATE TABLE companies (
    id                  SERIAL PRIMARY KEY,
    user_id             INT NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,  -- 0..1 (3.2)
    nom                 VARCHAR(150) NOT NULL,
    wilaya_id           INT REFERENCES wilayas(id),
    secteur             VARCHAR(100),
    adresse             VARCHAR(255),
    description         TEXT,
    recruteur_prenom    VARCHAR(100),
    recruteur_nom       VARCHAR(100),
    email_contact       VARCHAR(255)
);

-- ---------- Compétences des étudiants ----------
CREATE TABLE student_skills (
    student_id  INT NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    skill_id    INT NOT NULL REFERENCES skills(id)   ON DELETE CASCADE,
    PRIMARY KEY (student_id, skill_id)
);
CREATE INDEX ix_student_skills_skill ON student_skills(skill_id);

-- ---------- CV : informations structurées (1.5, 4.5) ----------
CREATE TABLE educations (
    id             SERIAL PRIMARY KEY,
    student_id     INT NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    etablissement  VARCHAR(150) NOT NULL,
    diplome        VARCHAR(150),
    annee_debut    INT,
    annee_fin      INT
);
CREATE INDEX ix_educations_student ON educations(student_id);

CREATE TABLE projects (
    id           SERIAL PRIMARY KEY,
    student_id   INT NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    titre        VARCHAR(200) NOT NULL,
    description  TEXT,
    url          VARCHAR(255)
);
CREATE INDEX ix_projects_student ON projects(student_id);

CREATE TABLE experiences (
    id           SERIAL PRIMARY KEY,
    student_id   INT NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    entreprise   VARCHAR(150) NOT NULL,
    poste        VARCHAR(150),
    description  TEXT,
    date_debut   DATE,
    date_fin     DATE
);
CREATE INDEX ix_experiences_student ON experiences(student_id);

-- ---------- Cache GitHub (5.6) : 24 h, lié à l'étudiant ----------
CREATE TABLE github_cache (
    id               SERIAL PRIMARY KEY,
    student_id       INT NOT NULL UNIQUE REFERENCES students(id) ON DELETE CASCADE,
    github_username  VARCHAR(39) NOT NULL,
    donnees_json     JSONB NOT NULL,                  -- profil + dépôts publics (rapport 3.2 / 4.5 : repos_json)
    updated_at       TIMESTAMP NOT NULL DEFAULT now()
);

-- ---------- Offres (3.2, 4.1, 4.6) ----------
CREATE TABLE offers (
    id           SERIAL PRIMARY KEY,
    company_id   INT NOT NULL REFERENCES companies(id) ON DELETE CASCADE,
    titre        VARCHAR(200) NOT NULL,
    description  TEXT,
    missions     TEXT,
    wilaya_id    INT REFERENCES wilayas(id),
    duree_mois   INT CHECK (duree_mois > 0),
    type_offre   VARCHAR(10) NOT NULL DEFAULT 'STAGE' CHECK (type_offre IN ('STAGE', 'PFE')),
    date_limite  DATE,
    statut       VARCHAR(20) NOT NULL DEFAULT 'PUBLIEE' CHECK (statut IN ('PUBLIEE', 'CLOTUREE')),
    restreinte   BOOLEAN NOT NULL DEFAULT FALSE,       -- FALSE = ouverte à tous les établissements
    created_at   TIMESTAMP NOT NULL DEFAULT now()
);
CREATE INDEX ix_offers_company ON offers(company_id);
CREATE INDEX ix_offers_statut ON offers(statut);
CREATE INDEX ix_offers_wilaya ON offers(wilaya_id);

CREATE TABLE offer_skills (
    offer_id  INT NOT NULL REFERENCES offers(id) ON DELETE CASCADE,
    skill_id  INT NOT NULL REFERENCES skills(id) ON DELETE CASCADE,
    PRIMARY KEY (offer_id, skill_id)
);
CREATE INDEX ix_offer_skills_skill ON offer_skills(skill_id);

-- Établissements autorisés (utilisée seulement si offers.restreinte = TRUE)
CREATE TABLE offer_universities (
    offer_id       INT NOT NULL REFERENCES offers(id)       ON DELETE CASCADE,
    university_id  INT NOT NULL REFERENCES universities(id) ON DELETE CASCADE,
    PRIMARY KEY (offer_id, university_id)
);

-- ---------- Candidatures (3.3, 4.4, 4.6) ----------
CREATE TABLE applications (
    id                INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    student_id        INT NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    offer_id          INT NOT NULL REFERENCES offers(id)   ON DELETE CASCADE,
    statut            VARCHAR(20) NOT NULL DEFAULT 'RECUE'
                      CHECK (statut IN ('RECUE', 'EN_ETUDE', 'ENTRETIEN', 'ACCEPTEE', 'REFUSEE')),
    date_candidature  TIMESTAMP NOT NULL DEFAULT now(),
    score_matching    NUMERIC(5,2) NOT NULL CHECK (score_matching BETWEEN 0 AND 100),
    cv_snapshot       JSONB,                           -- optionnel : CV figé à la candidature (8)
    -- Unicité du couple étudiant/offre : empêche les doublons, même en cas de double clic (4.6, T11)
    CONSTRAINT uq_application_student_offer UNIQUE (student_id, offer_id)
);
CREATE INDEX ix_applications_offer ON applications(offer_id);
CREATE INDEX ix_applications_statut ON applications(statut);

-- Journal des changements de statut (recommandé, 3.3 et 4.4)
CREATE TABLE application_status_history (
    id              SERIAL PRIMARY KEY,
    application_id  INT NOT NULL REFERENCES applications(id) ON DELETE CASCADE,
    ancien_statut   VARCHAR(20) CHECK (ancien_statut IN ('RECUE', 'EN_ETUDE', 'ENTRETIEN', 'ACCEPTEE', 'REFUSEE')),
    nouveau_statut  VARCHAR(20) NOT NULL CHECK (nouveau_statut IN ('RECUE', 'EN_ETUDE', 'ENTRETIEN', 'ACCEPTEE', 'REFUSEE')),
    changed_by      INT REFERENCES users(id) ON DELETE SET NULL,
    changed_at      TIMESTAMP NOT NULL DEFAULT now()
);
CREATE INDEX ix_status_history_application ON application_status_history(application_id);
