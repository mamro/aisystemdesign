from datetime import UTC, datetime
from uuid import UUID, uuid4

from fastapi import FastAPI, HTTPException, Response, status
from pydantic import BaseModel, Field

app = FastAPI(title="Knowledge Assistant API")


class DocumentIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    body: str = Field(min_length=1)


class DocumentOut(DocumentIn):
    id: UUID
    created_at: datetime


# Only in memory for now. Lesson 1.5 moves it to PostgreSQL.
documents: dict[UUID, DocumentOut] = {}


def find(document_id: UUID) -> DocumentOut:
    if document_id not in documents:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Document not found")
    return documents[document_id]


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/documents", status_code=status.HTTP_201_CREATED)
def create_document(data: DocumentIn, response: Response) -> DocumentOut:
    document = DocumentOut(id=uuid4(), created_at=datetime.now(UTC), **data.model_dump())
    documents[document.id] = document
    response.headers["Location"] = f"/documents/{document.id}"
    return document


@app.get("/documents")
def list_documents() -> list[DocumentOut]:
    return list(documents.values())


@app.get("/documents/{document_id}")
def read_document(document_id: UUID) -> DocumentOut:
    return find(document_id)


@app.delete("/documents/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(document_id: UUID) -> None:
    find(document_id)
    del documents[document_id]