# Documentación técnica — Empleus AI

## 1. Visión técnica

La versión documentada es una aplicación web monolítica pequeña. Flask recibe las solicitudes HTTP, ejecuta funciones de Python, consulta o actualiza SQLite y renderiza páginas HTML mediante Jinja2.

## 2. Archivo principal: `app.py`

### 2.1 Importaciones

```python
from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from pathlib import Path
```

- `Flask`: crea la aplicación web.
- `render_template`: procesa plantillas HTML.
- `request`: permite leer datos enviados por formularios.
- `redirect` y `url_for`: redirigen a rutas de la aplicación.
- `flash`: envía mensajes temporales a la siguiente página.
- `sqlite3`: permite trabajar con SQLite.
- `Path`: construye rutas del sistema de archivos.

### 2.2 Configuración

`BASE_DIR` representa la carpeta donde está `app.py`. `DB_PATH` define el archivo `empleus.db` dentro de esa carpeta. La instancia `app` es la aplicación Flask. `secret_key` permite el uso de mensajes flash; el valor actual es fijo y solo es apropiado para la demostración local.

### 2.3 Conexión a la base de datos

La función `connect()` abre una conexión a SQLite y configura `sqlite3.Row` para poder acceder a las columnas por nombre, por ejemplo `offer['title']`.

### 2.4 Inicialización de la base de datos

La función `init_db()` ejecuta sentencias `CREATE TABLE IF NOT EXISTS` para crear las tablas `offers`, `candidates` y `applications` si todavía no existen.

También comprueba si las tablas de ofertas y candidatos están vacías. Si lo están, agrega datos ficticios iniciales para facilitar la demostración.

## 3. Modelo de datos

### 3.1 Tabla `offers`

| Campo | Tipo | Descripción |
|---|---|---|
| `id` | INTEGER | Identificador principal autoincremental |
| `title` | TEXT | Nombre del cargo; obligatorio |
| `company` | TEXT | Empresa que publica; obligatorio |
| `location` | TEXT | Ubicación o indicación de remoto; obligatorio |
| `modality` | TEXT | Modalidad laboral; obligatorio |
| `description` | TEXT | Descripción de la vacante; obligatorio |
| `skills` | TEXT | Habilidades separadas por comas; obligatorio |
| `created_at` | TEXT | Fecha y hora generada por SQLite |

### 3.2 Tabla `candidates`

| Campo | Tipo | Descripción |
|---|---|---|
| `id` | INTEGER | Identificador principal autoincremental |
| `name` | TEXT | Nombre del candidato; obligatorio |
| `email` | TEXT | Correo electrónico; obligatorio |
| `skills` | TEXT | Habilidades separadas por comas; obligatorio |

### 3.3 Tabla `applications`

| Campo | Tipo | Descripción |
|---|---|---|
| `id` | INTEGER | Identificador principal autoincremental |
| `offer_id` | INTEGER | Referencia a `offers.id` |
| `candidate_id` | INTEGER | Referencia a `candidates.id` |
| `created_at` | TEXT | Fecha y hora generada por SQLite |

La restricción `UNIQUE(offer_id, candidate_id)` impide que un candidato registre más de una postulación para la misma oferta. Las columnas `offer_id` y `candidate_id` se declaran como claves foráneas en el esquema.

### 3.4 Relaciones

- Una oferta puede tener varias postulaciones.
- Un candidato puede tener varias postulaciones.
- `applications` funciona como tabla intermedia entre ofertas y candidatos.
- La relación entre ofertas y candidatos es de muchos a muchos a través de postulaciones.

Representación conceptual:

```text
offers (1) -------- (N) applications (N) -------- (1) candidates
```

## 4. Lógica de coincidencia de habilidades

La función `get_matches(offer, candidates)` realiza estos pasos:

1. Lee las habilidades de la oferta desde el campo `skills`.
2. Divide el texto usando la coma como separador.
3. Elimina espacios al inicio y al final y convierte cada habilidad a minúsculas.
4. Repite el proceso con las habilidades de cada candidato.
5. Calcula la intersección de ambos conjuntos para obtener las habilidades compartidas.
6. Calcula el porcentaje con la fórmula:

```text
porcentaje = (cantidad de habilidades compartidas / cantidad de habilidades requeridas) * 100
```

7. Redondea el resultado y ordena los candidatos de mayor a menor porcentaje.

**Ejemplo:** si una oferta requiere `Python, Flask, SQL` y un candidato tiene `Python, SQL, Git`, comparte dos de tres habilidades. Su coincidencia será aproximadamente `67%`.

Este método compara texto normalizado, no comprende sinónimos, niveles de experiencia, contexto, años de trabajo ni calidad de las competencias. No es inteligencia artificial.

## 5. Rutas HTTP

| Método | Ruta | Función | Propósito |
|---|---|---|---|
| GET | `/` | `dashboard()` | Mostrar panel, ofertas y estadísticas |
| POST | `/ofertas/nueva` | `create_offer()` | Validar y guardar una oferta |
| GET | `/ofertas/<offer_id>` | `offer_detail()` | Mostrar una oferta, coincidencias y postulaciones |
| POST | `/ofertas/<offer_id>/postular` | `apply()` | Registrar una postulación |
| GET | `/candidatos` | `candidates_page()` | Mostrar candidatos |
| POST | `/candidatos/nuevo` | `create_candidate()` | Validar y guardar un candidato |
| GET | `/salud` | `health()` | Comprobar estado de la aplicación |

## 6. Descripción de las funciones de ruta

### `dashboard()`

Consulta todas las ofertas ordenadas por identificador descendente, cuenta candidatos y postulaciones, y recupera las cinco postulaciones más recientes mediante un `JOIN` entre las tres tablas. Envía los resultados a `dashboard.html`.

### `create_offer()`

Lee los seis campos del formulario, elimina espacios sobrantes y comprueba que todos tengan contenido. Si falta alguno, genera un mensaje de error. Si están completos, ejecuta un `INSERT` parametrizado en `offers` y redirige al panel.

### `offer_detail(offer_id)`

Busca la oferta solicitada, consulta candidatos y recupera las postulaciones relacionadas con esa oferta. Si la oferta no existe, muestra un mensaje y vuelve al panel. Si existe, calcula las coincidencias y renderiza `offer.html`.

### `apply(offer_id)`

Obtiene el identificador del candidato enviado por el formulario. Comprueba que existan tanto la oferta como el candidato. Después intenta insertar la postulación. Si la restricción de unicidad detecta un duplicado, captura `sqlite3.IntegrityError` y muestra un mensaje.

### `candidates_page()`

Consulta los candidatos ordenados por nombre y renderiza `candidates.html`.

### `create_candidate()`

Lee nombre, correo y habilidades. Comprueba que no estén vacíos y, si pasan la validación básica, guarda el perfil mediante una sentencia `INSERT` parametrizada.

### `health()`

Devuelve un objeto JSON que informa que el servicio está activo y que usa SQLite.

## 7. Plantillas HTML y Jinja2

- `base.html`: estructura común, navegación, mensajes flash, contenedor y pie de página. Las demás páginas heredan de esta plantilla.
- `dashboard.html`: presenta el panel, estadísticas, tarjetas de ofertas y formulario de publicación.
- `offer.html`: presenta el detalle de una vacante, los perfiles sugeridos y las postulaciones.
- `candidates.html`: presenta el listado de candidatos y el formulario de registro.

Jinja2 permite insertar valores dinámicos con `{{ ... }}`, ejecutar ciclos con `{% for ... %}` y condiciones con `{% if ... %}`. `url_for()` genera direcciones a partir del nombre de las funciones de ruta.

## 8. Hoja de estilos `static/style.css`

El CSS define variables de color en `:root`, estilos generales, navegación, hero, botones, tarjetas, formularios, paneles y pie de página. Utiliza las fuentes DM Sans y Manrope importadas desde Google Fonts.

Las reglas `@media` adaptan las columnas y tamaños para pantallas de tabletas (hasta 800 px) y móviles (hasta 560 px). Si no hay conexión a internet, las fuentes externas pueden no cargar y el navegador utilizará las fuentes alternativas indicadas.

## 9. Seguridad y buenas prácticas presentes

- Las consultas SQL que reciben datos de formularios utilizan parámetros `?` en lugar de concatenar directamente el texto recibido.
- Se valida que los campos requeridos no estén vacíos.
- Las plantillas de Flask/Jinja2 escapan por defecto los valores insertados en HTML.
- Se controla la duplicación de postulaciones mediante una restricción de base de datos.

## 10. Aspectos técnicos por mejorar antes de producción

- Cambiar la clave secreta fija por una variable de entorno aleatoria.
- Desactivar `debug=True` fuera del entorno local.
- Añadir validaciones de negocio y manejo centralizado de errores.
- Habilitar y verificar explícitamente las claves foráneas de SQLite en cada conexión si se requiere integridad referencial estricta.
- Incorporar autenticación, autorización, protección CSRF y limitación de solicitudes.
- Validar y normalizar correos y habilidades; evitar duplicados de perfiles cuando corresponda.
- Separar la lógica de negocio y el acceso a datos en módulos independientes.
- Crear migraciones y pruebas automatizadas.
- Definir políticas de privacidad, consentimiento, retención y eliminación de datos.

## 11. Migración futura a PostgreSQL

Para migrar se debe definir el esquema equivalente en PostgreSQL, instalar un controlador como `psycopg`, configurar credenciales mediante variables de entorno y adaptar la capa de conexión y las diferencias SQL. La versión actual no se conecta a PostgreSQL; usa SQLite directamente mediante `sqlite3`.

## Agentes inteligentes añadidos

La aplicación incorpora `ProfileAnalyzerAgent` y `TalentMatchingAgent`. Sus responsabilidades, rutas de acceso, cálculo y limitaciones están descritos en `05_AGENTES_INTELIGENTES.md`. El análisis es local y basado en reglas; no utiliza un LLM ni una API externa.

Para ejecutar las pruebas unitarias de los agentes desde la carpeta del proyecto:

```powershell
python -m unittest discover -s tests -v
```
