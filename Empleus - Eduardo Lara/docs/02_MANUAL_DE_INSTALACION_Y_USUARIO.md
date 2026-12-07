# Manual de instalación y usuario — Empleus AI

## 1. Requisitos

- Windows 10 u 11.
- Python 3.10 o superior.
- Visual Studio Code (recomendado, no obligatorio).
- Navegador web actualizado.
- Conexión a internet durante la primera instalación para descargar Flask y, si se desea, las fuentes web.

No es necesario instalar Node.js, PostgreSQL ni Docker para ejecutar esta versión. SQLite se incluye con Python y crea el archivo de base de datos automáticamente.

## 2. Descargar y abrir

1. Descargue y extraiga el archivo ZIP del proyecto.
2. Abra Visual Studio Code.
3. Seleccione **Archivo → Abrir carpeta**.
4. Elija la carpeta `Empleus_Python` extraída del ZIP.
5. Espere a que VS Code termine de cargar los archivos.

## 3. Ejecución automática en Windows

1. Dentro de la carpeta del proyecto, haga doble clic en `INICIAR.bat`.
2. El archivo comprueba que exista el lanzador `py` de Python.
3. Crea el entorno virtual `.venv`.
4. Activa el entorno virtual.
5. Actualiza pip e instala las dependencias de `requirements.txt`.
6. Ejecuta `app.py`.
7. Cuando aparezca el mensaje de Flask indicando que está ejecutándose, abra el navegador.

Dirección local:

```text
http://127.0.0.1:5000
```

Para detener el servidor, vuelva a la ventana de la terminal y presione `Ctrl + C`.

## 4. Ejecución manual desde la terminal de VS Code

Abra **Terminal → Nueva terminal**, asegúrese de estar dentro de `Empleus_Python` y ejecute:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

Si PowerShell bloquea la activación del entorno virtual, ejecute en esa misma terminal:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
```

Después vuelva a ejecutar el comando de activación. También puede utilizar `INICIAR.bat` para evitar la activación manual.

## 5. Recorrido de demostración

### Paso 1. Revisar el panel

Abra `http://127.0.0.1:5000`. En el panel verá:

- Total de ofertas publicadas.
- Total de perfiles registrados.
- Total de postulaciones.
- Tarjetas con las vacantes disponibles.
- Formulario para publicar una oferta.

La primera vez se cargan tres ofertas y dos candidatos ficticios si las tablas están vacías.

### Paso 2. Publicar una oferta

1. En el panel, desplácese a **Publica una oportunidad**.
2. Ingrese título, empresa, ubicación, modalidad, descripción y habilidades.
3. Escriba las habilidades separadas por comas, por ejemplo: `Python, Flask, SQL`.
4. Presione **Publicar oferta**.
5. La aplicación mostrará un mensaje y regresará al panel.

### Paso 3. Registrar un candidato

1. Seleccione **Candidatos** en la navegación superior.
2. Complete nombre, correo electrónico y habilidades.
3. Separe las habilidades por comas.
4. Presione **Guardar perfil**.
5. El perfil aparecerá en el listado.

### Paso 4. Revisar coincidencias

1. Regrese al panel.
2. Abra una tarjeta mediante **Ver oferta y coincidencias**.
3. Revise los perfiles sugeridos y el porcentaje calculado.
4. La lista se ordena desde el porcentaje más alto al más bajo.

### Paso 5. Registrar una postulación

1. En la vista de detalle de la oferta, ubique un perfil sugerido.
2. Presione **Registrar postulación**.
3. La aplicación registra la relación entre el candidato y la oferta.
4. La actividad de postulaciones aparece en el panel lateral.
5. Si intenta registrar la misma combinación otra vez, se muestra un aviso de duplicado.

### Paso 6. Comprobar el servicio

Abra:

```text
http://127.0.0.1:5000/salud
```

La respuesta debe ser un objeto JSON con estado `ok` y el nombre de la base de datos SQLite.

## 6. Persistencia de datos

La base de datos se guarda en el archivo `empleus.db`, ubicado en la carpeta del proyecto. Los registros no desaparecen al cerrar el navegador ni al detener el servidor.

Para reiniciar la demostración desde cero, detenga el servidor y elimine `empleus.db`. En el siguiente inicio se crearán nuevamente las tablas y los datos de ejemplo. **Esta operación borra las ofertas, candidatos y postulaciones que se hayan agregado.**

## 7. Solución de problemas

| Problema | Posible solución |
|---|---|
| `py` no se reconoce | Instale Python desde python.org y marque la opción para agregar Python al PATH. |
| `No module named flask` | Active `.venv` y ejecute `pip install -r requirements.txt`. |
| El puerto 5000 está ocupado | Cierre otra aplicación que use ese puerto o cambie el puerto en `app.run` al final de `app.py`. |
| La página no abre | Compruebe que la terminal siga ejecutando Flask y que la dirección sea `http://127.0.0.1:5000`. |
| No aparecen datos de ejemplo | Revise si ya existe `empleus.db`; los datos de ejemplo solo se insertan cuando la tabla correspondiente está vacía. |
| PowerShell no permite activar `.venv` | Ejecute `Set-ExecutionPolicy -Scope Process Bypass` o use `INICIAR.bat`. |

## 8. Recomendaciones para la demostración

- Utilice únicamente los perfiles ficticios o datos de prueba.
- Prepare una vacante con habilidades que coincidan parcialmente con un candidato para mostrar el cálculo.
- Muestre que el porcentaje es una referencia basada en habilidades compartidas, no una decisión de contratación.
- Mantenga abierta la terminal para verificar que el servidor está activo.
