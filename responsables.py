import json
import sys
from pathlib import Path

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QComboBox,
    QPushButton,
    QDialog,
    QVBoxLayout,
    QLineEdit,
    QListWidget,
    QLabel,
    QMessageBox,
    QInputDialog,
)


CLAVE_ADMIN_RESPONSABLES = "demo-local"

RESPONSABLE_PREDETERMINADO = "Responsable de ejemplo"


def carpeta_datos():
    if getattr(sys, "frozen", False):
        base = Path(sys.executable).resolve().parent
    else:
        base = Path(__file__).resolve().parent

    carpeta = base / "Datos"
    carpeta.mkdir(
        parents=True,
        exist_ok=True
    )
    return carpeta


RUTA_RESPONSABLES = (
    carpeta_datos()
    / "responsables.json"
)


def cargar_responsables():
    if not RUTA_RESPONSABLES.exists():
        responsables = [
            RESPONSABLE_PREDETERMINADO
        ]
        guardar_responsables(
            responsables
        )
        return responsables

    try:
        datos = json.loads(
            RUTA_RESPONSABLES.read_text(
                encoding="utf-8"
            )
        )

        responsables = []

        for nombre in datos:
            nombre = str(nombre).strip()

            if (
                nombre
                and nombre not in responsables
            ):
                responsables.append(nombre)

        if not responsables:
            responsables = [
                RESPONSABLE_PREDETERMINADO
            ]

        return responsables

    except Exception:
        return [
            RESPONSABLE_PREDETERMINADO
        ]


def guardar_responsables(responsables):
    limpios = []

    for nombre in responsables:
        nombre = str(nombre).strip()

        if (
            nombre
            and nombre not in limpios
        ):
            limpios.append(nombre)

    RUTA_RESPONSABLES.write_text(
        json.dumps(
            limpios,
            ensure_ascii=False,
            indent=4
        ),
        encoding="utf-8"
    )


class DialogoAdministrarResponsables(QDialog):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle(
            "Administrar responsables"
        )
        self.resize(520, 420)

        principal = QVBoxLayout(self)

        ayuda = QLabel(
            "Desde aquí puede agregar o eliminar "
            "responsables autorizados para aparecer "
            "en los formularios."
        )
        ayuda.setWordWrap(True)
        principal.addWidget(ayuda)

        self.lista = QListWidget()
        principal.addWidget(self.lista)

        self.nombre = QLineEdit()
        self.nombre.setPlaceholderText(
            "Nombre completo del responsable"
        )
        principal.addWidget(self.nombre)

        fila = QHBoxLayout()

        self.btn_agregar = QPushButton(
            "Agregar"
        )
        self.btn_eliminar = QPushButton(
            "Eliminar seleccionado"
        )
        self.btn_cerrar = QPushButton(
            "Cerrar"
        )

        fila.addWidget(self.btn_agregar)
        fila.addWidget(self.btn_eliminar)
        fila.addStretch()
        fila.addWidget(self.btn_cerrar)

        principal.addLayout(fila)

        self.btn_agregar.clicked.connect(
            self.agregar
        )
        self.btn_eliminar.clicked.connect(
            self.eliminar
        )
        self.btn_cerrar.clicked.connect(
            self.accept
        )

        self.cargar()

    def cargar(self):
        self.lista.clear()

        for responsable in cargar_responsables():
            self.lista.addItem(
                responsable
            )

    def agregar(self):
        nombre = self.nombre.text().strip()

        if not nombre:
            QMessageBox.warning(
                self,
                "Responsable",
                "Escriba el nombre del responsable."
            )
            return

        responsables = cargar_responsables()

        if nombre in responsables:
            QMessageBox.information(
                self,
                "Responsable",
                "Ese responsable ya existe."
            )
            return

        responsables.append(nombre)
        guardar_responsables(
            responsables
        )

        self.nombre.clear()
        self.cargar()

        QMessageBox.information(
            self,
            "Agregado",
            "El responsable fue agregado correctamente."
        )

    def eliminar(self):
        item = self.lista.currentItem()

        if item is None:
            QMessageBox.warning(
                self,
                "Eliminar",
                "Seleccione el responsable que desea eliminar."
            )
            return

        nombre = item.text()

        respuesta = QMessageBox.question(
            self,
            "Eliminar responsable",
            (
                "¿Desea eliminar de la lista a:\n\n"
                f"{nombre}?"
            ),
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if respuesta != QMessageBox.Yes:
            return

        responsables = [
            responsable
            for responsable in cargar_responsables()
            if responsable != nombre
        ]

        guardar_responsables(
            responsables
        )

        self.cargar()

        QMessageBox.information(
            self,
            "Eliminado",
            "El responsable fue eliminado de la lista."
        )


class SelectorResponsable(QWidget):

    textChanged = Signal(str)

    def __init__(
        self,
        parent=None,
        valor_inicial=None
    ):
        super().__init__(parent)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(
            0, 0, 0, 0
        )
        layout.setSpacing(6)

        self.combo = QComboBox()
        self.combo.setEditable(False)

        self.btn_administrar = QPushButton("+")
        self.btn_administrar.setFixedSize(
            38,
            34
        )
        self.btn_administrar.setToolTip(
            "Agregar o eliminar responsables"
        )

        layout.addWidget(
            self.combo,
            1
        )
        layout.addWidget(
            self.btn_administrar
        )

        self.combo.currentTextChanged.connect(
            self.textChanged.emit
        )

        self.btn_administrar.clicked.connect(
            self.administrar
        )

        self.actualizar_lista(
            valor_inicial
            or RESPONSABLE_PREDETERMINADO
        )

    def actualizar_lista(
        self,
        seleccionar=None
    ):
        actual = (
            seleccionar
            or self.text()
            or RESPONSABLE_PREDETERMINADO
        )

        responsables = cargar_responsables()

        self.combo.blockSignals(True)
        self.combo.clear()

        for responsable in responsables:
            self.combo.addItem(
                responsable
            )

        if (
            actual
            and self.combo.findText(actual) < 0
        ):
            self.combo.addItem(actual)

        indice = self.combo.findText(
            actual
        )

        if indice >= 0:
            self.combo.setCurrentIndex(
                indice
            )
        elif self.combo.count() > 0:
            self.combo.setCurrentIndex(0)

        self.combo.blockSignals(False)

        self.textChanged.emit(
            self.text()
        )

    def administrar(self):
        clave, aceptar = QInputDialog.getText(
            self,
            "Acceso de encargado",
            "Ingrese la contraseña:",
            QLineEdit.Password
        )

        if not aceptar:
            return

        if clave != CLAVE_ADMIN_RESPONSABLES:
            QMessageBox.critical(
                self,
                "Contraseña incorrecta",
                "La contraseña ingresada no es correcta."
            )
            return

        actual = self.text()

        dialogo = DialogoAdministrarResponsables(
            self
        )
        dialogo.exec()

        self.actualizar_lista(
            actual
        )


    def text(self):
        return self.combo.currentText().strip()

    def setText(self, texto):
        texto = str(
            texto or ""
        ).strip()

        if not texto:
            texto = RESPONSABLE_PREDETERMINADO

        self.actualizar_lista(
            texto
        )

    def clear(self):
        self.setText(
            RESPONSABLE_PREDETERMINADO
        )

    def setReadOnly(self, valor):
        self.combo.setEnabled(
            not valor
        )
        self.btn_administrar.setVisible(
            not valor
        )

    def setPlaceholderText(self, texto):

        pass
