from typing import Any, Optional
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, JSON
from pgvector.sqlalchemy import Vector


class Base(DeclarativeBase):
	pass


class Document(Base):
	__tablename__ = "documents"

	id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
	text: Mapped[str] = mapped_column(String, nullable=False)
	metadata: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
	embedding: Mapped[list[float]] = mapped_column(Vector(1536), nullable=False)
