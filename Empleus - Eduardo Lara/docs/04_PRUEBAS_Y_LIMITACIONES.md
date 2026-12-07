# Pruebas, criterios de aceptación y limitaciones — Empleus AI

## 1. Objetivo de las pruebas

Comprobar manualmente los flujos principales del prototipo: inicio, consulta del panel, creación de ofertas, registro de candidatos, cálculo de coincidencias y registro de postulaciones.

Este documento define casos de prueba sugeridos. No afirma que se haya ejecutado una batería automatizada en todos los equipos.

## 2. Casos de prueba manuales

| ID | Caso | Pasos | Resultado esperado |
|---|---|---|---|
| CP-01 | Inicio de aplicación | Ejecutar `INICIAR.bat` y abrir el navegador en el puerto 5000 | Flask inicia y muestra el panel |
| CP-02 | Datos de ejemplo | Iniciar por primera vez con una base nueva | Se insertan ofertas y candidatos ficticios iniciales |
| CP-03 | Consultar panel | Abrir `/` | Se muestran ofertas y conteos |
| CP-04 | Publicar oferta válida | Completar todos los campos del formulario | Se guarda la oferta y aparece en el panel |
| CP-05 | Publicar oferta incompleta | Dejar vacío un campo obligatorio y enviar | Se muestra un mensaje de validación |
| CP-06 | Consultar candidatos | Abrir `/candidatos` | Se muestra el listado de candidatos |
| CP-07 | Crear candidato válido | Completar nombre, correo y habilidades | Se guarda y aparece el candidato |
| CP-08 | Crear candidato incompleto | Enviar con un campo vacío | Se muestra un mensaje de error |
| CP-09 | Ver detalle | Abrir una oferta existente | Se muestran datos, coincidencias y postulaciones |
| CP-10 | Oferta inexistente | Solicitar un identificador de oferta que no exista | Se muestra aviso y se redirige al panel |
| CP-11 | Calcular coincidencia | Usar una oferta y candidato con habilidades compartidas | Se muestra el porcentaje esperado según la fórmula |
| CP-12 | Registrar postulación | Registrar un candidato en una oferta | Se agrega a la actividad de postulaciones |
| CP-13 | Evitar duplicado | Registrar de nuevo el mismo candidato para la misma oferta | Se muestra mensaje de duplicado |
| CP-14 | Estado del servicio | Abrir `/salud` | Se devuelve JSON con estado `ok` |
| CP-15 | Persistencia | Crear un registro, detener y volver a iniciar la aplicación | El registro permanece en `empleus.db` |

## 3. Criterios de aceptación de la demostración

La demostración se considera satisfactoria cuando:

- El servidor inicia en el equipo de demostración.
- El panel principal carga sin errores.
- Se pueden publicar ofertas y registrar candidatos.
- El detalle de una oferta muestra las coincidencias calculadas.
- Se puede registrar una postulación y se evita su duplicación.
- Los datos permanecen almacenados al reiniciar la aplicación.

## 4. Limitaciones conocidas

1. **No hay autenticación:** no se crean cuentas ni se inicia sesión.
2. **No hay separación de roles:** cualquier persona que acceda al prototipo puede utilizar los formularios disponibles.
3. **No hay IA real:** la coincidencia se calcula mediante intersección de cadenas de texto.
4. **No hay análisis de hojas de vida:** no se cargan ni procesan archivos PDF o DOCX.
5. **No hay PostgreSQL:** esta demostración usa un archivo SQLite local.
6. **No hay API REST pública completa:** Flask sirve páginas HTML y ofrece una ruta JSON sencilla de estado.
7. **No hay despliegue productivo:** el servidor de desarrollo de Flask y `debug=True` son para uso local.
8. **Datos de muestra:** los registros iniciales son ficticios y no deben interpretarse como candidatos reales.
9. **Validación limitada:** hay comprobaciones básicas de campos, pero no un sistema completo de validación y moderación.
10. **No hay pruebas automatizadas incluidas:** los casos de este documento son una guía para validación manual.

## 5. Riesgos y consideraciones éticas

Una coincidencia por habilidades no debe utilizarse como criterio único para contratar o descartar personas. Los resultados pueden ser incompletos por diferencias de escritura, sinónimos, experiencia y contexto. Cualquier futura herramienta de recomendación debe ser explicable, evaluada, revisada por personas y diseñada para reducir sesgos.

Los datos personales deben tratarse con autorización, propósito claro, controles de acceso y medidas de seguridad apropiadas. Para la demostración se recomienda utilizar exclusivamente datos ficticios.

## 6. Conclusión

El prototipo demuestra el flujo básico de una plataforma de empleo: publicación de oportunidades, registro de candidatos, comparación simple de habilidades y registro de postulaciones. Su estructura permite presentar la idea y continuar desarrollándola, pero requiere autenticación, seguridad, pruebas, PostgreSQL y una integración de IA evaluada antes de convertirse en un servicio real.

## Pruebas de los agentes

Se incluye `tests/test_agents.py` con pruebas unitarias del análisis de habilidades y del ranking de compatibilidad. Ejecutar con `python -m unittest discover -s tests -v`.

Las pruebas unitarias cubren la lógica de los agentes; no sustituyen una prueba de integración completa del servidor Flask y del navegador.
