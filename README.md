Explorador y Colector de Archivos de Código y Texto

Descripción:
Esta aplicación, desarrollada en Python con PySide6, es una herramienta gráfica diseñada para explorar carpetas del sistema, listar archivos de código y texto, y recopilar su contenido en un solo lugar. Permite a los usuarios navegar por directorios, seleccionar archivos específicos (como .py, .js, .html, .txt, entre otros), visualizar su contenido, formatearlo con opciones de indentación, y realizar acciones como copiar, guardar o eliminar archivos. Es ideal para desarrolladores y usuarios que necesitan gestionar y consolidar múltiples archivos de texto o código de manera eficiente.

Funcionalidades Principales:
1. Explorador de Carpetas: Navega por el sistema de archivos para seleccionar carpetas.
2. Lista de Archivos: Muestra solo archivos de texto y código (extensiones compatibles: .py, .js, .html, .txt, .md, .json, etc.).
3. Vista Previa: Muestra el contenido de los archivos seleccionados en un área de texto editable.
4. Formateo: Añade indentación (espacios o tabulaciones) al contenido recopilado.
5. Acciones: Permite copiar el contenido al portapapeles, guardar como archivo .txt, eliminar archivos seleccionados o abrir la ubicación de la carpeta.
6. Búsqueda: Busca carpetas específicas o texto dentro del contenido recopilado.

Requisitos:
- Python 3.x
- Bibliotecas necesarias: PySide6, requests
  Instalar con: 
  ```
  pip install PySide6 requests
  ```

Instrucciones de Instalación y Ejecución:
1. Descarga o clona el repositorio desde GitHub.
2. Asegúrate de tener Python instalado en tu sistema.
3. Instala las dependencias ejecutando:
   ```
   pip install PySide6 requests
   ```
4. Guarda el archivo `explorador_colector.py` en tu equipo.
5. Ejecuta la aplicación con:
   ```
   python explorador_colector.py
   ```

Cómo Utilizar la Aplicación:
1. Explorar Carpetas:
   - En el panel izquierdo, usa el árbol de directorios para navegar por el sistema de archivos.
   - Haz clic en una carpeta para listar sus archivos de texto/código en el panel central.
   - Alternativamente, usa el campo "Buscar carpeta" para encontrar una carpeta específica.

2. Seleccionar Archivos:
   - En el panel central, selecciona los archivos que deseas visualizar o recopilar (puedes seleccionar varios con Ctrl+clic).
   - Mantén presionado un archivo por medio segundo para marcarlo para acciones específicas (eliminar o mostrar ubicación).

3. Visualizar y Recopilar Contenido:
   - Los contenidos de los archivos seleccionados aparecerán automáticamente en el panel derecho.
   - Usa el botón "Recopilar carpeta" para actualizar el contenido si cambias la selección.

4. Formatear Texto:
   - En el panel derecho, usa el campo "Dar" y el botón "espacios/tabulaciones" para añadir indentación al contenido.
   - Haz clic en "Formatear" para aplicar la indentación seleccionada.

5. Acciones Adicionales:
   - Copiar: Usa el botón "Copiar todo" para copiar el contenido del panel derecho al portapapeles.
   - Guardar: Haz clic en "Guardar como..." para exportar el contenido como un archivo .txt.
   - Eliminar: Selecciona un archivo (mantén presionado) y usa el botón "Eliminar" para borrarlo (se pedirá confirmación).
   - Mostrar Ubicación: Selecciona un archivo y usa "Mostrar ubicación" para abrir la carpeta en el explorador de archivos.

6. Buscar Texto:
   - Usa el campo "Buscar texto" en el panel derecho para buscar palabras o frases dentro del contenido recopilado.

Notas:
- La aplicación limita la lectura de archivos a 5 MB para evitar problemas de rendimiento.
- Se descarga un ícono automáticamente desde una URL al iniciar, pero si falla, se usa un ícono predeterminado.
- Compatible con múltiples codificaciones de texto (UTF-8, Latin-1, UTF-16) para garantizar la lectura de archivos.

¡Explora, recopila y gestiona tus archivos de código y texto de manera sencilla con esta herramienta!