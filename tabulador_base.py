import os
import sys
from pathlib import Path
from datetime import datetime

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QGroupBox,
    QScrollArea,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QMessageBox,
    QDialog,
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QIntValidator, QKeySequence, QShortcut

from responsables import SelectorResponsable, RESPONSABLE_PREDETERMINADO

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.platypus import Table, TableStyle

from database import (
    crear_tablas,
    guardar_tabulador,
    obtener_tabulador,
    listar_tabuladores,
    eliminar_tabulador,
)

CENTRO_CODIGO = "900000"
CENTRO_NOMBRE = "Centro de Salud Demostrativo"


def carpeta_base():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent

    return Path(__file__).resolve().parent


CARPETAS_PDF = {
    "salud_reproductiva": "Formulario_6_Salud_Reproductiva",
    "tabulador_n3": "Formulario_7_Tabulador_N3",
    "planificacion_enfermeria": "Formulario_8_Planificacion",
}


class CampoNumerico(QLineEdit):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setText("0")
        self.setAlignment(Qt.AlignCenter)
        self.setValidator(
            QIntValidator(
                0,
                999999999,
                self
            )
        )

    def focusInEvent(self, event):
        super().focusInEvent(event)

        if self.text() == "0":
            QTimer.singleShot(
                0,
                self.selectAll
            )

    def mousePressEvent(self, event):
        super().mousePressEvent(event)

        if self.text() == "0":
            QTimer.singleShot(
                0,
                self.selectAll
            )


class DialogoTabuladores(QDialog):

    def __init__(
        self,
        tipo,
        titulo,
        parent=None
    ):
        super().__init__(parent)

        self.tipo = tipo
        self.registro = None

        self.setWindowTitle(
            f"Consultar - {titulo}"
        )
        self.resize(850, 460)

        layout = QVBoxLayout(self)

        titulo_label = QLabel(
            "Registros guardados"
        )
        titulo_label.setStyleSheet(
            "font-size:18px;"
            "font-weight:bold;"
            "color:#164B83;"
        )

        layout.addWidget(titulo_label)

        self.tabla = QTableWidget()
        self.tabla.setColumnCount(6)
        self.tabla.setHorizontalHeaderLabels([
            "ID",
            "Centro",
            "Mes",
            "Año",
            "Responsable",
            "Fecha",
        ])
        self.tabla.setSelectionBehavior(
            QAbstractItemView.SelectRows
        )
        self.tabla.setSelectionMode(
            QAbstractItemView.SingleSelection
        )
        self.tabla.setEditTriggers(
            QAbstractItemView.NoEditTriggers
        )
        self.tabla.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )
        self.tabla.doubleClicked.connect(
            self.seleccionar
        )

        layout.addWidget(self.tabla)

        botones = QHBoxLayout()

        btn_sel = QPushButton("Seleccionar")
        btn_can = QPushButton("Cancelar")

        btn_sel.clicked.connect(
            self.seleccionar
        )
        btn_can.clicked.connect(
            self.reject
        )

        botones.addStretch()
        botones.addWidget(btn_sel)
        botones.addWidget(btn_can)

        layout.addLayout(botones)

        self.cargar()

    def cargar(self):
        self._registros = listar_tabuladores(
            self.tipo
        )

        self.tabla.setRowCount(
            len(self._registros)
        )

        for fila, registro in enumerate(
            self._registros
        ):
            valores = [
                registro["id"],
                registro["centro_codigo"],
                registro["mes"],
                registro["anio"],
                registro["responsable"] or "",
                (
                    registro["fecha_modificacion"]
                    or registro["fecha_creacion"]
                    or ""
                ),
            ]

            for columna, valor in enumerate(
                valores
            ):
                self.tabla.setItem(
                    fila,
                    columna,
                    QTableWidgetItem(
                        str(valor)
                    )
                )

    def seleccionar(self, *args):
        fila = self.tabla.currentRow()

        if fila < 0:
            QMessageBox.warning(
                self,
                "Seleccionar",
                "Seleccione un registro."
            )
            return

        self.registro = self._registros[
            fila
        ]
        self.accept()


class TabuladorDiarioBase(QWidget):

    TIPO = ""
    TITULO = ""
    SUBTITULO = ""
    SECCIONES = []

    def __init__(self):
        super().__init__()

        crear_tablas()

        self.registro_actual = None
        self.campos = {}
        self.totales = {}

        self.setWindowTitle(
            f"DEMO - {self.TITULO}"
        )
        self.resize(1500, 850)
        self.setMinimumSize(1050, 650)

        self.crear_interfaz()
        self.aplicar_estilos()

    
        self.configurar_zoom_accesible()

    def crear_interfaz(self):
        principal = QVBoxLayout(self)
        principal.setContentsMargins(
            0,
            0,
            0,
            0
        )
        principal.setSpacing(0)

        encabezado = QLabel(
            "CENTRO DE SALUD DEMOSTRATIVO\n"
            f"{self.TITULO}\n"
            f"{self.SUBTITULO}"
        )
        encabezado.setObjectName("encabezado")
        encabezado.setAlignment(Qt.AlignCenter)
        encabezado.setMinimumHeight(110)

        principal.addWidget(encabezado)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        contenido = QWidget()
        vertical = QVBoxLayout(contenido)
        vertical.setContentsMargins(
            20,
            18,
            20,
            18
        )
        vertical.setSpacing(14)

        vertical.addWidget(
            self.crear_datos_generales()
        )
        vertical.addWidget(
            self.crear_tabla()
        )

        scroll.setWidget(contenido)
        principal.addWidget(scroll)

        botones = QHBoxLayout()

        acciones = [
            ("Nuevo", self.limpiar),
            ("Guardar", self.guardar),
            ("Consultar", self.consultar),
            ("Eliminar", self.eliminar),
            ("Generar PDF", self.generar_pdf),
            ("Salir", self.close),
        ]

        for texto, funcion in acciones:
            boton = QPushButton(texto)
            boton.setMinimumHeight(42)
            boton.clicked.connect(funcion)
            botones.addWidget(boton)

        principal.addLayout(botones)

    def crear_datos_generales(self):
        grupo = QGroupBox("Datos generales")
        grid = QGridLayout(grupo)

        self.centro_codigo = QLineEdit(
            CENTRO_CODIGO
        )
        self.centro_codigo.setReadOnly(True)

        self.centro_nombre = QLineEdit(
            CENTRO_NOMBRE
        )
        self.centro_nombre.setReadOnly(True)

        self.mes = QLineEdit()
        self.mes.setPlaceholderText("1 - 12")
        self.mes.setValidator(
            QIntValidator(
                1,
                12,
                self.mes
            )
        )

        self.anio = QLineEdit()
        self.anio.setPlaceholderText(
            "Ejemplo: 2026"
        )
        self.anio.setValidator(
            QIntValidator(
                1900,
                9999,
                self.anio
            )
        )

        self.responsable = SelectorResponsable(
            self,
            RESPONSABLE_PREDETERMINADO
        )

        grid.addWidget(QLabel("Centro:"), 0, 0)
        grid.addWidget(self.centro_codigo, 0, 1)
        grid.addWidget(QLabel("Mes:"), 0, 2)
        grid.addWidget(self.mes, 0, 3)
        grid.addWidget(QLabel("Año:"), 0, 4)
        grid.addWidget(self.anio, 0, 5)

        grid.addWidget(
            QLabel("Centro de atención:"),
            1,
            0
        )
        grid.addWidget(
            self.centro_nombre,
            1,
            1,
            1,
            5
        )

        grid.addWidget(
            QLabel("Responsable:"),
            2,
            0
        )
        grid.addWidget(
            self.responsable,
            2,
            1,
            1,
            5
        )

        return grupo

    def filas_definidas(self):
        filas = []

        for seccion, items in self.SECCIONES:
            for clave, nombre in items:
                filas.append(
                    (
                        seccion,
                        clave,
                        nombre
                    )
                )

        return filas

    def crear_tabla(self):
        grupo = QGroupBox(
            "Registro diario"
        )
        layout = QVBoxLayout(grupo)

        filas = self.filas_definidas()

        self.tabla = QTableWidget()
        self.tabla.setRowCount(len(filas))
        self.tabla.setColumnCount(33)

        self.tabla.setHorizontalHeaderLabels([
            "Actividad / Indicador",
            *[
                str(dia)
                for dia in range(1, 32)
            ],
            "TOTAL",
        ])

        self.tabla.verticalHeader().setVisible(
            False
        )
        self.tabla.setAlternatingRowColors(
            True
        )

        self.tabla.setVerticalScrollMode(
            QAbstractItemView.ScrollPerPixel
        )
        self.tabla.setEditTriggers(
            QAbstractItemView.NoEditTriggers
        )

        self.tabla.horizontalHeader().setSectionResizeMode(
            0,
            QHeaderView.ResizeToContents
        )

        for columna in range(1, 32):
            self.tabla.setColumnWidth(
                columna,
                50
            )

        self.tabla.setColumnWidth(
            32,
            85
        )

        fila_actual = 0

        for seccion, items in self.SECCIONES:

            for clave, nombre in items:

                texto = (
                    f"{seccion} — {nombre}"
                )

                item_nombre = QTableWidgetItem(
                    texto
                )
                item_nombre.setFlags(
                    item_nombre.flags()
                    & ~Qt.ItemIsEditable
                )

                self.tabla.setItem(
                    fila_actual,
                    0,
                    item_nombre
                )

                self.campos[clave] = []

                for dia_col in range(1, 32):
                    campo = CampoNumerico()

                    campo.textChanged.connect(
                        lambda _=None,
                        c=clave:
                        self.actualizar_total(c)
                    )

                    self.campos[
                        clave
                    ].append(campo)

                    self.tabla.setCellWidget(
                        fila_actual,
                        dia_col,
                        campo
                    )

                total = QLineEdit("0")
                total.setReadOnly(True)
                total.setAlignment(
                    Qt.AlignCenter
                )

                self.totales[clave] = total

                self.tabla.setCellWidget(
                    fila_actual,
                    32,
                    total
                )

                fila_actual += 1


        self.tabla_actividad_fija = QTableWidget()
        self.tabla_actividad_fija.setRowCount(
            len(filas)
        )
        self.tabla_actividad_fija.setColumnCount(1)

        self.tabla_actividad_fija.setHorizontalHeaderLabels([
            "Actividad / Indicador"
        ])

        self.tabla_actividad_fija.verticalHeader().setVisible(
            False
        )

        self.tabla_actividad_fija.setSelectionMode(
            QAbstractItemView.NoSelection
        )

        self.tabla_actividad_fija.setEditTriggers(
            QAbstractItemView.NoEditTriggers
        )

        self.tabla_actividad_fija.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )

        self.tabla_actividad_fija.setVerticalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )

        self.tabla_actividad_fija.setVerticalScrollMode(
            QAbstractItemView.ScrollPerPixel
        )

        self.tabla_actividad_fija.horizontalHeader().setSectionResizeMode(
            0,
            QHeaderView.Stretch
        )

        self.tabla_actividad_fija.setFixedWidth(
            320
        )

        for fila in range(
            self.tabla.rowCount()
        ):
            item_original = self.tabla.item(
                fila,
                0
            )

            texto = (
                item_original.text()
                if item_original is not None
                else ""
            )

            item_fijo = QTableWidgetItem(
                texto
            )

            item_fijo.setFlags(
                item_fijo.flags()
                & ~Qt.ItemIsEditable
            )

            self.tabla_actividad_fija.setItem(
                fila,
                0,
                item_fijo
            )


        self.tabla.setColumnHidden(
            0,
            True
        )


        self.tabla.verticalScrollBar().valueChanged.connect(
            self.tabla_actividad_fija.verticalScrollBar().setValue
        )

        self.tabla_actividad_fija.verticalScrollBar().valueChanged.connect(
            self.tabla.verticalScrollBar().setValue
        )


        self.sincronizar_alturas_tabulador()

        contenedor_tablas = QWidget()
        layout_tablas = QHBoxLayout(
            contenedor_tablas
        )

        layout_tablas.setContentsMargins(
            0,
            0,
            0,
            0
        )
        layout_tablas.setSpacing(0)

        layout_tablas.addWidget(
            self.tabla_actividad_fija
        )

        layout_tablas.addWidget(
            self.tabla,
            1
        )

        layout.addWidget(
            contenedor_tablas
        )

        nota = QLabel(
            "Ingrese los valores correspondientes a cada día. "
            "El TOTAL mensual se calcula automáticamente."
        )
        nota.setWordWrap(True)
        nota.setStyleSheet(
            "background-color:#E7F0FA;"
            "padding:7px;"
            "border:1px solid #C8D8E8;"
        )

        layout.addWidget(nota)

        return grupo

    def actualizar_total(self, clave):
        total = 0

        for campo in self.campos[clave]:
            try:
                total += int(
                    campo.text().strip()
                    or 0
                )
            except ValueError:
                pass

        self.totales[clave].setText(
            str(total)
        )

    def obtener_datos(self):
        datos = {}

        for clave, campos in self.campos.items():
            valores = []

            for campo in campos:
                try:
                    valores.append(
                        int(
                            campo.text().strip()
                            or 0
                        )
                    )
                except ValueError:
                    valores.append(0)

            datos[clave] = valores

        return datos

    def cargar_datos(self, datos):
        for clave, campos in self.campos.items():
            valores = datos.get(
                clave,
                []
            )

            for indice, campo in enumerate(
                campos
            ):
                valor = (
                    valores[indice]
                    if indice < len(valores)
                    else 0
                )

                campo.setText(
                    str(
                        int(
                            valor or 0
                        )
                    )
                )

            self.actualizar_total(clave)

    def validar(self):
        if not self.mes.text().strip():
            QMessageBox.warning(
                self,
                "Mes",
                "Ingrese el mes."
            )
            return False

        if not self.anio.text().strip():
            QMessageBox.warning(
                self,
                "Año",
                "Ingrese el año."
            )
            return False

        return True


    def sincronizar_alturas_tabulador(self):

        if not hasattr(self, "tabla"):
            return

        if not hasattr(
            self,
            "tabla_actividad_fija"
        ):
            return

        factor = getattr(
            self,
            "_zoom_factor",
            1.0
        )

        alto_fila = max(
            34,
            int(34 * factor)
        )

        alto_encabezado = max(
            42,
            int(42 * factor)
        )

        self.tabla.horizontalHeader().setFixedHeight(
            alto_encabezado
        )

        self.tabla_actividad_fija.horizontalHeader().setFixedHeight(
            alto_encabezado
        )

        self.tabla.verticalHeader().setDefaultSectionSize(
            alto_fila
        )

        self.tabla_actividad_fija.verticalHeader().setDefaultSectionSize(
            alto_fila
        )

        cantidad = min(
            self.tabla.rowCount(),
            self.tabla_actividad_fija.rowCount()
        )

        for fila in range(cantidad):

            self.tabla.setRowHeight(
                fila,
                alto_fila
            )

            self.tabla_actividad_fija.setRowHeight(
                fila,
                alto_fila
            )


    def guardar(self):
        if not self.validar():
            return

        try:
            self.registro_actual = (
                guardar_tabulador(
                    self.TIPO,
                    CENTRO_CODIGO,
                    CENTRO_NOMBRE,
                    int(self.mes.text()),
                    int(self.anio.text()),
                    self.responsable.text(),
                    self.obtener_datos()
                )
            )

            QMessageBox.information(
                self,
                "Guardado",
                "El tabulador se guardó correctamente."
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Error",
                str(error)
            )

    def consultar(self):
        dialogo = DialogoTabuladores(
            self.TIPO,
            self.TITULO,
            self
        )

        if dialogo.exec() != QDialog.Accepted:
            return

        seleccionado = dialogo.registro

        registro = obtener_tabulador(
            self.TIPO,
            seleccionado["centro_codigo"],
            seleccionado["mes"],
            seleccionado["anio"]
        )

        if registro is None:
            return

        self.registro_actual = registro["id"]

        self.mes.setText(
            str(registro["mes"])
        )
        self.anio.setText(
            str(registro["anio"])
        )
        self.responsable.setText(
            registro["responsable"]
            or RESPONSABLE_PREDETERMINADO
        )

        self.cargar_datos(
            registro["datos"]
        )

    def eliminar(self):
        if self.registro_actual is None:
            QMessageBox.warning(
                self,
                "Eliminar",
                "Primero consulte el registro que desea eliminar."
            )
            return

        respuesta = QMessageBox.question(
            self,
            "Eliminar",
            "¿Desea eliminar este tabulador?",
            QMessageBox.Yes
            | QMessageBox.No,
            QMessageBox.No
        )

        if respuesta != QMessageBox.Yes:
            return

        eliminar_tabulador(
            self.registro_actual
        )

        self.limpiar()

        QMessageBox.information(
            self,
            "Eliminado",
            "El registro fue eliminado."
        )

    def limpiar(self):
        self.registro_actual = None
        self.mes.clear()
        self.anio.clear()
        self.responsable.setText(
            RESPONSABLE_PREDETERMINADO
        )

        for clave, campos in self.campos.items():
            for campo in campos:
                campo.setText("0")

            self.actualizar_total(clave)

    def generar_pdf(self):
        if not self.validar():
            return

        self.guardar()

        if self.registro_actual is None:
            return

        fecha = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        nombre_carpeta = CARPETAS_PDF.get(
            self.TIPO,
            "Otros"
        )

        carpeta_pdf = (
            carpeta_base()
            / "PDF"
            / nombre_carpeta
        )

        carpeta_pdf.mkdir(
            parents=True,
            exist_ok=True
        )

        ruta = (
            carpeta_pdf
            / (
                f"{self.TIPO}_"
                f"{self.mes.text()}_"
                f"{self.anio.text()}_"
                f"{fecha}.pdf"
            )
        )

        self.crear_pdf(ruta)

        QMessageBox.information(
            self,
            "PDF generado",
            f"PDF creado en:\n{ruta}"
        )
        os.startfile(str(ruta))

    def crear_pdf(self, ruta):
        c = canvas.Canvas(
            str(ruta),
            pagesize=landscape(A4)
        )

        ancho, alto = landscape(A4)

        c.setFont(
            "Helvetica-Bold",
            13
        )
        c.drawCentredString(
            ancho / 2,
            alto - 24,
            "CENTRO DE SALUD DEMOSTRATIVO"
        )

        c.setFont(
            "Helvetica-Bold",
            10
        )
        c.drawCentredString(
            ancho / 2,
            alto - 42,
            self.TITULO
        )

        c.setFont(
            "Helvetica",
            8
        )
        c.drawString(
            25,
            alto - 68,
            (
                f"Centro: {CENTRO_CODIGO} - "
                f"{CENTRO_NOMBRE}"
            )
        )
        c.drawRightString(
            ancho - 25,
            alto - 68,
            (
                f"Mes: {self.mes.text()}   "
                f"Año: {self.anio.text()}"
            )
        )

        data = [
            [
                "Actividad / Indicador",
                "Total mensual",
                "Sección",
            ]
        ]

        for seccion, items in self.SECCIONES:
            for clave, nombre in items:
                data.append([
                    nombre,
                    self.totales[
                        clave
                    ].text(),
                    seccion,
                ])

        tabla = Table(
            data,
            colWidths=[
                300,
                100,
                220,
            ],
            repeatRows=1
        )

        tabla.setStyle(
            TableStyle([
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    colors.black
                ),
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor(
                        "#D9E7F5"
                    )
                ),
                (
                    "FONTNAME",
                    (0, 0),
                    (-1, 0),
                    "Helvetica-Bold"
                ),
                (
                    "ALIGN",
                    (1, 1),
                    (1, -1),
                    "CENTER"
                ),
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "MIDDLE"
                ),
                (
                    "FONTSIZE",
                    (0, 0),
                    (-1, -1),
                    8
                ),
            ])
        )

        _, tabla_h = tabla.wrap(
            ancho - 50,
            alto - 120
        )

        tabla.drawOn(
            c,
            25,
            alto - 90 - tabla_h
        )

        c.setFont(
            "Helvetica",
            8
        )
        c.drawString(
            25,
            24,
            (
                "Responsable: "
                f"{self.responsable.text()}"
            )
        )

        c.save()


    def configurar_zoom_accesible(self):
        self._zoom_factor = 1.0
        self._zoom_estilos_originales = {}
        self._zoom_alturas_originales = {}
        self._zoom_atajos = []

        atajos = [
            ("Ctrl++", self.aumentar_zoom),
            ("Ctrl+=", self.aumentar_zoom),
            ("Ctrl+-", self.reducir_zoom),
            ("Ctrl+0", self.restablecer_zoom),
        ]

        for secuencia, funcion in atajos:
            atajo = QShortcut(
                QKeySequence(secuencia),
                self
            )
            atajo.activated.connect(funcion)
            self._zoom_atajos.append(atajo)

    def _aplicar_zoom_accesible(self):
        widgets = [self] + self.findChildren(QWidget)

        for widget in widgets:
            if widget not in self._zoom_estilos_originales:
                self._zoom_estilos_originales[widget] = (
                    widget.styleSheet()
                )

            fuente = widget.font()
            tamano = fuente.pointSizeF()

            if tamano <= 0:
                tamano = 10.0

            estilo_original = (
                self._zoom_estilos_originales[widget]
            )

            widget.setStyleSheet(
                estilo_original
                + "\nfont-size: "
                + f"{tamano * self._zoom_factor:.1f}pt;"
            )

            if isinstance(
                widget,
                (QLineEdit, QPushButton)
            ):
                if widget not in self._zoom_alturas_originales:
                    self._zoom_alturas_originales[widget] = (
                        widget.minimumHeight(),
                        widget.maximumHeight(),
                    )

                alto_min, alto_max = (
                    self._zoom_alturas_originales[widget]
                )

                base_min = max(
                    alto_min,
                    28
                )

                nuevo_min = int(
                    base_min * self._zoom_factor
                )

                widget.setMinimumHeight(
                    nuevo_min
                )

                if alto_max < 16777215:
                    widget.setMaximumHeight(
                        max(
                            nuevo_min,
                            int(
                                alto_max
                                * self._zoom_factor
                            )
                        )
                    )

        self.sincronizar_alturas_tabulador()

    def aumentar_zoom(self):
        self._zoom_factor = min(
            1.50,
            self._zoom_factor + 0.10
        )
        self._aplicar_zoom_accesible()

    def reducir_zoom(self):
        self._zoom_factor = max(
            0.90,
            self._zoom_factor - 0.10
        )
        self._aplicar_zoom_accesible()

    def restablecer_zoom(self):
        self._zoom_factor = 1.0
        self._aplicar_zoom_accesible()

    def aplicar_estilos(self):
        self.setStyleSheet("""
            QWidget {
                font-family: "Segoe UI";
                font-size: 11px;
                color: #243247;
                background-color: #F3F6FA;
            }

            QLabel#encabezado {
                background-color: #123F72;
                color: white;
                font-size: 17px;
                font-weight: bold;
                padding: 10px;
            }

            QGroupBox {
                background-color: white;
                border: 1px solid #C8D8E8;
                border-radius: 8px;
                margin-top: 14px;
                padding-top: 12px;
                font-weight: bold;
                color: #164B83;
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 2px 8px;
                background-color: #E7F0FA;
                color: #164B83;
            }

            QLineEdit {
                background-color: white;
                border: 1px solid #B9C9DA;
                border-radius: 4px;
                padding: 4px;
            }

            QLineEdit:read-only {
                background-color: #EDF2F7;
            }

            QPushButton {
                background-color: #1765AD;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 12px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #0E4B86;
            }

            QTableWidget {
                background-color: white;
                alternate-background-color: #F3F7FB;
                gridline-color: #C9D5E2;
            }

            QHeaderView::section {
                background-color: #E7F0FA;
                color: #164B83;
                font-weight: bold;
                padding: 5px;
                border: 1px solid #C8D8E8;
            }
        """)
