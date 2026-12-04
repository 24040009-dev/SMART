import sqlite3
from pathlib import Path
with sqlite3.connect(Path(__file__).with_name('smart.sqlite3')) as c:
    for r in c.execute('SELECT folio,categoria,latitud,longitud,estatus,correo FROM denuncias'): print(*r,sep=' | ')
