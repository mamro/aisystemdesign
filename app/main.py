from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import Depends, FastAPI, HTTPException, Response, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_session
from app.models import Document, Organization

app = FastAPI(title="Knowledge Assistant API")

DEMO_ORG = "Harbor & Pine"


class DocumentIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    body: str = Field(min_length=1)


class DocumentOut(DocumentIn):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime


SessionDep = Annotated[Session, Depends(get_session)]


def current_org(session: SessionDep) -> UUID:
    """Until login arrives in Module 4, every request belongs to the demo organization."""
    return session.scalars(select(Organization.id).where(Organization.name == DEMO_ORG)).one()


OrgDep = Annotated[UUID, Depends(current_org)]


def find(session: Session, org_id: UUID, document_id: UUID) -> Document:
    query = select(Document).where(Document.id == document_id, Document.org_id == org_id)
    document = session.scalars(query).one_or_none()
    if document is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Document not found")
    return document


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/documents", status_code=status.HTTP_201_CREATED, response_model=DocumentOut)
def create_document(
    data: DocumentIn, response: Response, session: SessionDep, org_id: OrgDep
) -> Document:
    document = Document(org_id=org_id, **data.model_dump())
    session.add(document)
    session.commit()
    response.headers["Location"] = f"/documents/{document.id}"
    return document


@app.get("/documents", response_model=list[DocumentOut])
def list_documents(session: SessionDep, org_id: OrgDep) -> list[Document]:
    query = select(Document).where(Document.org_id == org_id).order_by(Document.created_at)
    return list(session.scalars(query))


@app.get("/documents/{document_id}", response_model=DocumentOut)
def read_document(document_id: UUID, session: SessionDep, org_id: OrgDep) -> Document:
    return find(session, org_id, document_id)


@app.delete("/documents/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(document_id: UUID, session: SessionDep, org_id: OrgDep) -> None:
    session.delete(find(session, org_id, document_id))
    session.commit()