"""Idempotent database seed script for Algerian reference data."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models.skill import Skill
from app.models.speciality import Speciality
from app.models.university import University
from app.utils.normalization import normalize_skill_name

SEED_UNIVERSITIES: list[dict[str, str]] = [
    {"nom": "Université des Sciences et de la Technologie Houari Boumediene", "sigle": "USTHB", "wilaya": "Alger"},
    {"nom": "École Nationale Supérieure d'Informatique", "sigle": "ESI Alger", "wilaya": "Alger"},
    {"nom": "École Nationale Supérieure d'Informatique de Sidi Bel Abbès", "sigle": "ESI-SBA", "wilaya": "Sidi Bel Abbès"},
    {"nom": "École Supérieure en Sciences et Technologies de l'Informatique et du Numérique", "sigle": "ESTIN", "wilaya": "Béjaïa"},
    {"nom": "École Nationale Polytechnique", "sigle": "ENP", "wilaya": "Alger"},
    {"nom": "Université d'Alger 1 Benyoucef Benkhedda", "sigle": "Alger 1", "wilaya": "Alger"},
    {"nom": "Université Badji Mokhtar d'Annaba", "sigle": "UBMA", "wilaya": "Annaba"},
    {"nom": "Université des Sciences et de la Technologie d'Oran Mohamed-Boudiaf", "sigle": "USTO-MB", "wilaya": "Oran"},
    {"nom": "Université Oran 1 Ahmed Ben Bella", "sigle": "Oran 1", "wilaya": "Oran"},
    {"nom": "Université Abdelhamid Mehri Constantine 2", "sigle": "Constantine 2", "wilaya": "Constantine"},
    {"nom": "Université Abderrahmane Mira de Béjaïa", "sigle": "UAMB", "wilaya": "Béjaïa"},
    {"nom": "Université Mouloud Mammeri de Tizi Ouzou", "sigle": "UMMTO", "wilaya": "Tizi Ouzou"},
    {"nom": "Université Ferhat Abbas Sétif 1", "sigle": "UFAS 1", "wilaya": "Sétif"},
    {"nom": "Université Saad Dahlab de Blida 1", "sigle": "USDB", "wilaya": "Blida"},
    {"nom": "Université Abou Bekr Belkaïd de Tlemcen", "sigle": "UABT", "wilaya": "Tlemcen"},
    {"nom": "Université M'Hamed Bougara de Boumerdès", "sigle": "UMBB", "wilaya": "Boumerdès"},
    {"nom": "Université Kasdi Merbah de Ouargla", "sigle": "UKMO", "wilaya": "Ouargla"},
    {"nom": "Université Mostefa Ben Boulaïd Batna 2", "sigle": "Batna 2", "wilaya": "Batna"},
    {"nom": "Université Mohamed Boudiaf de M'Sila", "sigle": "M'Sila", "wilaya": "M'Sila"},
    {"nom": "École Nationale Supérieure de l'Intelligence Artificielle", "sigle": "ENSIA", "wilaya": "Alger"},
    {"nom": "École Nationale Supérieure en Cybersécurité", "sigle": "ENSC", "wilaya": "Alger"},
]

SEED_SPECIALITIES: list[str] = [
    "Informatique",
    "Génie logiciel",
    "Systèmes d'information",
    "Intelligence artificielle",
    "Science des données",
    "Cybersécurité",
    "Réseaux et télécommunications",
    "Systèmes embarqués",
    "Développement web et mobile",
    "Architecture logicielle",
    "Génie industriel",
    "Automatique",
    "Électronique",
    "Mathématiques appliquées",
    "Design UI/UX",
]

SEED_SKILLS: list[str] = [
    "Python",
    "FastAPI",
    "Django",
    "Flask",
    "SQL",
    "PostgreSQL",
    "MySQL",
    "MongoDB",
    "Redis",
    "Git",
    "GitHub",
    "Docker",
    "Kubernetes",
    "Linux",
    "JavaScript",
    "TypeScript",
    "React",
    "Vue.js",
    "Angular",
    "Next.js",
    "Node.js",
    "Express.js",
    "HTML",
    "CSS",
    "Tailwind CSS",
    "Java",
    "Spring Boot",
    "C",
    "C++",
    "C#",
    ".NET",
    "PHP",
    "Laravel",
    "Kotlin",
    "Swift",
    "Flutter",
    "React Native",
    "REST API",
    "GraphQL",
    "Pytest",
    "CI/CD",
    "Machine Learning",
    "Deep Learning",
    "Pandas",
    "NumPy",
    "Scikit-learn",
    "TensorFlow",
    "PyTorch",
    "Power BI",
    "Figma",
    "UI/UX",
    "UML",
    "Agile / Scrum",
    "Cybersécurité",
    "Réseaux",
    "AWS",
    "GCP",
    "Azure",
]


def seed_reference_data(db: Session) -> dict[str, int]:
    """Insert missing universities, specialities, and skills idempotently."""
    added = {"universities": 0, "specialities": 0, "skills": 0}

    existing_universities = set(db.scalars(select(University.nom)).all())
    for uni in SEED_UNIVERSITIES:
        if uni["nom"] not in existing_universities:
            db.add(University(nom=uni["nom"], sigle=uni["sigle"], wilaya=uni["wilaya"]))
            added["universities"] += 1

    existing_specialities = set(db.scalars(select(Speciality.nom)).all())
    for spec in SEED_SPECIALITIES:
        if spec not in existing_specialities:
            db.add(Speciality(nom=spec))
            added["specialities"] += 1

    existing_skills = set(db.scalars(select(Skill.normalized_name)).all())
    for skill_name in SEED_SKILLS:
        norm = normalize_skill_name(skill_name)
        if norm not in existing_skills:
            db.add(Skill(nom=skill_name, normalized_name=norm))
            existing_skills.add(norm)
            added["skills"] += 1

    db.commit()
    return added


if __name__ == "__main__":
    with SessionLocal() as session:
        result = seed_reference_data(session)
        print(f"Seed completed: {result}")
