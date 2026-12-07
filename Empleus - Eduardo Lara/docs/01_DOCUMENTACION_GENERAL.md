# Empleus AI — Documentación general del proyecto

**Tipo de documento:** Documentación académica y técnica  
**Versión:** 1.0 — Prototipo local  
**Tecnología de esta demostración:** Python, Flask, SQLite, HTML, CSS y Jinja2  
**Idioma:** Español

---

## 1. Presentación

Empleus AI es una propuesta de plataforma digital orientada a conectar personas que buscan empleo con empresas que necesitan talento. La aplicación busca centralizar la consulta de oportunidades laborales, el registro de perfiles y la gestión inicial de postulaciones.

Este paquete contiene un prototipo académico ejecutable localmente. Permite demostrar un flujo básico de publicación de vacantes, registro de candidatos, consulta de coincidencias por habilidades y registro de postulaciones.

> **Alcance real de esta versión:** aunque el nombre del proyecto incluye “AI” y la interfaz utiliza expresiones como “match inteligente”, el cálculo implementado actualmente es una comparación sencilla de palabras clave de habilidades. No utiliza un modelo de inteligencia artificial, aprendizaje automático ni toma decisiones autónomas de contratación.

## 2. Problema que aborda

En los procesos de búsqueda de empleo, la información de vacantes y perfiles puede encontrarse dispersa. Esto dificulta consultar oportunidades, comparar requisitos y llevar un registro sencillo de las postulaciones.

Empleus propone reunir en una misma aplicación información básica de empresas, ofertas y candidatos, y ofrecer una referencia inicial de compatibilidad entre habilidades solicitadas y habilidades registradas.

## 3. Objetivo general

Desarrollar un prototipo web de una plataforma de empleo que permita publicar ofertas laborales, registrar candidatos, consultar vacantes y registrar postulaciones, incluyendo una comparación demostrativa de habilidades.

## 4. Objetivos específicos

- Mostrar en un panel las ofertas disponibles y estadísticas básicas.
- Permitir que se publiquen vacantes con cargo, empresa, ubicación, modalidad, descripción y habilidades.
- Permitir registrar perfiles de candidatos con nombre, correo y habilidades.
- Calcular un porcentaje de coincidencia entre las habilidades de una vacante y las de cada candidato.
- Registrar postulaciones y evitar que un mismo candidato se postule dos veces a la misma oferta.
- Guardar los datos localmente para que permanezcan disponibles entre ejecuciones.

## 5. Usuarios previstos

- **Empresa o reclutador:** publica una oportunidad laboral y revisa perfiles sugeridos.
- **Candidato:** aparece como perfil registrado y puede ser asociado a una postulación desde la vista de una oferta.
- **Administrador o demostrador:** consulta el panel general y prueba los flujos del prototipo.

En esta versión no existen cuentas, contraseñas, roles ni sesiones individuales. Los perfiles se administran mediante los formularios públicos de la demostración.

## 6. Funcionalidades implementadas

### 6.1 Panel principal

La ruta `/` presenta las ofertas registradas, el número de candidatos, el número de postulaciones y una sección para crear nuevas ofertas.

### 6.2 Publicación de ofertas

El formulario solicita título del cargo, empresa, ubicación, modalidad, descripción y habilidades separadas por comas. El servidor valida que los campos requeridos estén diligenciados y guarda la información en SQLite.

### 6.3 Registro de candidatos

La sección `/candidatos` muestra los perfiles existentes y contiene un formulario para agregar nombre, correo electrónico y habilidades.

### 6.4 Detalle de oferta y coincidencias

La ruta `/ofertas/<id>` muestra la información de una vacante, los candidatos ordenados por porcentaje de coincidencia y las postulaciones registradas para esa oferta.

### 6.5 Registro de postulaciones

Desde el detalle de una oferta se puede registrar la postulación de un candidato. La base de datos tiene una restricción única para impedir duplicados de la combinación oferta-candidato.

### 6.6 Comprobación de estado

La ruta `/salud` devuelve una respuesta JSON para verificar que la aplicación está atendiendo solicitudes.

## 7. Tecnologías utilizadas

| Tecnología | Uso en el proyecto |
|---|---|
| Python | Lenguaje principal del servidor |
| Flask 3.1.1 | Framework web y manejo de rutas |
| SQLite | Base de datos local basada en archivo |
| HTML | Estructura de las páginas |
| CSS | Diseño visual y adaptación a pantallas |
| Jinja2 | Plantillas HTML dinámicas integradas con Flask |
| sqlite3 | Conexión y operaciones SQL desde Python |

## 8. Arquitectura general

La aplicación utiliza una arquitectura web sencilla basada en servidor:

1. El usuario abre una página desde el navegador.
2. El navegador solicita una ruta a la aplicación Flask.
3. Flask ejecuta la función asociada a esa ruta.
4. La función consulta o modifica los datos usando SQLite cuando es necesario.
5. Flask renderiza una plantilla Jinja2 con los datos obtenidos.
6. El navegador muestra el HTML y aplica los estilos CSS.

El flujo de escritura de formularios utiliza solicitudes HTTP `POST`. Las páginas de consulta utilizan solicitudes `GET`.

## 9. Estructura de carpetas

```text
Empleus_Python/
│
├── app.py                  # Aplicación Flask, rutas y lógica del prototipo
├── requirements.txt        # Dependencias de Python
├── INICIAR.bat             # Automatiza el entorno e inicia la aplicación
├── README.md               # Guía rápida de instalación y ejecución
├── empleus.db              # Se crea automáticamente al iniciar
│
├── static/
│   └── style.css           # Estilos visuales y responsive
│
├── templates/
│   ├── base.html           # Plantilla común y navegación
│   ├── dashboard.html      # Panel y publicación de ofertas
│   ├── offer.html          # Detalle, coincidencias y postulaciones
│   └── candidates.html     # Listado y registro de candidatos
│
└── docs/
    ├── 01_DOCUMENTACION_GENERAL.md
    ├── 02_MANUAL_DE_INSTALACION_Y_USUARIO.md
    ├── 03_DOCUMENTACION_TECNICA.md
    └── 04_PRUEBAS_Y_LIMITACIONES.md
```

## 10. Beneficios esperados

- Reúne información básica de vacantes y candidatos.
- Facilita la demostración de un flujo de selección inicial.
- Permite revisar coincidencias de habilidades de forma transparente.
- Sirve como base para ampliar el sistema con autenticación, PostgreSQL y servicios de IA reales.

## 11. Alcance y exclusiones

El prototipo no incluye autenticación, recuperación de contraseña, gestión de empresas con cuentas independientes, carga de hojas de vida, envío de correos, filtros avanzados, entrevistas, estados de selección, integración con servicios externos ni un modelo de IA real.

No debe utilizarse para procesos reales de contratación ni para almacenar información personal sensible. Los datos incluidos inicialmente son ficticios y están destinados a demostración.

## 12. Evolución propuesta

Como siguientes etapas se propone:

1. Diseñar y documentar roles de candidato, empresa y administrador.
2. Incorporar autenticación segura y autorización por roles.
3. Migrar el almacenamiento de SQLite a PostgreSQL.
4. Separar la lógica en módulos o capas (rutas/controladores, servicios y acceso a datos).
5. Incorporar carga y análisis de hojas de vida con consentimiento del usuario.
6. Evaluar un modelo de IA para extraer habilidades y explicar recomendaciones, con supervisión humana y criterios transparentes.
7. Agregar pruebas automatizadas, auditoría, protección de datos y despliegue seguro.

## 13. Glosario

- **Vacante u oferta laboral:** oportunidad de trabajo publicada por una empresa.
- **Candidato:** persona cuyo perfil se registra para explorar oportunidades.
- **Habilidad:** conocimiento o competencia asociada a un perfil o a una oferta.
- **Postulación:** registro de un candidato interesado en una oferta.
- **Coincidencia (match):** porcentaje calculado a partir de habilidades compartidas.
- **Backend:** parte del sistema que procesa solicitudes y aplica la lógica de la aplicación.
- **Frontend:** interfaz que utiliza la persona desde el navegador.
- **Ruta:** dirección HTTP que ejecuta una función del servidor.
- **Base de datos:** sistema donde se almacenan los registros.
- **Plantilla:** archivo HTML que Flask completa con información dinámica.
