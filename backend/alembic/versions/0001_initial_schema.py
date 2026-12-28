"""Initial DZ-StageTrack relational schema.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-12-26
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0001_initial_schema"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

json_type = sa.JSON().with_variant(postgresql.JSONB(astext_type=sa.Text()), "postgresql")


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("role", sa.String(length=20), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_users_id"), "users", ["id"], unique=False)
    op.create_index(op.f("ix_users_email"), "users", ["email"], unique=True)
    op.create_index(op.f("ix_users_role"), "users", ["role"], unique=False)

    op.create_table(
        "universities",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nom", sa.String(length=255), nullable=False),
        sa.Column("sigle", sa.String(length=50), nullable=True),
        sa.Column("wilaya", sa.String(length=100), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_universities_id"), "universities", ["id"], unique=False)
    op.create_index(op.f("ix_universities_nom"), "universities", ["nom"], unique=True)
    op.create_index(op.f("ix_universities_wilaya"), "universities", ["wilaya"], unique=False)

    op.create_table(
        "specialities",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nom", sa.String(length=255), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_specialities_id"), "specialities", ["id"], unique=False)
    op.create_index(op.f("ix_specialities_nom"), "specialities", ["nom"], unique=True)

    op.create_table(
        "skills",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nom", sa.String(length=100), nullable=False),
        sa.Column("normalized_name", sa.String(length=100), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_skills_id"), "skills", ["id"], unique=False)
    op.create_index(op.f("ix_skills_normalized_name"), "skills", ["normalized_name"], unique=True)

    op.create_table(
        "github_cache",
        sa.Column("github_username", sa.String(length=100), nullable=False),
        sa.Column("donnees_json", json_type, nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("github_username"),
    )
    op.create_index(op.f("ix_github_cache_updated_at"), "github_cache", ["updated_at"], unique=False)

    op.create_table(
        "students",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("nom", sa.String(length=120), nullable=False),
        sa.Column("prenom", sa.String(length=120), nullable=False),
        sa.Column("github_username", sa.String(length=100), nullable=True),
        sa.Column("bio", sa.Text(), nullable=True),
        sa.Column("wilaya", sa.String(length=100), nullable=True),
        sa.Column("phone", sa.String(length=30), nullable=True),
        sa.Column("university_id", sa.Integer(), nullable=True),
        sa.Column("speciality_id", sa.Integer(), nullable=True),
        sa.Column("study_level", sa.String(length=40), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["speciality_id"], ["specialities.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["university_id"], ["universities.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id"),
    )
    op.create_index(op.f("ix_students_id"), "students", ["id"], unique=False)
    op.create_index(op.f("ix_students_user_id"), "students", ["user_id"], unique=True)
    op.create_index(op.f("ix_students_github_username"), "students", ["github_username"], unique=False)
    op.create_index(op.f("ix_students_wilaya"), "students", ["wilaya"], unique=False)
    op.create_index(op.f("ix_students_university_id"), "students", ["university_id"], unique=False)
    op.create_index(op.f("ix_students_speciality_id"), "students", ["speciality_id"], unique=False)

    op.create_table(
        "companies",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("nom", sa.String(length=200), nullable=False),
        sa.Column("adresse", sa.String(length=255), nullable=True),
        sa.Column("wilaya", sa.String(length=100), nullable=True),
        sa.Column("secteur_activite", sa.String(length=150), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("recruiter_first_name", sa.String(length=120), nullable=True),
        sa.Column("recruiter_last_name", sa.String(length=120), nullable=True),
        sa.Column("professional_email", sa.String(length=255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id"),
    )
    op.create_index(op.f("ix_companies_id"), "companies", ["id"], unique=False)
    op.create_index(op.f("ix_companies_user_id"), "companies", ["user_id"], unique=True)
    op.create_index(op.f("ix_companies_nom"), "companies", ["nom"], unique=False)
    op.create_index(op.f("ix_companies_wilaya"), "companies", ["wilaya"], unique=False)

    op.create_table(
        "offers",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("company_id", sa.Integer(), nullable=False),
        sa.Column("titre", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("missions", sa.Text(), nullable=True),
        sa.Column("lieu", sa.String(length=255), nullable=False),
        sa.Column("wilaya", sa.String(length=100), nullable=False),
        sa.Column("duree", sa.String(length=100), nullable=False),
        sa.Column("date_limite", sa.Date(), nullable=False),
        sa.Column("type_stage", sa.String(length=30), nullable=False),
        sa.Column("statut", sa.String(length=20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_offers_id"), "offers", ["id"], unique=False)
    op.create_index(op.f("ix_offers_company_id"), "offers", ["company_id"], unique=False)
    op.create_index(op.f("ix_offers_titre"), "offers", ["titre"], unique=False)
    op.create_index(op.f("ix_offers_wilaya"), "offers", ["wilaya"], unique=False)
    op.create_index(op.f("ix_offers_date_limite"), "offers", ["date_limite"], unique=False)
    op.create_index(op.f("ix_offers_type_stage"), "offers", ["type_stage"], unique=False)
    op.create_index(op.f("ix_offers_statut"), "offers", ["statut"], unique=False)

    op.create_table(
        "applications",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("student_id", sa.Integer(), nullable=False),
        sa.Column("offer_id", sa.Integer(), nullable=False),
        sa.Column("statut", sa.String(length=30), nullable=False),
        sa.Column("date_candidature", sa.DateTime(timezone=True), nullable=False),
        sa.Column("score_matching", sa.Float(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["offer_id"], ["offers.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["student_id"], ["students.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("student_id", "offer_id", name="uq_application_student_offer"),
    )
    op.create_index(op.f("ix_applications_id"), "applications", ["id"], unique=False)
    op.create_index(op.f("ix_applications_student_id"), "applications", ["student_id"], unique=False)
    op.create_index(op.f("ix_applications_offer_id"), "applications", ["offer_id"], unique=False)
    op.create_index(op.f("ix_applications_statut"), "applications", ["statut"], unique=False)
    op.create_index(
        op.f("ix_applications_date_candidature"), "applications", ["date_candidature"], unique=False
    )

    op.create_table(
        "application_status_history",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("application_id", sa.Integer(), nullable=False),
        sa.Column("from_status", sa.String(length=30), nullable=True),
        sa.Column("to_status", sa.String(length=30), nullable=False),
        sa.Column("changed_by_user_id", sa.Integer(), nullable=True),
        sa.Column("note", sa.Text(), nullable=True),
        sa.Column("changed_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["application_id"], ["applications.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["changed_by_user_id"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_application_status_history_id"), "application_status_history", ["id"], unique=False
    )
    op.create_index(
        op.f("ix_application_status_history_application_id"),
        "application_status_history",
        ["application_id"],
        unique=False,
    )

    op.create_table(
        "student_projects",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("student_id", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("technologies", json_type, nullable=False),
        sa.Column("project_type", sa.String(length=80), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=True),
        sa.Column("end_date", sa.Date(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["student_id"], ["students.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_student_projects_id"), "student_projects", ["id"], unique=False)
    op.create_index(
        op.f("ix_student_projects_student_id"), "student_projects", ["student_id"], unique=False
    )

    op.create_table(
        "student_experiences",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("student_id", sa.Integer(), nullable=False),
        sa.Column("position", sa.String(length=200), nullable=False),
        sa.Column("organization", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=True),
        sa.Column("end_date", sa.Date(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["student_id"], ["students.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_student_experiences_id"), "student_experiences", ["id"], unique=False)
    op.create_index(
        op.f("ix_student_experiences_student_id"),
        "student_experiences",
        ["student_id"],
        unique=False,
    )

    op.create_table(
        "student_skills",
        sa.Column("student_id", sa.Integer(), nullable=False),
        sa.Column("skill_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["skill_id"], ["skills.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["student_id"], ["students.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("student_id", "skill_id"),
    )

    op.create_table(
        "offer_skills",
        sa.Column("offer_id", sa.Integer(), nullable=False),
        sa.Column("skill_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["offer_id"], ["offers.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["skill_id"], ["skills.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("offer_id", "skill_id"),
    )

    op.create_table(
        "offer_universities",
        sa.Column("offer_id", sa.Integer(), nullable=False),
        sa.Column("university_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["offer_id"], ["offers.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["university_id"], ["universities.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("offer_id", "university_id"),
    )


def downgrade() -> None:
    op.drop_table("offer_universities")
    op.drop_table("offer_skills")
    op.drop_table("student_skills")
    op.drop_table("student_experiences")
    op.drop_table("student_projects")
    op.drop_table("application_status_history")
    op.drop_table("applications")
    op.drop_table("offers")
    op.drop_table("companies")
    op.drop_table("students")
    op.drop_table("github_cache")
    op.drop_table("skills")
    op.drop_table("specialities")
    op.drop_table("universities")
    op.drop_table("users")
