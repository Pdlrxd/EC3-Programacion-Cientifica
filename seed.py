"""
Módulo encargado de poblar la base de datos con los datos extraídos por el scraper.
Implementa lógica para garantizar la idempotencia del proceso.
"""

import logging
from sqlmodel import select

from database import get_session
from models import Categoria, Libro
from scraper import scrape_books

# Configuración básica de logging
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")


def seed_data() -> None:
    """
    Ejecuta el scraper para obtener los datos y los persiste en la base de datos.
    Verifica si las categorías y libros ya existen para evitar duplicados.
    """
    logging.info("Iniciando la extracción de datos con Selenium...")
    
    # 1. Llamada a la función del scraper (sin interactuar con BD aquí)
    datos_extraidos = scrape_books(min_items=50)
    
    if not datos_extraidos:
        logging.warning("El scraper no retornó datos. No hay nada que persistir.")
        return

    logging.info(f"Se obtuvieron {len(datos_extraidos)} ítems. Iniciando persistencia...")

    # 2. Uso del context manager para manejar la sesión de forma segura
    with get_session() as session:
        nuevos_libros_count = 0
        
        for item in datos_extraidos:
            # --- Manejo de la Categoría (Idempotencia) ---
            nombre_cat = item["categoria"]
            
            # Consultar si la categoría ya existe en la base de datos
            statement_categoria = select(Categoria).where(Categoria.nombre == nombre_cat)
            categoria_db = session.exec(statement_categoria).first()
            
            # Si no existe, la creamos y refrescamos para obtener su ID
            if not categoria_db:
                categoria_db = Categoria(nombre=nombre_cat)
                session.add(categoria_db)
                session.commit()
                session.refresh(categoria_db)

            # --- Manejo del Libro (Idempotencia) ---
            titulo_libro = item["titulo"]
            
            # Consultar si el libro ya existe usando su título como identificador
            statement_libro = select(Libro).where(Libro.titulo == titulo_libro)
            libro_db = session.exec(statement_libro).first()
            
            # Si el libro no existe en la BD, lo agregamos
            if not libro_db:
                nuevo_libro = Libro(
                    titulo=item["titulo"],
                    precio=item["precio"],
                    valoracion=item["valoracion"],
                    disponible=item["disponible"],
                    categoria_id=categoria_db.id,  # Vinculamos la clave foránea
                    url_detalle=item["url_detalle"]
                )
                session.add(nuevo_libro)
                nuevos_libros_count += 1
        
        # 3. Confirmar los cambios en bloque para los libros nuevos
        session.commit()
        logging.info(f"Persistencia completada. Se insertaron {nuevos_libros_count} libros nuevos en la base de datos.")

if __name__ == "__main__":
    # Permite ejecutar el seed de forma independiente para pruebas
    seed_data()