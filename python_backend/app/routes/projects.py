from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List
from app.db.base import get_db
from app.db.models import Project, User
from app.schemas.project import (
    ProjectResponse,
    ProjectCreate,
    ProjectUpdate,
)
from app.routes.auth import get_current_user
from app.utils.exceptions import NotFoundError
from app.core.logging import get_logger

router = APIRouter(prefix="/api/v1/projects", tags=["projects"])
logger = get_logger(__name__)


@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(
    project_data: ProjectCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProjectResponse:
    """Create a new project"""
    project = Project(
        name=project_data.name,
        description=project_data.description or "",
        user_id=current_user.id,
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    
    logger.info(f"Project created: {project.id} by user {current_user.id}")
    return ProjectResponse.from_orm(project)


@router.get("", response_model=List[ProjectResponse])
async def list_projects(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 50,
) -> List[ProjectResponse]:
    """List user's projects"""
    projects = (
        db.query(Project)
        .filter(Project.user_id == current_user.id)
        .offset(skip)
        .limit(limit)
        .all()
    )
    return [ProjectResponse.from_orm(p) for p in projects]


@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProjectResponse:
    """Get project details"""
    project = (
        db.query(Project)
        .filter(
            Project.id == project_id,
            Project.user_id == current_user.id,
        )
        .first()
    )
    
    if not project:
        raise NotFoundError("Project")
    
    return ProjectResponse.from_orm(project)


@router.patch("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: str,
    project_data: ProjectUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProjectResponse:
    """Update project"""
    project = (
        db.query(Project)
        .filter(
            Project.id == project_id,
            Project.user_id == current_user.id,
        )
        .first()
    )
    
    if not project:
        raise NotFoundError("Project")
    
    if project_data.name:
        project.name = project_data.name
    if project_data.description is not None:
        project.description = project_data.description
    
    db.add(project)
    db.commit()
    db.refresh(project)
    
    logger.info(f"Project updated: {project.id}")
    return ProjectResponse.from_orm(project)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete project"""
    project = (
        db.query(Project)
        .filter(
            Project.id == project_id,
            Project.user_id == current_user.id,
        )
        .first()
    )
    
    if not project:
        raise NotFoundError("Project")
    
    db.delete(project)
    db.commit()
    
    logger.info(f"Project deleted: {project_id}")
