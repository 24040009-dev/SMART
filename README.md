# S.M.A.R.T. — Sistema de Gestión de Reportes y Denuncia Ciudadana

Aplicación web desarrollada para registrar y consultar reportes ciudadanos sobre servicios públicos e infraestructura urbana en Parras de la Fuente, Coahuila.

## Funcionalidades

- Registro anónimo de incidencias con folio único.
- Mapa interactivo con Leaflet y OpenStreetMap para seleccionar la ubicación y capturar coordenadas.
- Evidencia fotográfica opcional.
- Almacenamiento persistente de reportes en SQLite.
- Asignación automática del departamento responsable.
- Notificación por correo electrónico mediante EmailJS después de guardar el reporte.
- Consulta de reportes por folio y diseño responsivo.

## Tecnologías

HTML, CSS, JavaScript, Python 3, SQLite, Leaflet, OpenStreetMap y EmailJS.

## Ejecución local

1. Descargar el repositorio y abrir la carpeta del proyecto en Visual Studio Code.
2. Ejecutar en la terminal:

   ```bash
   python3 servidor.py
   ```

   En Windows también se puede utilizar `py -3 servidor.py` o `iniciar.bat`.
3. Introducir la Public Key y la Private Key de EmailJS cuando el servidor las solicite.
4. Abrir http://localhost:8000 en el navegador.

La base de datos `smart.sqlite3` se crea automáticamente. No se requieren librerías adicionales de Python. El mapa y el envío de correo requieren conexión a internet.

## Configuración de EmailJS

El servicio debe estar vinculado a Gmail, con una plantilla activa y la opción **Server-side** habilitada en Account → Security. Los identificadores del servicio y de la plantilla deben coincidir con los configurados en `servidor.py`.

El correo destinatario es `reporteparras@gmail.com`. Las claves se introducen al iniciar el servidor o mediante las variables de entorno `EMAILJS_PUBLIC_KEY` y `EMAILJS_PRIVATE_KEY`. No deben publicarse en el repositorio.

Si se inicia sin claves, las notificaciones se registran en modo local sin enviar correos reales.

## Estructura del proyecto

```text
SMART/
├── public/
│   ├── index.html
│   ├── styles.css
│   ├── app.js
│   └── logo.png
├── servidor.py
├── revisar.py
├── iniciar.bat
├── .gitignore
└── README.md
```

## Visualización de la base de datos SQLite

### Opción 1: Visual Studio Code

1. Abrir Extensiones (`Command + Shift + X` en Mac o `Ctrl + Shift + X` en Windows).
2. Instalar [SQLite Viewer](https://marketplace.visualstudio.com/items?itemName=qwtel.sqlite-viewer) (`qwtel.sqlite-viewer`).
3. Localizar `smart.sqlite3` en el explorador del proyecto.
4. Hacer clic derecho y seleccionar **Open With... → SQLite Viewer**.
5. Seleccionar la tabla que se desea consultar.

### Opción 2: Terminal

Abrir una nueva terminal en la carpeta del proyecto, sin detener el servidor. Ejecutar:

```bash
sqlite3 -readonly smart.sqlite3
```

Cuando aparezca `sqlite>`, ejecutar los siguientes comandos:

```sql
.tables
.headers on
.mode box
```

Consultar los reportes:

```sql
SELECT folio, categoria, correo FROM denuncias;
```

Consultar todos los campos de los reportes y las notificaciones:

```sql
SELECT * FROM denuncias;
SELECT * FROM notificaciones;
```

Salir de SQLite:

```sql
.quit
```

Si `.mode box` no está disponible, utilizar `.mode column`. Si no se dispone del comando `sqlite3`, se puede usar `python3 revisar.py`.

| Tabla | Descripción |
|---|---|
| `denuncias` | Reportes, folios, ubicaciones, coordenadas y estados. |
| `notificaciones` | Registro de las notificaciones generadas. |

No editar `smart.sqlite3` como texto ni subirlo a GitHub si contiene información privada.

## Equipo de desarrollo

- Juan Armando
- Ángel Humberto
- Jesús Ángel

Universidad Tecnológica de Parras — Formulación de Proyectos de Tecnología.

Proyecto académico. No constituye un canal oficial de denuncias o emergencias.
