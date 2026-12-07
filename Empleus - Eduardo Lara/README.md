# Empleus AI — demo local en Python

Prototipo académico de plataforma de empleo: panel de ofertas, publicación de vacantes, registro de candidatos, postulaciones y sugerencias de coincidencia por habilidades.

## Requisitos
- Windows 10/11
- Python 3.10 o superior
- Visual Studio Code (opcional, recomendado)

No requiere PostgreSQL ni Docker para esta demostración. Usa SQLite y crea `empleus.db` automáticamente al iniciar.

## Ejecutar
1. Extrae la carpeta del ZIP.
2. Abre la carpeta `Empleus_Python` en VS Code.
3. Haz doble clic en `INICIAR.bat`, o desde la terminal ejecuta:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

4. Abre http://127.0.0.1:5000
5. Para detener, vuelve a la terminal y presiona `Ctrl+C`.

Si PowerShell bloquea la activación del entorno, usa `INICIAR.bat` o ejecuta `Set-ExecutionPolicy -Scope Process Bypass` en esa terminal.

## Incluye
- Dashboard con estadísticas
- Ofertas de ejemplo y formulario para publicar ofertas
- Registro de candidatos
- Vista de oferta y registro de postulación
- Coincidencia demostrativa por habilidades compartidas
- Endpoint de comprobación: `/salud`

## Alcance y límites
Los candidatos y ofertas iniciales son datos ficticios. La coincidencia es una regla transparente de porcentaje de habilidades coincidentes; no es un modelo de IA ni una recomendación definitiva de contratación. Incluye login con roles, pero no carga de hojas de vida ni despliegue productivo. No usar datos personales reales en esta demo.

## PostgreSQL más adelante
SQLite se eligió para que la demo corra sin instalar ni configurar un servidor. El modelo es pequeño y puede migrarse a PostgreSQL cuando el proyecto requiera despliegue o trabajo multiusuario.


## Agentes inteligentes incluidos

El proyecto incorpora dos agentes locales basados en reglas y análisis de habilidades:

1. **Analizador de perfiles:** entra en Candidatos y pulsa "Analizar perfil con IA". Detecta habilidades declaradas, compara el perfil con vacantes y sugiere conocimientos por fortalecer.
2. **Selección y compatibilidad:** abre una oferta para ver un ranking de candidatos, el porcentaje de coincidencia, las habilidades compartidas y las faltantes.

No requieren API keys ni conexión a internet para funcionar (excepto la carga opcional de Google Fonts del CSS). No son modelos generativos ni leen archivos de hoja de vida todavía. Consulta `docs/05_AGENTES_INTELIGENTES.md` para la explicación técnica y sus límites.


## Login y roles

Todas las páginas requieren iniciar sesión (`/login`). Las contraseñas se guardan con hash (Werkzeug), nunca en texto plano.

| Rol | Qué puede hacer |
|---|---|
| **Administrador** | Panel `/admin`: ver usuarios, cambiar roles, eliminar usuarios y ofertas, registrar candidatos. |
| **Empleador** | Panel `/empleador`: publicar ofertas, ver el ranking de candidatos y las postulaciones de **sus** ofertas, eliminarlas. |
| **Candidato** | Panel `/candidato`: editar sus habilidades, ver sus postulaciones, postularse y analizar **su** perfil con IA. |

Cuentas de prueba (se crean solas la primera vez):

- admin@empleus.demo / Admin123*
- empleador@empleus.demo / Empleador123*
- camila.demo@example.com / Candidato123*

Las cuentas nuevas se crean en `/registro` solo como candidato o empleador; el rol de administrador solo lo asigna otro administrador. Antes de un uso real, cambia las cuentas demo y define la variable de entorno `EMPLEUS_SECRET_KEY`.
