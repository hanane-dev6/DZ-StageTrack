"""REST API v1 router aggregation."""

from fastapi import APIRouter

from app.api.v1 import (
    applications,
    auth,
    companies,
    dashboard,
    github,
    offers,
    skills,
    students,
    universities,
)

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(students.router)
api_router.include_router(companies.router)
api_router.include_router(offers.router)
api_router.include_router(applications.router)
api_router.include_router(skills.router)
api_router.include_router(universities.router)
api_router.include_router(github.router)
api_router.include_router(dashboard.router)
