# Xical

Aplicacion local para convertir texto en libros de estudio EPUB.

- Frances, aleman y mandarin.
- Divisiones por parrafos para mejor visualizacion.
- En mandarin: primero pinyin y despues espanol.

## Ejecutar

```bash
python app.py
```

La aplicacion quedara en `http://127.0.0.1:8000`.

## Como usarlo

- En `Texto original`, pega el contenido en el idioma que estudias.
- Divide el texto en parrafos cortos usando una linea en blanco entre bloques.
- En `Apoyo de estudio`, crea el mismo numero de bloques.
- En mandarin, escribe primero el pinyin y despues el espanol.

Formato sugerido por bloque:

```text
ni3 hao3
hola

wo3 xiang3 xue2 han4 yu3
quiero estudiar chino
```

Cada bloque se separa con una linea en blanco. La primera linea se toma como romanizacion y las siguientes como significado/notas.

## Probar

```bash
python -m unittest discover -s tests -v
```

## Estructura

- `app.py`: punto de entrada.
- `epub_creator/server.py`: servidor HTTP y endpoints.
- `epub_creator/annotators.py`: armado manual de bloques y apoyo.
- `epub_creator/epub.py`: construccion del EPUB.
- `epub_creator/storage.py`: persistencia de libros.
- `epub_creator/static/`: interfaz web.
