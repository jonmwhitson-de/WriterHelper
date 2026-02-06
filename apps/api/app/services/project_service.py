"""Project service for business logic."""

from datetime import datetime

from sqlmodel import Session, func, select

from app.models.document import Document
from app.models.lore import LoreEntry
from app.models.project import (
    Project,
    ProjectCreate,
    ProjectStats,
    ProjectUpdate,
)


class ProjectService:
    """Service for project operations."""

    def __init__(self, session: Session):
        self.session = session

    def list_projects(self) -> list[Project]:
        """List all projects."""
        statement = select(Project).order_by(Project.updated_at.desc())
        return list(self.session.exec(statement).all())

    def get_project(self, project_id: str) -> Project | None:
        """Get a project by ID."""
        return self.session.get(Project, project_id)

    def create_project(self, data: ProjectCreate) -> Project:
        """Create a new project."""
        project = Project.model_validate(data)
        self.session.add(project)
        self.session.commit()
        self.session.refresh(project)
        return project

    def update_project(self, project_id: str, data: ProjectUpdate) -> Project | None:
        """Update an existing project."""
        project = self.session.get(Project, project_id)
        if not project:
            return None

        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(project, key, value)

        project.updated_at = datetime.utcnow()
        self.session.add(project)
        self.session.commit()
        self.session.refresh(project)
        return project

    def delete_project(self, project_id: str) -> bool:
        """Delete a project and all its contents."""
        project = self.session.get(Project, project_id)
        if not project:
            return False

        self.session.delete(project)
        self.session.commit()
        return True

    def get_project_stats(self, project_id: str) -> ProjectStats | None:
        """Get statistics for a project."""
        project = self.session.get(Project, project_id)
        if not project:
            return None

        # Count documents
        doc_count = self.session.exec(
            select(func.count(Document.id)).where(
                Document.project_id == project_id,
                Document.is_folder == False,
            )
        ).one()

        # Count lore entries
        lore_count = self.session.exec(
            select(func.count(LoreEntry.id)).where(
                LoreEntry.project_id == project_id
            )
        ).one()

        # Sum word counts
        total_words = self.session.exec(
            select(func.sum(Document.word_count)).where(
                Document.project_id == project_id
            )
        ).one() or 0

        return ProjectStats(
            id=project.id,
            name=project.name,
            document_count=doc_count,
            lore_count=lore_count,
            total_word_count=total_words,
        )
