# Agentes inteligentes de Empleus AI

## Resumen

Esta versión incorpora dos agentes locales implementados en Python. No necesitan conexión a servicios externos ni claves API. Son agentes demostrativos basados en reglas explícitas y comparación de datos.

## Agente 1: Analizador de perfiles

**Archivo:** `agents/profile_analyzer.py`  
**Clase:** `ProfileAnalyzerAgent`

### Función
Analiza las habilidades que el candidato registró en su perfil. Normaliza un catálogo básico de habilidades, compara el perfil con las vacantes disponibles y presenta:
- Habilidades detectadas.
- Fortalezas del perfil.
- Hasta tres vacantes con mayor coincidencia.
- Habilidades que podrían desarrollarse para acercarse a las vacantes.

### Cómo se utiliza
En la sección **Candidatos**, pulsa **Analizar perfil con IA**. La aplicación abre la vista de análisis del candidato.

### Límites
El prototipo analiza el campo de habilidades escrito en el formulario. Todavía no lee archivos PDF/DOCX ni interpreta hojas de vida completas, experiencia laboral o formación académica.

## Agente 2: Selección y compatibilidad

**Archivo:** `agents/talent_matcher.py`  
**Clase:** `TalentMatchingAgent`

### Función
Cuando se abre una vacante, compara los requisitos de habilidades de la oferta con las habilidades de cada candidato. Ordena los perfiles por porcentaje de coincidencia y muestra:
- Porcentaje de habilidades coincidentes.
- Habilidades que coinciden.
- Habilidades que faltan.
- Nivel orientativo: alta, media o inicial.
- Explicación del resultado.

### Cómo se utiliza
Abre una oferta desde el panel principal. En **Ranking de compatibilidad** se muestran los resultados del agente.

### Cálculo
El porcentaje es una proporción simple:

`(cantidad de habilidades coincidentes / cantidad de habilidades requeridas) * 100`

Cada habilidad tiene el mismo peso. El resultado no representa una probabilidad de contratación ni mide personalidad, calidad profesional o desempeño.

## Flujo de trabajo

1. La empresa registra una vacante con sus habilidades requeridas.
2. El candidato registra su perfil y sus habilidades.
3. El Agente 1 analiza el perfil y sugiere vacantes y habilidades por fortalecer.
4. El Agente 2 compara todos los perfiles con una vacante y genera un ranking explicable.
5. La persona responsable de selección revisa la información y toma la decisión final.

## Archivos modificados y añadidos

- `agents/__init__.py`: paquete de agentes.
- `agents/profile_analyzer.py`: primer agente.
- `agents/talent_matcher.py`: segundo agente.
- `app.py`: conexión de los agentes con las rutas Flask.
- `templates/profile_analysis.html`: pantalla de análisis individual.
- `templates/candidates.html`: acceso al análisis desde cada candidato.
- `templates/offer.html`: ranking y explicación de compatibilidad.
- `static/style.css`: estilos de resultados de los agentes.

## Consideraciones éticas y de seguridad

Los agentes son herramientas de apoyo. No deben rechazar ni contratar automáticamente a una persona. La selección debe incluir revisión humana, criterios relacionados con el puesto y validación de la información. No se deben utilizar atributos sensibles o protegidos para puntuar candidatos.
