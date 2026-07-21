"""
Módulo de consultas para verificar y explorar los datos extraídos.
Contiene las funciones tipadas que operan sobre la base de datos a través de una Session.
"""

from typing import List, Tuple, Dict, Any
from sqlmodel import Session, select, func, col

from models import Libro, Categoria


def total_items(session: Session) -> int:
    # Envolvemos Libro.id con col()
    statement = select(func.count(col(Libro.id)))
    total = session.exec(statement).one()
    return total

def items_por_categoria(session: Session) -> List[Tuple[str, int]]:
    statement = (
        # Envolvemos Libro.id con col()
        select(Categoria.nombre, func.count(col(Libro.id)))
        .join(Libro)
        .group_by(Categoria.nombre)
        # Envolvemos Libro.id con col()
        .order_by(func.count(col(Libro.id)).desc())
    )
    resultados = session.exec(statement).all()
    return list(resultados)


def top_10_por_criterio(session: Session) -> List[Libro]:
    """
    Retorna los 10 ítems con el valor más alto en el campo precio.
    
    Criterio elegido: Precio. Se justifica porque permite conocer cuáles son los
    libros más costosos dentro del catálogo extraído, lo cual es útil para 
    análisis de mercado o distribución de precios.
    """
    statement = select(Libro).order_by(col(Libro.precio).desc()).limit(10)
    top_10 = session.exec(statement).all()
    return list(top_10)


def estadisticas(session: Session) -> Dict[str, Any]:
    """
    Retorna el promedio, el mínimo y el máximo del precio de los libros almacenados.
    Se eligió el precio por ser la variable numérica continua más representativa.
    """
    statement = select(
        func.avg(Libro.precio),
        func.min(Libro.precio),
        func.max(Libro.precio)
    )
    resultado = session.exec(statement).one()
    
    # Manejo seguro en caso de que la base de datos esté vacía (retorna None)
    promedio, minimo, maximo = resultado
    
    return {
        "precio_promedio": round(promedio, 2) if promedio else 0.0,
        "precio_minimo": minimo if minimo else 0.0,
        "precio_maximo": maximo if maximo else 0.0
    }