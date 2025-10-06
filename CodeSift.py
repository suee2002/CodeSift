import sys
import os
import requests
from pathlib import Path
from PySide6.QtCore import Qt, QDir, QTimer, QUrl
from PySide6.QtWidgets import (
    QApplication, QWidget, QPushButton, QHBoxLayout, QVBoxLayout, QLabel,
    QFileSystemModel, QTreeView, QListWidget, QListWidgetItem, QTextEdit,
    QFileDialog, QMessageBox, QSplitter, QAbstractItemView, QSizePolicy,
    QLineEdit, QSpinBox
)
from PySide6.QtGui import QFont, QTextOption, QColor, QDesktopServices, QTextCursor, QIcon

WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 600
MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024
TEXT_EXTENSIONS = {
    '.py', '.js', '.html', '.htm', '.css', '.txt', '.md', '.json', '.yaml', '.yml',
    '.xml', '.java', '.c', '.cpp', '.h', '.cs', '.rb', '.go', '.rs', '.sh', '.ini',
    '.env', '.tex', '.php', '.scss', '.sass', '.jsx', '.tsx'
}
ICON_URL = 'https://cdn-icons-png.freepik.com/512/6467/6467114.png'
ICON_PATH = Path('icon.png')

def download_icon():
    if not ICON_PATH.exists():
        try:
            response = requests.get(ICON_URL, timeout=10)
            response.raise_for_status()
            with open(ICON_PATH, 'wb') as f:
                f.write(response.content)
        except Exception as e:
            print(f"No se pudo descargar el ícono: {e}")

def is_text_file(path: Path) -> bool:
    try:
        return path.suffix.lower() in TEXT_EXTENSIONS
    except Exception:
        return False

def read_text_file(path: Path) -> str:
    encodings = ['utf-8', 'latin-1', 'utf-16']
    if not path.exists() or not path.is_file():
        return ''
    size = path.stat().st_size
    if size > MAX_FILE_SIZE_BYTES:
        return f"[Archivo omitido: tamaño > {MAX_FILE_SIZE_BYTES} bytes]"
    for enc in encodings:
        try:
            with open(path, 'r', encoding=enc) as f:
                return f.read()
        except Exception:
            continue
    try:
        with open(path, 'rb') as f:
            raw = f.read()
        return raw.decode('utf-8', errors='replace')
    except Exception as e:
        return f"[Error al leer el archivo: {e}]"

class CustomListWidget(QListWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.press_timer = QTimer(self)
        self.press_timer.setSingleShot(True)
        self.press_timer.timeout.connect(self.on_long_press)
        self.pressed_item = None

    def mousePressEvent(self, event):
        super().mousePressEvent(event)
        if event.button() == Qt.LeftButton:
            item = self.itemAt(event.pos())
            if item and not item.text().startswith('['):
                self.pressed_item = item
                self.press_timer.start(500)

    def mouseReleaseEvent(self, event):
        if self.press_timer.isActive():
            self.press_timer.stop()
            self.pressed_item = None
        super().mouseReleaseEvent(event)

    def on_long_press(self):
        if self.pressed_item:
            item = self.pressed_item
            mw = self.main_window
            if mw.selected_for_action == item:
                mw.deselect_action()
            else:
                if mw.selected_for_action:
                    mw.deselect_action()
                item.setBackground(QColor("#ADD8E6"))
                mw.selected_for_action = item
                mw.deselect_timer.start(5000)
            self.pressed_item = None

class ExploradorApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('𝘾𝙤𝙙𝙚𝙎𝙞𝙛𝙩 ᴱˣᵖˡᵒʳᵃᵈᵒʳ ʸ ᶜᵒˡᵉᶜᵗᵒʳ — ᶜᵒᵈⁱᵍᵒ ʸ ᵀᵉˣᵗᵒ')
        self.setFixedSize(WINDOW_WIDTH, WINDOW_HEIGHT)
        self.current_folder: Path | None = None
        self.selected_for_action: QListWidgetItem | None = None
        self.deselect_timer = QTimer(self)
        self.deselect_timer.setSingleShot(True)
        self.deselect_timer.timeout.connect(self.deselect_action)
        self.setup_ui()
        self.center_on_screen()

    def setup_ui(self):
        self.setStyleSheet(self.global_stylesheet())
        header = QLabel('Explorador de carpetas — Colector de archivos')
        header.setObjectName('header')
        header.setAlignment(Qt.AlignCenter)
        header.setFixedHeight(40)
        header.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.model = QFileSystemModel()
        self.model.setRootPath(QDir.rootPath())
        self.model.setFilter(QDir.AllDirs | QDir.NoDotAndDotDot)
        self.tree = QTreeView()
        self.tree.setModel(self.model)
        for col in range(1, self.model.columnCount()):
            self.tree.hideColumn(col)
        self.tree.setHeaderHidden(True)
        self.tree.setAnimated(True)
        self.tree.setIndentation(16)
        self.tree.setUniformRowHeights(True)
        self.tree.setMaximumWidth(340)
        self.tree.clicked.connect(self.on_tree_clicked)
        self.tree.setRootIndex(self.model.index(QDir.rootPath()))
        left_label = QLabel('Carpetas del sistema:')
        left_label.setObjectName('left_label')
        self.folder_search = QLineEdit()
        self.folder_search.setPlaceholderText('Buscar carpeta...')
        self.folder_search.returnPressed.connect(self.search_folder)
        self.center_label = QLabel('Archivos en la carpeta (solo código / texto):')
        self.center_label.setObjectName('center_label')
        self.file_list = CustomListWidget(self)
        self.file_list.setSelectionMode(QAbstractItemView.MultiSelection)
        self.file_list.itemSelectionChanged.connect(self.on_file_selection_changed)
        self.file_list.setSpacing(4)
        self.file_list.addItem(QListWidgetItem(''))
        btn_delete = QPushButton('Eliminar')
        btn_delete.clicked.connect(self.delete_file)
        btn_show = QPushButton('Mostrar ubicación')
        btn_show.clicked.connect(self.show_location)
        center_btn_layout = QHBoxLayout()
        center_btn_layout.setSpacing(10)
        center_btn_layout.addWidget(btn_delete)
        center_btn_layout.addWidget(btn_show)
        right_label = QLabel('Vista previa / Colecta:')
        right_label.setObjectName('right_label')
        self.text_search = QLineEdit()
        self.text_search.setPlaceholderText('Buscar texto...')
        self.text_search.returnPressed.connect(self.search_text)
        indent_layout = QHBoxLayout()
        indent_layout.setSpacing(6)
        indent_label = QLabel('Dar')
        indent_label.setObjectName('indent_label')
        self.indent_spin = QSpinBox()
        self.indent_spin.setValue(1)
        self.indent_spin.setMinimum(0)
        self.indent_spin.setMaximum(32)
        self.indent_toggle = QPushButton('espacios')
        self.indent_toggle.setObjectName('indent_toggle')
        self.indent_toggle.clicked.connect(self.toggle_indent_type)
        indent_layout.addWidget(indent_label)
        indent_layout.addWidget(self.indent_spin)
        indent_layout.addWidget(self.indent_toggle)
        indent_layout.addStretch()
        format_btn = QPushButton('Formatear')
        format_btn.clicked.connect(self.format_text)
        indent_layout.addWidget(format_btn)
        self.text_area = QTextEdit()
        self.text_area.setReadOnly(False)
        self.text_area.setFont(QFont('Courier New', 10))
        self.text_area.setWordWrapMode(QTextOption.NoWrap)
        self.text_area.setLineWrapMode(QTextEdit.NoWrap)
        btn_open = QPushButton('Abrir carpeta')
        btn_open.clicked.connect(self.open_folder_dialog)
        btn_collect = QPushButton('Recopilar carpeta')
        btn_collect.clicked.connect(self.collect_folder_contents)
        btn_copy = QPushButton('Copiar todo')
        btn_copy.clicked.connect(self.copy_all_to_clipboard)
        btn_save = QPushButton('Guardar como...')
        btn_save.clicked.connect(self.save_to_file)
        btn_layout = QHBoxLayout()
        btn_layout.addWidget(btn_open)
        btn_layout.addWidget(btn_collect)
        btn_layout.addWidget(btn_copy)
        btn_layout.addWidget(btn_save)
        btn_layout.setSpacing(10)
        left_layout = QVBoxLayout()
        left_layout.setSpacing(4)
        left_layout.addWidget(left_label, stretch=0)
        left_layout.addWidget(self.folder_search, stretch=0)
        left_layout.addWidget(self.tree, stretch=1)
        center_layout = QVBoxLayout()
        center_layout.setSpacing(4)
        center_layout.addWidget(self.center_label, stretch=0)
        center_layout.addWidget(self.file_list, stretch=1)
        center_layout.addLayout(center_btn_layout, stretch=0)
        right_layout = QVBoxLayout()
        right_layout.setSpacing(4)
        right_layout.addWidget(right_label, stretch=0)
        right_layout.addWidget(self.text_search, stretch=0)
        right_layout.addLayout(indent_layout, stretch=0)
        right_layout.addWidget(self.text_area, stretch=1)
        left_widget = QWidget()
        left_widget.setLayout(left_layout)
        center_widget = QWidget()
        center_widget.setLayout(center_layout)
        right_widget = QWidget()
        right_widget.setLayout(right_layout)
        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(left_widget)
        splitter.addWidget(center_widget)
        splitter.addWidget(right_widget)
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 0)
        splitter.setStretchFactor(2, 1)
        splitter.setSizes([260, 320, 620])
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(10, 0, 10, 10)
        main_layout.setSpacing(6)
        main_layout.addWidget(header, stretch=0)
        main_layout.addWidget(splitter, stretch=1)
        main_layout.addLayout(btn_layout, stretch=0)
        self.setLayout(main_layout)

    def global_stylesheet(self) -> str:
        return r'''
        QWidget { background: qlineargradient(x1:0 y1:0, x2:1 y2:1, stop:0 #f2f6fb, stop:1 #f8fafc); }
        #header { font-size: 18px; font-weight: 700; padding: 4px 0; margin: 0; color: #0f172a; }
        #left_label, #center_label, #right_label { color: #0f172a; font-weight: 600; padding-left: 6px; }
        #indent_label { color: #000000; font-weight: 600; }
        QTreeView { background: #ffffff; border: 1px solid #d1d5db; border-radius: 8px; color: #111827; }
        QListWidget { background: #ffffff; border: 1px solid #d1d5db; border-radius: 8px; color: #111827; }
        QListWidget::item:selected { background: transparent; border-right: 2px solid red; }
        QTextEdit { background: #0f172a; color: #e6eef8; border-radius: 10px; padding: 12px; }
        QPushButton { background: qlineargradient(x1:0 y1:0, x2:0 y2:1, stop:0 #6366f1, stop:1 #4f46e5); color: white; padding: 8px 12px; border-radius: 8px; font-weight: 600; }
        QPushButton:hover { background: qlineargradient(x1:0 y1:0, x2:0 y2:1, stop:0 #4f46e5, stop:1 #3730a3); }
        QLineEdit { background: #ffffff; border: 1px solid #d1d5db; border-radius: 6px; padding: 4px 8px; color: #111827; }
        QSpinBox { background: #ffffff; border: 1px solid #d1d5db; border-radius: 6px; padding: 4px 8px; color: #111827; }
        #indent_toggle { background: #ffffff; border: 1px solid #d1d5db; border-radius: 6px; color: #4f46e5; font-weight: 600; padding: 4px 8px; }
        #indent_toggle:hover { background: #f0f0f0; text-decoration: underline; }
        QMenu { background: #f8fafc; color: #0f172a; border: 1px solid #d1d5db; border-radius: 4px; padding: 2px; }
        QMenu::item { padding: 4px 20px 4px 8px; }
        QMenu::item:selected { background: #6366f1; color: white; }
        '''

    def center_on_screen(self):
        screen_geom = QApplication.primaryScreen().geometry()
        x = (screen_geom.width() - WINDOW_WIDTH) // 2
        y = (screen_geom.height() - WINDOW_HEIGHT) // 2
        self.move(x, y)

    def on_tree_clicked(self, index):
        path = self.model.filePath(index)
        self.populate_file_list(path)

    def populate_file_list(self, folder_path: str):
        self.file_list.clear()
        self.text_area.clear()
        self.deselect_action()
        try:
            p = Path(folder_path)
            if not p.is_dir():
                self.current_folder = None
                self.file_list.addItem(QListWidgetItem('[No es una carpeta]'))
                return
            entries = sorted(p.iterdir(), key=lambda x: (x.is_file(), x.name.lower()))
            added = 0
            for it in entries:
                if it.is_file() and is_text_file(it):
                    item = QListWidgetItem(it.name)
                    item.setToolTip(str(it))
                    item.setBackground(QColor("transparent"))
                    self.file_list.addItem(item)
                    added += 1
            if added == 0:
                self.file_list.addItem(QListWidgetItem('[No se encontraron archivos de código o texto]'))
            else:
                self.file_list.selectAll()
                self.update_collected_contents()
            self.current_folder = p
        except Exception as e:
            QMessageBox.warning(self, 'Error', f'No se pudo listar la carpeta:\n{e}')
            self.current_folder = None

    def on_file_selection_changed(self):
        self.update_collected_contents()

    def deselect_action(self):
        if self.selected_for_action:
            self.selected_for_action.setBackground(QColor("transparent"))
            self.selected_for_action = None
        self.deselect_timer.stop()

    def update_collected_contents(self):
        if not self.current_folder:
            return
        selected_items = self.file_list.selectedItems()
        parts = []
        for item in selected_items:
            entry = item.text()
            if entry.startswith('[') and entry.endswith(']'):
                continue
            path = self.current_folder / entry
            if path.exists() and path.is_file() and is_text_file(path):
                content = read_text_file(path)
                parts.append(f"ESTE ES EL CONTENIDO DEL ARCHIVO {entry}:\n{content}\n")
        final_text = '\n'.join(parts) if parts else '[No hay archivos seleccionados]'
        self.text_area.setPlainText(final_text)

    def search_folder(self):
        text = self.folder_search.text().strip()
        if not text:
            return
        start = self.model.index(QDir.rootPath())
        matches = self.model.match(start, Qt.DisplayRole, text, 1, Qt.MatchContains | Qt.MatchRecursive)
        if matches:
            idx = matches[0]
            path = self.model.filePath(idx)
            self.expand_and_select_tree_path(path)
            self.on_tree_clicked(idx)

    def search_text(self):
        text = self.text_search.text()
        if text:
            self.text_area.moveCursor(QTextCursor.Start)
            found = self.text_area.find(text)
            if not found:
                QMessageBox.information(self, 'Búsqueda', 'Texto no encontrado.')

    def toggle_indent_type(self):
        if self.indent_toggle.text() == 'espacios':
            self.indent_toggle.setText('tabulaciones')
        else:
            self.indent_toggle.setText('espacios')

    def format_text(self):
        text = self.text_area.toPlainText()
        if not text:
            return
        num = self.indent_spin.value()
        if self.indent_toggle.text() == 'espacios':
            prefix = ' ' * num
        else:
            prefix = '\t' * num
        lines = text.splitlines()
        indented = [prefix + line for line in lines]
        self.text_area.setPlainText('\n'.join(indented))

    def collect_folder_contents(self):
        self.update_collected_contents()

    def copy_all_to_clipboard(self):
        text = self.text_area.toPlainText()
        if not text or text == '[No hay archivos seleccionados]':
            QMessageBox.information(self, 'Vacío', 'No hay contenido para copiar.')
            return
        QApplication.clipboard().setText(text)
        QMessageBox.information(self, 'Copiado', 'El contenido ha sido copiado al portapapeles.')

    def save_to_file(self):
        text = self.text_area.toPlainText()
        if not text or text == '[No hay archivos seleccionados]':
            QMessageBox.information(self, 'Vacío', 'No hay contenido para guardar.')
            return
        file_path, _ = QFileDialog.getSaveFileName(self, 'Guardar contenido', QDir.homePath(), 'Text Files (*.txt);;All Files (*)')
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(text)
                QMessageBox.information(self, 'Guardado', f'Contenido guardado en:\n{file_path}')
            except Exception as e:
                QMessageBox.warning(self, 'Error', f'No se pudo guardar:\n{e}')

    def open_folder_dialog(self):
        folder = QFileDialog.getExistingDirectory(self, 'Seleccionar carpeta', QDir.homePath())
        if folder:
            self.populate_file_list(folder)
            self.expand_and_select_tree_path(folder)

    def expand_and_select_tree_path(self, folder_path: str):
        try:
            idx = self.model.index(folder_path)
            if idx.isValid():
                parent = idx.parent()
                stack = []
                while parent.isValid():
                    stack.append(parent)
                    parent = parent.parent()
                for p in reversed(stack):
                    self.tree.expand(p)
                self.tree.scrollTo(idx)
                self.tree.setCurrentIndex(idx)
        except Exception:
            pass

    def delete_file(self):
        if not self.selected_for_action:
            return
        filename = self.selected_for_action.text()
        path = self.current_folder / filename
        reply = QMessageBox.question(self, 'Confirmar', f'¿Eliminar {filename}?', QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            try:
                path.unlink()
                self.populate_file_list(str(self.current_folder))
            except Exception as e:
                QMessageBox.warning(self, 'Error', f'No se pudo eliminar:\n{e}')

    def show_location(self):
        if not self.selected_for_action:
            return
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.current_folder)))

if __name__ == '__main__':
    app = QApplication(sys.argv)
    download_icon()
    if ICON_PATH.exists():
        app.setWindowIcon(QIcon(str(ICON_PATH)))
    else:
        print("El archivo de ícono no está disponible. Usando ícono predeterminado.")
    window = ExploradorApp()
    window.show()
    sys.exit(app.exec())