"""
Definición de los modelos de datos para el proyecto de web scraping usando SQLModel.
"""
from typing import Optional, List
from sqlmodel import Field, SQLModel, Relationship


class Categoria(SQLModel, table=True):
    """
    Entidad que agrupa los libros por categoría temática.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str = Field(unique=True, index=True)

    # Relación uno a muchos con Libro
    libros: List["Libro"] = Relationship(back_populates="categoria")


class Libro(SQLModel, table=True):
    """
    Entidad que representa un libro extraído del sitio web.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    titulo: str
    precio: float
    valoracion: int
    disponible: bool
    categoria_id: int = Field(foreign_key="categoria.id")
    url_detalle: Optional[str] = Field(default=None)

    # Relación muchos a uno con Categoria
    categoria: Optional[Categoria] = Relationship(back_populates="libros")