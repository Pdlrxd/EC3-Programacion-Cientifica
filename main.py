"""
Punto de entrada principal del proyecto de web scraping.
Crea la base de datos, ejecuta la extracción y persistencia de datos (seed),
y finalmente ejecuta e imprime las consultas de verificación.
"""

import logging
from database import create_db_and_tables, get_session
from seed import seed_data
import queries

# Configuración básica de logging para separar la información en la terminal
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")


def ejecutar_consultas() -> None:
    """
    Abre una sesión de base de datos e imprime los resultados
    de las consultas de verificación requeridas.
    """
    logging.info("Iniciando la ejecución de consultas de verificación...")
    
    with get_session() as session:
        # Consulta 1: Total de ítems
        total = queries.total_items(session)
        print("\n" + "="*50)
        print(f"1. Total de libros almacenados: {total}")
        
        # Consulta 2: Ítems por categoría
        categorias = queries.items_por_categoria(session)
        print("-" * 50)
        print("2. Libros por categoría (Mostrando todas):")
        for categoria, cantidad in categorias:
            print(f"   - {categoria}: {cantidad} libros")
            
        # Consulta 3: Top 10 por criterio (Precio)
        top_10 = queries.top_10_por_criterio(session)
        print("-" * 50)
        print("3. Top 10 libros más caros:")
        for indice, libro in enumerate(top_10, start=1):
            # Recortamos el título a 45 caracteres para que la terminal se vea limpia
            titulo_corto = (libro.titulo[:45] + "...") if len(libro.titulo) > 45 else libro.titulo
            print(f"   {indice:2d}. £{libro.precio:.2f} - {titulo_corto}")
            
        # Consulta 4: Estadísticas descriptivas
        estadisticas_precio = queries.estadisticas(session)
        print("-" * 50)
        print("4. Estadísticas descriptivas del Precio:")
        print(f"   - Promedio: £{estadisticas_precio['precio_promedio']:.2f}")
        print(f"   - Mínimo:   £{estadisticas_precio['precio_minimo']:.2f}")
        print(f"   - Máximo:   £{estadisticas_precio['precio_maximo']:.2f}")
        print("="*50 + "\n")


def main() -> None:
    """
    Función principal que orquesta el flujo completo del proyecto.
    """
    # 1. Crear base de datos y tablas
    logging.info("Configurando la base de datos...")
    create_db_and_tables()
    
    # 2. Ejecutar el scraper y persistir los datos
    logging.info("Iniciando el proceso de seed (Scraping + Persistencia)...")
    seed_data()
    
    # 3. Ejecutar y mostrar las consultas
    ejecutar_consultas()


if __name__ == "__main__":
    main()