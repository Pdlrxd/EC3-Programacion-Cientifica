# Proyecto EC3: Web Scraping con Selenium y SQLModel

## Descripción del Proyecto
Este proyecto automatiza la navegación web y la extracción de información (web scraping) del sitio [Books to Scrape](https://books.toscrape.com) utilizando **Selenium WebDriver**. Los datos extraídos (título, precio, valoración, disponibilidad, categoría y URL) se almacenan en una base de datos relacional SQLite construida con **SQLModel**.

El flujo de trabajo garantiza la extracción de al menos 50 ítems navegando automáticamente por las diferentes categorías y gestionando la paginación del sitio, asegurando además la idempotencia en la persistencia de los datos.

## Estructura del Proyecto
El código sigue una estricta separación de responsabilidades:

* `models.py`: Define las entidades `Categoria` y `Libro` utilizando SQLModel.
* `database.py`: Configura el motor de la base de datos (SQLite) y la gestión de sesiones.
* `scraper.py`: Contiene toda la lógica de Selenium (navegación explícita, esperas con `WebDriverWait` y manejo de errores). Retorna estructuras de datos puras.
* `seed.py`: Llama al scraper y persiste los datos en la base de datos de forma idempotente.
* `queries.py`: Contiene funciones tipadas para verificar y consultar los datos almacenados.
* `main.py`: Punto de entrada del programa. Orquesta la creación de tablas, la persistencia y ejecuta las consultas.
* `requirements.txt`: Lista de dependencias del proyecto.

## Requisitos Previos
* Python 3.9 o superior instalado en tu sistema.
* Google Chrome instalado (el proyecto utiliza `webdriver-manager` para gestionar automáticamente el driver necesario).

## Instrucciones de Instalación y Ejecución

**1. Clonar el repositorio**
Descarga o clona este repositorio en tu máquina local.
.

**2. Crear y activar un entorno virtual (Recomendado)**
```bash
# En Windows
python -m venv env
.\env\Scripts\activate

# En macOS/Linux
python3 -m venv env
source env/bin/activate
```

**3. Instalar las dependencias**
Instala las librerías requeridas ejecutando:

```bash
pip install -r requirements.txt
```

**4. Ejecutar el proyecto**
Para correr el flujo completo (creación de la BD, scraping, persistencia y consultas), ejecuta el archivo principal:

```bash
python main.py
```

Verás en la terminal el progreso de la navegación y, al finalizar, el resultado de las consultas de verificación estadística.

## Calidad de Código
El proyecto cumple con los estándares PEP 8, utiliza tipado estático y contiene docstrings en todas sus funciones públicas. Para verificar la calidad del código y la ausencia de advertencias, se utiliza el linter Ruff.

Puedes correr el análisis ejecutando:

```bash
ruff check
```