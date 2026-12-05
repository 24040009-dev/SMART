# SMART local
Instala Python 3.10+ y ejecuta `python servidor.py` (Windows: doble clic en iniciar.bat o `py -3 servidor.py`; macOS: `python3 servidor.py`). Abre http://localhost:8000. No requiere pip, XAMPP ni MySQL. SQLite crea smart.sqlite3 automáticamente. La base queda fuera de public. Para inspeccionarla usa DB Browser for SQLite o `python revisar.py`. El mapa Leaflet y la consulta de calle requieren internet. El captcha es solo una demostración del lado cliente, no una protección de producción.

## Correo real
Por defecto se guarda la plantilla HTML en la tabla notificaciones y se indica explícitamente que el envío es simulado. Para correo real, configura variables de entorno antes de iniciar. PowerShell: `$env:SMTP_USER='tu cuenta Gmail'`, `$env:SMTP_PASSWORD='contraseña de aplicación'`, `$env:SMTP_TO='correo del equipo'` (cada comando por separado). Opcional SMTP_HOST para otro proveedor SSL puerto 465. No publiques credenciales. Si falla SMTP, el reporte permanece guardado. No se garantiza entrega ni plazo de cinco segundos.

## Cronograma y evidencias
21–24 nov: esquema SQLite y API de inserción. 25–29 nov: plantilla y disparador posterior a inserción; falta validar recepción real. 26 nov–1 dic: mapa y marcador arrastrable, coordenadas y geocodificación. 2–5 dic: integración de módulos. 6–7 dic: probar navegador PC y móvil, campos vacíos, mapa, folio, reinicio y correo real. 8 dic: capturar pantalla de formulario, tabla SQLite, correo recibido y consulta; anexar al documento original. No se incluyen evidencias inventadas. El estado inicial es Pendiente; para cambiarlo en una demostración local usa SQLite directamente. No hay panel administrativo ni autenticación avanzada. No usar para denuncias reales sin revisión de seguridad, privacidad y autorización municipal. La foto opcional se guarda en la BD como data URL; no se envía por correo. El servidor escucha solo en loopback.


## Actualización EmailJS
Ejecuta python3 servidor.py (Mac) o py -3 servidor.py (Windows). Introduce las claves nuevas cuando se soliciten; no se muestran ni se guardan. Configura Server-side en EmailJS y fija To Email a reporteparras@gmail.com. El servidor guarda primero el reporte y luego solicita el correo. Si falla, conserva el folio y muestra el estado. Enter sin clave activa simulación. No se ha probado la entrega real.
