"""
Módulo de web scraping utilizando Selenium WebDriver.
Contiene la lógica de navegación, extracción de datos y manejo de errores.
"""

import time
import logging
from typing import List, Dict, Any

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from webdriver_manager.chrome import ChromeDriverManager

# Configuración básica de logging para registrar errores en consola
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")


def parse_rating(rating_class: str) -> int:
    """
    Convierte la clase CSS de valoración en texto a un número entero.
    """
    mapping = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
    for word in rating_class.split():
        if word in mapping:
            return mapping[word]
    return 0


def scrape_books(min_items: int = 50) -> List[Dict[str, Any]]:
    """
    Navega por el sitio 'Books to Scrape', extrae información de los libros
    y retorna una lista de diccionarios con los datos procesados.
    """
    # Configuración del driver usando webdriver-manager
    options = webdriver.ChromeOptions()
    # Ejecuta el navegador en modo headless si no necesitas verlo (opcional, aquí visible)
    # options.add_argument("--headless") 
    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()), options=options
    )
    wait = WebDriverWait(driver, timeout=10)
    
    libros_extraidos: List[Dict[str, Any]] = []

    try:
        # 1. Cargar la página de inicio (URL raíz)
        driver.get("https://books.toscrape.com/")
        logging.info("Página de inicio cargada con éxito.")

        # Obtener los nombres de las categorías del menú lateral para iterar sobre ellas.
        # Guardamos los nombres como texto para evitar excepciones de elementos obsoletos (StaleElement).
        category_elements = wait.until(
            EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, ".side_categories ul.nav-list > li > ul > li > a")
            )
        )
        category_names = [el.text.strip() for el in category_elements]

        for cat_name in category_names:
            if len(libros_extraidos) >= min_items:
                break

            # 2. Interacción explícita: Clic en la categoría del menú lateral
            cat_link = wait.until(EC.element_to_be_clickable((By.LINK_TEXT, cat_name)))
            cat_link.click()
            logging.info(f"Explorando la categoría: {cat_name}")

            # 3. Recorrer la paginación de la categoría seleccionada
            while len(libros_extraidos) < min_items:
                # Esperar a que los libros (product_pod) estén presentes en la vista
                books = wait.until(
                    EC.presence_of_all_elements_located(
                        (By.CSS_SELECTOR, "article.product_pod")
                    )
                )

                for book in books:
                    if len(libros_extraidos) >= min_items:
                        break

                    # Manejo de errores a nivel de ítem individual
                    try:
                        # Extraer título y URL
                        title_element = book.find_element(By.CSS_SELECTOR, "h3 > a")
                        titulo = title_element.get_attribute("title")
                        url_detalle = title_element.get_attribute("href")

                        # Extraer y formatear precio (quitando símbolos como £)
                        price_element = book.find_element(By.CSS_SELECTOR, ".price_color")
                        precio_str = price_element.text.replace("£", "").replace("Â", "")
                        precio = float(precio_str.strip())

                        # Extraer valoración
                        star_element = book.find_element(By.CSS_SELECTOR, "p.star-rating")
                        clase_rating = star_element.get_attribute("class") or ""
                        valoracion = parse_rating(clase_rating)

                        # Extraer disponibilidad
                        stock_element = book.find_element(
                            By.CSS_SELECTOR, ".instock.availability"
                        )
                        disponible = "in stock" in stock_element.text.lower()

                        # Almacenar en estructura pura de Python
                        libros_extraidos.append({
                            "titulo": titulo,
                            "precio": precio,
                            "valoracion": valoracion,
                            "disponible": disponible,
                            "categoria": cat_name,
                            "url_detalle": url_detalle
                        })
                        
                    except NoSuchElementException as e:
                        logging.error(f"Falta un elemento en el libro actual: {e}")
                        continue
                    except ValueError as e:
                        logging.error(f"Error procesando un valor del libro: {e}")
                        continue
                    except Exception as e:
                        logging.error(f"Error inesperado al extraer un libro: {e}")
                        continue

                if len(libros_extraidos) >= min_items:
                    break

                # Comprobar si hay botón "Next" para la paginación dentro de la categoría
                try:
                    next_button = driver.find_element(By.CSS_SELECTOR, "li.next > a")
                    # Cortesía al servidor: pausa breve entre páginas
                    time.sleep(1)
                    next_button.click()
                except NoSuchElementException:
                    # No hay más páginas en esta categoría, se rompe el ciclo y pasa a la siguiente
                    break

    except TimeoutException:
        logging.error("Tiempo de espera agotado al cargar elementos clave.")
    finally:
        # 4. Cierre limpio del navegador
        driver.quit()
        logging.info(f"Navegador cerrado. Se extrajeron {len(libros_extraidos)} ítems.")

    return libros_extraidos