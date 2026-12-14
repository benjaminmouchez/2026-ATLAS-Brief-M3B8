"""
Modèles ORM SQLAlchemy 2.0 — Brief 8 (Module 3 : Pipeline Médical Médaillon & RAG Hybride).
==========================================================================================
Couche GOLD dans PostgreSQL + pgvector :
  1. Schéma en Étoile (Kimball) :
     - `dim_patients`      : Patients pseudonymisés (SHA-256 salé — ZERO nom/prénom/nationalité)
     - `dim_laboratoires`  : Laboratoires européens sources (audit qualité uniquement)
     - `fact_analyses`     : Faits cliniques standardisés + cible `alerte_clinique` (0/1)
  2. Base Documentaire Vectorielle (RAG) :
     - `med_sop_documents` : Métadonnées des protocoles médicaux (SOP-MED-01..03)
     - `med_sop_chunks`    : Chunks + vecteurs pgvector (384 dim) + index HNSW
"""

from __future__ import annotations

import os

from pgvector.sqlalchemy import Vector
from sqlalchemy import Float, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://med_admin:med_secure_pwd_2026@localhost:5434/iatos_med_rag",
)
EMBEDDING_MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
EMBEDDING_DIM = 384


class MedBase(DeclarativeBase):
    pass


# ---------------------------------------------------------------------------
# 1. Schéma en Étoile (Dimensions + Table de Faits)
# ---------------------------------------------------------------------------
class DimPatient(MedBase):
    """Dimension Patient strictement pseudonymisée (Art. 9 RGPD : aucun nom/prénom/nationalité)."""

    __tablename__ = "dim_patients"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    patient_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    genre: Mapped[str] = mapped_column(String(10), nullable=False)  # H, F, INCONNU
    age: Mapped[int] = mapped_column(Integer, nullable=False)
    tranche_age: Mapped[str] = mapped_column(String(20), nullable=False)

    analyses: Mapped[list["FactAnalyse"]] = relationship(
        back_populates="patient", cascade="all, delete-orphan"
    )


class DimLaboratoire(MedBase):
    """Dimension Laboratoire (réservée à la traçabilité technique et l'audit qualité, hors Vue IA)."""

    __tablename__ = "dim_laboratoires"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    code_labo: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    pays_origine: Mapped[str] = mapped_column(String(50), nullable=False)
    unites_brutes: Mapped[str] = mapped_column(String(80), nullable=False)

    analyses: Mapped[list["FactAnalyse"]] = relationship(back_populates="laboratoire")


class FactAnalyse(MedBase):
    """Table de faits cliniques standardisés (3 visites par patient) + cible ML `alerte_clinique`."""

    __tablename__ = "fact_analyses"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(
        ForeignKey("dim_patients.id", ondelete="CASCADE"), nullable=False
    )
    labo_id: Mapped[int] = mapped_column(
        ForeignKey("dim_laboratoires.id"), nullable=False
    )
    date_analyse: Mapped[str] = mapped_column(String(10), nullable=False)
    taille_cm: Mapped[float] = mapped_column(Float, nullable=False)
    poids_kg: Mapped[float] = mapped_column(Float, nullable=False)
    imc: Mapped[float] = mapped_column(Float, nullable=False)
    glycemie_g_l: Mapped[float] = mapped_column(Float, nullable=False)
    tension_systolique_mmhg: Mapped[float] = mapped_column(Float, nullable=False)
    hemoglobine_g_dl: Mapped[float] = mapped_column(Float, nullable=False)
    anomalie_multivariee: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    alerte_clinique: Mapped[int] = mapped_column(Integer, nullable=False)

    patient: Mapped["DimPatient"] = relationship(back_populates="analyses")
    laboratoire: Mapped["DimLaboratoire"] = relationship(back_populates="analyses")


# ---------------------------------------------------------------------------
# 2. Base Documentaire Vectorielle (Protocoles Médicaux SOP + pgvector HNSW)
# ---------------------------------------------------------------------------
class MedSOPDocument(MedBase):
    """Métadonnées des protocoles médicaux (SOP-MED-01 à SOP-MED-03)."""

    __tablename__ = "med_sop_documents"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    code_sop: Mapped[str] = mapped_column(String(30), unique=True, nullable=False)
    titre: Mapped[str] = mapped_column(String(200), nullable=False)
    categorie: Mapped[str] = mapped_column(String(50), nullable=False)
    statut: Mapped[str] = mapped_column(String(20), nullable=False, default="VALIDE")
    version: Mapped[str] = mapped_column(String(20), nullable=False, default="2026.1")
    date_effet: Mapped[str] = mapped_column(String(20), nullable=False, default="2026-01-15")

    chunks: Mapped[list["MedSOPChunk"]] = relationship(
        back_populates="document", cascade="all, delete-orphan"
    )


class MedSOPChunk(MedBase):
    """Chunks des protocoles médicaux + vecteur pgvector (384 dim) + index HNSW."""

    __tablename__ = "med_sop_chunks"
    __table_args__ = (
        Index(
            "idx_med_sop_chunks_embedding_hnsw",
            "embedding",
            postgresql_using="hnsw",
            postgresql_with={"m": 16, "ef_construction": 64},
            postgresql_ops={"embedding": "vector_cosine_ops"},
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    sop_id: Mapped[int] = mapped_column(
        ForeignKey("med_sop_documents.id", ondelete="CASCADE"), nullable=False
    )
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    article_titre: Mapped[str] = mapped_column(String(200), nullable=False)
    contenu: Mapped[str] = mapped_column(Text, nullable=False)
    embedding: Mapped[list[float]] = mapped_column(Vector(EMBEDDING_DIM), nullable=False)

    document: Mapped["MedSOPDocument"] = relationship(back_populates="chunks")
