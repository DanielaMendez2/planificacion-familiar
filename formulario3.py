
import sys
import os 

from pathlib import Path
from datetime import datetime

from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QGroupBox,
    QScrollArea,
    QMessageBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QCheckBox,
    QDialog,
)

from PySide6.QtCore import Qt
from PySide6.QtGui import QIntValidator, QKeySequence, QShortcut

from responsables import SelectorResponsable, RESPONSABLE_PREDETERMINADO

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.platypus import Table, TableStyle

from database import (
    crear_tablas,
    guardar_consultas_periodo,
    obtener_consultas_periodo,
    listar_periodos_consultas,
    eliminar_consultas_periodo,
    obtener_totales_consultas,
)


CENTRO_CODIGO = "90000"
CENTRO_NOMBRE = "Centro de Salud Demostrativo"


def carpeta_base():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent

    return Path(__file__).resolve().parent


CARPETA_PDF = (
    carpeta_base()
    / "PDF"
    / "Formulario_3_Consultas"
)

CARPETA_PDF.mkdir(
    parents=True,
    exist_ok=True
)

CARPETA_PDF.mkdir(
    parents=True,
    exist_ok=True
)


COLUMNAS = [
    ("dia", "Día"),
    ("afiliacion", "N.º Afiliación"),

    ("ins_oral_baja", "INS\nOral baja"),
    ("ins_oral_alta", "INS\nOral alta"),
    ("ins_diu", "INS\nDIU"),
    ("ins_iny_mensual", "INS\nIny. mensual"),
    ("ins_iny_trimestral", "INS\nIny. trimestral"),
    ("ins_esterilizacion", "INS\nEsterilización"),
    ("ins_implante", "INS\nImplante"),

    ("sub_oral_baja", "NORMAL\nOral baja"),
    ("sub_oral_alta", "NORMAL\nOral alta"),
    ("sub_diu", "NORMAL\nDIU"),
    ("sub_iny_mensual", "NORMAL\nIny. mensual"),
    ("sub_iny_trimestral", "NORMAL\nIny. trimestral"),
    ("sub_esterilizacion", "NORMAL\nEsterilización"),
    ("sub_implante", "NORMAL\nImplante"),

    ("morb_oral_baja", "MORB.\nOral baja"),
    ("morb_oral_alta", "MORB.\nOral alta"),
    ("morb_diu", "MORB.\nDIU"),
    ("morb_iny_mensual", "MORB.\nIny. mensual"),
    ("morb_iny_trimestral", "MORB.\nIny. trimestral"),
    ("morb_esterilizacion", "MORB.\nEsterilización"),
    ("morb_implante", "MORB.\nImplante"),

    ("falla_oral_baja", "FALLA\nOral baja"),
    ("falla_oral_alta", "FALLA\nOral alta"),
    ("falla_diu", "FALLA\nDIU"),
    ("falla_iny_mensual", "FALLA\nIny. mensual"),
    ("falla_iny_trimestral", "FALLA\nIny. trimestral"),
    ("falla_esterilizacion", "FALLA\nEsterilización"),
    ("falla_implante", "FALLA\nImplante"),
]


class DialogoPeriodos(QDialog):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.seleccion = None

        self.setWindowTitle(
            "Consultar registros diarios de consultas"
        )

        self.resize(850, 450)

        layout = QVBoxLayout(self)

        titulo = QLabel(
            "Períodos guardados"
        )

        titulo.setStyleSheet("""
            font-size: 18px;
            font-weight: bold;
            color: #164B83;
        """)

        layout.addWidget(titulo)

        self.tabla = QTableWidget()
        self.tabla.setColumnCount(6)

        self.tabla.setHorizontalHeaderLabels([
            "Centro",
            "Nombre",
            "Mes",
            "Año",
            "Registros",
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

        layout.addWidget(self.tabla)

        botones = QHBoxLayout()

        btn_abrir = QPushButton("Seleccionar")
        btn_cancelar = QPushButton("Cancelar")

        btn_abrir.clicked.connect(
            self.seleccionar
        )

        btn_cancelar.clicked.connect(
            self.reject
        )

        botones.addStretch()
        botones.addWidget(btn_abrir)
        botones.addWidget(btn_cancelar)

        layout.addLayout(botones)

        self.cargar()

    def cargar(self):

        registros = listar_periodos_consultas()

        self.tabla.setRowCount(
            len(registros)
        )

        for fila, registro in enumerate(
            registros
        ):

            valores = [
                registro["centro_codigo"],
                registro["centro_atencion"],
                registro["mes"],
                registro["anio"],
                registro["registros"],
                registro["fecha_creacion"],
            ]

            for columna, valor in enumerate(
                valores
            ):

                self.tabla.setItem(
                    fila,
                    columna,
                    QTableWidgetItem(
                        str(
                            valor
                            if valor is not None
                            else ""
                        )
                    )
                )

    def seleccionar(self):

        fila = self.tabla.currentRow()

        if fila < 0:

            QMessageBox.warning(
                self,
                "Seleccionar",
                "Seleccione un período."
            )

            return

        self.seleccion = {
            "centro_codigo": self.tabla.item(
                fila,
                0
            ).text(),
            "mes": int(
                self.tabla.item(
                    fila,
                    2
                ).text()
            ),
            "anio": int(
                self.tabla.item(
                    fila,
                    3
                ).text()
            ),
        }

        self.accept()


class Formulario3(QWidget):

    def __init__(self):

        super().__init__()

        crear_tablas()

        self.setWindowTitle(
            "DEMO - Registro Diario de Consultas Médicas"
        )

        self.resize(
            1500,
            820
        )

        self.setMinimumSize(
            950,
            650
        )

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
            "PROGRAMA DE PLANIFICACIÓN FAMILIAR\n"
            "C - REGISTRO DIARIO DE CONSULTAS MÉDICAS"
        )

        encabezado.setObjectName(
            "encabezado"
        )

        encabezado.setAlignment(
            Qt.AlignCenter
        )

        encabezado.setMinimumHeight(
            105
        )

        principal.addWidget(
            encabezado
        )

        scroll = QScrollArea()

        scroll.setWidgetResizable(
            True
        )

        contenido = QWidget()

        vertical = QVBoxLayout(
            contenido
        )

        vertical.setContentsMargins(
            20,
            18,
            20,
            18
        )

        vertical.setSpacing(
            14
        )


        datos = QGroupBox(
            "Datos generales"
        )

        grid = QGridLayout(datos)

        self.centro_codigo = QLineEdit(
            CENTRO_CODIGO
        )

        self.centro_codigo.setReadOnly(
            True
        )

        self.centro_nombre = QLineEdit(
            CENTRO_NOMBRE
        )

        self.centro_nombre.setReadOnly(
            True
        )

        self.mes = QLineEdit()

        self.mes.setPlaceholderText(
            "1 - 12"
        )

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

        grid.addWidget(
            QLabel("Centro:"),
            0,
            0
        )

        grid.addWidget(
            self.centro_codigo,
            0,
            1
        )

        grid.addWidget(
            QLabel("Mes:"),
            0,
            2
        )

        grid.addWidget(
            self.mes,
            0,
            3
        )

        grid.addWidget(
            QLabel("Año:"),
            0,
            4
        )

        grid.addWidget(
            self.anio,
            0,
            5
        )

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

        vertical.addWidget(
            datos
        )


        grupo_tabla = QGroupBox(
            "Tipo de consulta"
        )

        tabla_layout = QVBoxLayout(
            grupo_tabla
        )

        self.tabla = QTableWidget()

        self.tabla.setColumnCount(
            len(COLUMNAS)
        )

        self.tabla.setHorizontalHeaderLabels(
            [
                titulo
                for _, titulo in COLUMNAS
            ]
        )

        self.tabla.setRowCount(
            15
        )

        self.tabla.verticalHeader().setVisible(
            False
        )

        self.tabla.setAlternatingRowColors(
            True
        )

        self.tabla.setVerticalScrollMode(
            QAbstractItemView.ScrollPerPixel
        )

        self.tabla.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeToContents
        )

        self.tabla.setColumnWidth(
            1,
            140
        )

        for fila in range(
            self.tabla.rowCount()
        ):

            self.preparar_fila(
                fila
            )


        self.tabla_fija = QTableWidget()
        self.tabla_fija.setColumnCount(2)
        self.tabla_fija.setRowCount(
            self.tabla.rowCount()
        )

        self.tabla_fija.setHorizontalHeaderLabels([
            "Día",
            "N.º Afiliación",
        ])

        self.tabla_fija.verticalHeader().setVisible(
            False
        )

        self.tabla_fija.setSelectionMode(
            QAbstractItemView.NoSelection
        )

        self.tabla_fija.setEditTriggers(
            QAbstractItemView.NoEditTriggers
        )

        self.tabla_fija.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )

        self.tabla_fija.setVerticalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )

        self.tabla_fija.setVerticalScrollMode(
            QAbstractItemView.ScrollPerPixel
        )

        header_fijo = (
            self.tabla_fija.horizontalHeader()
        )

        header_fijo.setSectionResizeMode(
            0,
            QHeaderView.ResizeToContents
        )

        header_fijo.setSectionResizeMode(
            1,
            QHeaderView.Stretch
        )

        self.tabla_fija.setFixedWidth(245)

        for fila in range(
            self.tabla.rowCount()
        ):

            campo_dia = self.tabla.cellWidget(
                fila,
                0
            )

            campo_afiliacion = self.tabla.cellWidget(
                fila,
                1
            )

            dia_fijo = QLineEdit(
                campo_dia.text()
                if campo_dia is not None
                else ""
            )

            dia_fijo.setValidator(
                QIntValidator(
                    1,
                    31,
                    dia_fijo
                )
            )

            dia_fijo.setAlignment(
                Qt.AlignCenter
            )

            afiliacion_fija = QLineEdit(
                campo_afiliacion.text()
                if campo_afiliacion is not None
                else ""
            )

            self.tabla_fija.setCellWidget(
                fila,
                0,
                dia_fijo
            )

            self.tabla_fija.setCellWidget(
                fila,
                1,
                afiliacion_fija
            )

            if campo_dia is not None:

                campo_dia.textChanged.connect(
                    dia_fijo.setText
                )

                dia_fijo.textChanged.connect(
                    campo_dia.setText
                )

            if campo_afiliacion is not None:

                campo_afiliacion.textChanged.connect(
                    afiliacion_fija.setText
                )

                afiliacion_fija.textChanged.connect(
                    campo_afiliacion.setText
                )

        self.tabla.setColumnHidden(
            0,
            True
        )

        self.tabla.setColumnHidden(
            1,
            True
        )

        self.tabla.verticalScrollBar().valueChanged.connect(
            self.tabla_fija.verticalScrollBar().setValue
        )

        self.tabla_fija.verticalScrollBar().valueChanged.connect(
            self.tabla.verticalScrollBar().setValue
        )

        self.sincronizar_alturas_tablas()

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
            self.tabla_fija
        )

        layout_tablas.addWidget(
            self.tabla,
            1
        )

        tabla_layout.addWidget(
            contenedor_tablas
        )

        botones_filas = QHBoxLayout()

        btn_agregar_fila = QPushButton(
            "+ Agregar fila"
        )

        btn_quitar_fila = QPushButton(
            "− Quitar fila"
        )

        btn_agregar_fila.clicked.connect(
            self.agregar_fila
        )

        btn_quitar_fila.clicked.connect(
            self.quitar_fila
        )

        botones_filas.addWidget(
            btn_agregar_fila
        )

        botones_filas.addWidget(
            btn_quitar_fila
        )

        botones_filas.addStretch()

        tabla_layout.addLayout(
            botones_filas
        )

        vertical.addWidget(
            grupo_tabla
        )


        self.label_totales = QLabel()

        self.label_totales.setWordWrap(
            True
        )

        self.label_totales.setObjectName(
            "totales"
        )

        vertical.addWidget(
            self.label_totales
        )


        grupo_obs = QGroupBox(
            "Observaciones"
        )

        obs_layout = QVBoxLayout(
            grupo_obs
        )

        self.observaciones = QLineEdit()

        obs_layout.addWidget(
            self.observaciones
        )

        vertical.addWidget(
            grupo_obs
        )

        scroll.setWidget(
            contenido
        )

        principal.addWidget(
            scroll
        )


        botones = QHBoxLayout()

        self.btn_nuevo = QPushButton(
            "Nuevo"
        )

        self.btn_guardar = QPushButton(
            "Guardar"
        )

        self.btn_consultar = QPushButton(
            "Consultar"
        )

        self.btn_eliminar = QPushButton(
            "Eliminar"
        )

        self.btn_pdf = QPushButton(
            "Generar PDF"
        )

        self.btn_salir = QPushButton(
            "Salir"
        )

        self.btn_nuevo.clicked.connect(
            self.limpiar
        )

        self.btn_guardar.clicked.connect(
            self.guardar
        )

        self.btn_consultar.clicked.connect(
            self.consultar
        )

        self.btn_eliminar.clicked.connect(
            self.eliminar
        )

        self.btn_pdf.clicked.connect(
            self.generar_pdf
        )

        self.btn_salir.clicked.connect(
            self.close
        )

        for boton in [
            self.btn_nuevo,
            self.btn_guardar,
            self.btn_consultar,
            self.btn_eliminar,
            self.btn_pdf,
            self.btn_salir,
        ]:

            boton.setMinimumHeight(
                42
            )

            botones.addWidget(
                boton
            )

        principal.addLayout(
            botones
        )

        self.actualizar_totales()


    def preparar_fila(
        self,
        fila
    ):

        dia = QLineEdit()

        dia.setValidator(
            QIntValidator(
                1,
                31,
                dia
            )
        )

        dia.setAlignment(
            Qt.AlignCenter
        )

        afiliacion = QLineEdit()

        self.tabla.setCellWidget(
            fila,
            0,
            dia
        )

        self.tabla.setCellWidget(
            fila,
            1,
            afiliacion
        )

        for columna in range(
            2,
            len(COLUMNAS)
        ):

            check = QCheckBox()

            check.stateChanged.connect(
                self.actualizar_totales
            )

            contenedor = QWidget()

            layout = QHBoxLayout(
                contenedor
            )

            layout.setContentsMargins(
                0,
                0,
                0,
                0
            )

            layout.setSpacing(0)

            layout.setAlignment(
                Qt.AlignCenter
            )

            layout.addWidget(
                check
            )

            self.tabla.setCellWidget(
                fila,
                columna,
                contenedor
            )

    def obtener_checkbox(
        self,
        fila,
        columna
    ):

        contenedor = self.tabla.cellWidget(
            fila,
            columna
        )

        if contenedor is None:
            return None

        return contenedor.findChild(
            QCheckBox
        )


    def sincronizar_alturas_tablas(self):

        if not hasattr(self, "tabla"):
            return

        if not hasattr(self, "tabla_fija"):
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
            58,
            int(58 * factor)
        )

        self.tabla.horizontalHeader().setFixedHeight(
            alto_encabezado
        )

        self.tabla_fija.horizontalHeader().setFixedHeight(
            alto_encabezado
        )

        self.tabla.verticalHeader().setDefaultSectionSize(
            alto_fila
        )

        self.tabla_fija.verticalHeader().setDefaultSectionSize(
            alto_fila
        )

        cantidad = min(
            self.tabla.rowCount(),
            self.tabla_fija.rowCount()
        )

        for fila in range(cantidad):

            self.tabla.setRowHeight(
                fila,
                alto_fila
            )

            self.tabla_fija.setRowHeight(
                fila,
                alto_fila
            )


    def agregar_fila(self):

        fila = self.tabla.rowCount()

        self.tabla.insertRow(
            fila
        )

        self.preparar_fila(
            fila
        )

        if hasattr(
            self,
            "tabla_fija"
        ):

            self.tabla_fija.insertRow(
                fila
            )

            campo_dia = self.tabla.cellWidget(
                fila,
                0
            )

            campo_afiliacion = self.tabla.cellWidget(
                fila,
                1
            )

            dia_fijo = QLineEdit()

            dia_fijo.setValidator(
                QIntValidator(
                    1,
                    31,
                    dia_fijo
                )
            )

            dia_fijo.setAlignment(
                Qt.AlignCenter
            )

            afiliacion_fija = QLineEdit()

            self.tabla_fija.setCellWidget(
                fila,
                0,
                dia_fijo
            )

            self.tabla_fija.setCellWidget(
                fila,
                1,
                afiliacion_fija
            )

            if campo_dia is not None:

                campo_dia.textChanged.connect(
                    dia_fijo.setText
                )

                dia_fijo.textChanged.connect(
                    campo_dia.setText
                )

            if campo_afiliacion is not None:

                campo_afiliacion.textChanged.connect(
                    afiliacion_fija.setText
                )

                afiliacion_fija.textChanged.connect(
                    campo_afiliacion.setText
                )

            self.sincronizar_alturas_tablas()

    def quitar_fila(self):

        fila = self.tabla.currentRow()

        if fila < 0:

            fila = (
                self.tabla.rowCount()
                - 1
            )

        if fila >= 0:

            self.tabla.removeRow(
                fila
            )

            if hasattr(
                self,
                "tabla_fija"
            ):

                self.tabla_fija.removeRow(
                    fila
                )

        self.actualizar_totales()


    def validar_datos(self):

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

    def obtener_registros(self):

        registros = []

        for fila in range(
            self.tabla.rowCount()
        ):

            dia_widget = self.tabla.cellWidget(
                fila,
                0
            )

            afiliacion_widget = self.tabla.cellWidget(
                fila,
                1
            )

            dia = (
                dia_widget.text().strip()
                if dia_widget
                else ""
            )

            afiliacion = (
                afiliacion_widget.text().strip()
                if afiliacion_widget
                else ""
            )


            if not dia and not afiliacion:

                tiene_marca = False

                for columna in range(
                    2,
                    len(COLUMNAS)
                ):

                    check = self.obtener_checkbox(
                        fila,
                        columna
                    )

                    if (
                        check is not None
                        and check.isChecked()
                    ):

                        tiene_marca = True
                        break

                if not tiene_marca:
                    continue

            if not dia or not afiliacion:

                raise ValueError(
                    f"La fila {fila + 1} debe tener día y número de afiliación."
                )

            registro = {
                "dia": int(dia),
                "afiliacion": afiliacion,
            }

            for columna in range(
                2,
                len(COLUMNAS)
            ):

                clave = COLUMNAS[
                    columna
                ][0]

                check = self.obtener_checkbox(
                    fila,
                    columna
                )

                registro[clave] = (
                    1
                    if check
                    and check.isChecked()
                    else 0
                )

            registros.append(
                registro
            )

        return registros


    def calcular_totales_tabla(self):

        totales = {
            clave: 0
            for clave, _ in COLUMNAS[2:]
        }

        for fila in range(
            self.tabla.rowCount()
        ):

            for columna in range(
                2,
                len(COLUMNAS)
            ):

                check = self.obtener_checkbox(
                    fila,
                    columna
                )

                if (
                    check is not None
                    and check.isChecked()
                ):

                    clave = COLUMNAS[
                        columna
                    ][0]

                    totales[clave] += 1

        return totales

    def actualizar_totales(self, *args):

        t = self.calcular_totales_tabla()

        ins_orales = (
            t["ins_oral_baja"]
            + t["ins_oral_alta"]
        )

        sub_orales = (
            t["sub_oral_baja"]
            + t["sub_oral_alta"]
        )

        morb_orales = (
            t["morb_oral_baja"]
            + t["morb_oral_alta"]
        )

        falla_orales = (
            t["falla_oral_baja"]
            + t["falla_oral_alta"]
        )

        self.label_totales.setText(
            "TOTALES DEL PERÍODO  |  "
            f"Inscripción Orales: {ins_orales}  |  "
            f"DIU: {t['ins_diu']}  |  "
            f"Iny. mensual: {t['ins_iny_mensual']}  |  "
            f"Iny. trimestral: {t['ins_iny_trimestral']}  ||  "
            f"Subsecuentes Orales: {sub_orales}  |  "
            f"DIU: {t['sub_diu']}  ||  "
            f"Morbilidad Orales: {morb_orales}  |  "
            f"Fallas Orales: {falla_orales}"
        )


    def guardar(self):

        if not self.validar_datos():
            return

        try:

            registros = self.obtener_registros()

            if not registros:

                QMessageBox.warning(
                    self,
                    "Sin registros",
                    "No hay consultas para guardar."
                )

                return

            guardar_consultas_periodo(
                self.centro_codigo.text(),
                self.centro_nombre.text(),
                int(self.mes.text()),
                int(self.anio.text()),
                self.responsable.text(),
                self.observaciones.text(),
                registros
            )

            QMessageBox.information(
                self,
                "Guardado",
                (
                    "El registro diario fue guardado correctamente.\n\n"
                    "Los totales ya pueden reflejarse en el Formulario 1."
                )
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Error",
                str(error)
            )


    def consultar(self):

        dialogo = DialogoPeriodos(
            self
        )

        if (
            dialogo.exec()
            != QDialog.Accepted
        ):

            return

        seleccion = dialogo.seleccion

        registros = obtener_consultas_periodo(
            seleccion["centro_codigo"],
            seleccion["mes"],
            seleccion["anio"]
        )

        if not registros:
            return

        self.limpiar()

        self.centro_codigo.setText(
            seleccion["centro_codigo"]
        )

        self.mes.setText(
            str(
                seleccion["mes"]
            )
        )

        self.anio.setText(
            str(
                seleccion["anio"]
            )
        )

        self.centro_nombre.setText(
            registros[0][
                "centro_atencion"
            ]
        )

        self.responsable.setText(
            registros[0].get(
                "responsable",
                RESPONSABLE_PREDETERMINADO
            )
            or RESPONSABLE_PREDETERMINADO
        )

        self.observaciones.setText(
            registros[0].get(
                "observaciones",
                ""
            )
            or ""
        )

        while (
            self.tabla.rowCount()
            < len(registros)
        ):

            self.agregar_fila()

        for fila, registro in enumerate(
            registros
        ):

            self.tabla.cellWidget(
                fila,
                0
            ).setText(
                str(
                    registro["dia"]
                )
            )

            self.tabla.cellWidget(
                fila,
                1
            ).setText(
                registro["afiliacion"]
            )

            for columna in range(
                2,
                len(COLUMNAS)
            ):

                clave = COLUMNAS[
                    columna
                ][0]

                check = self.obtener_checkbox(
                    fila,
                    columna
                )

                if check is not None:

                    check.setChecked(
                        bool(
                            registro.get(
                                clave,
                                0
                            )
                        )
                    )

        self.actualizar_totales()


    def eliminar(self):

        dialogo = DialogoPeriodos(
            self
        )

        if (
            dialogo.exec()
            != QDialog.Accepted
        ):

            return

        seleccion = dialogo.seleccion

        respuesta = QMessageBox.question(
            self,
            "Eliminar período",
            (
                f"¿Eliminar todas las consultas de "
                f"{seleccion['mes']}/{seleccion['anio']}?"
            ),
            QMessageBox.Yes
            | QMessageBox.No,
            QMessageBox.No
        )

        if respuesta != QMessageBox.Yes:
            return

        eliminar_consultas_periodo(
            seleccion["centro_codigo"],
            seleccion["mes"],
            seleccion["anio"]
        )

        QMessageBox.information(
            self,
            "Eliminado",
            "El período fue eliminado."
        )


    def limpiar(self):

        self.mes.clear()
        self.anio.clear()
        self.responsable.setText(
            RESPONSABLE_PREDETERMINADO
        )
        self.observaciones.clear()

        while (
            self.tabla.rowCount()
            > 15
        ):

            self.tabla.removeRow(
                self.tabla.rowCount()
                - 1
            )

        for fila in range(
            self.tabla.rowCount()
        ):

            self.tabla.cellWidget(
                fila,
                0
            ).clear()

            self.tabla.cellWidget(
                fila,
                1
            ).clear()

            for columna in range(
                2,
                len(COLUMNAS)
            ):

                check = self.obtener_checkbox(
                    fila,
                    columna
                )

                if check:
                    check.setChecked(
                        False
                    )

        self.actualizar_totales()


    def generar_pdf(self):

        if not self.validar_datos():
            return

        registros = obtener_consultas_periodo(
            self.centro_codigo.text(),
            int(self.mes.text()),
            int(self.anio.text())
        )

        if not registros:

            QMessageBox.warning(
                self,
                "Guardar primero",
                "Primero guarde el período."
            )

            return

        fecha = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        ruta = (
            CARPETA_PDF
            / (
                "Registro_Diario_Consultas_"
                f"{self.mes.text()}_"
                f"{self.anio.text()}_"
                f"{fecha}.pdf"
            )
        )

        crear_pdf(
            registros,
            ruta
        )

        QMessageBox.information(
            self,
            "PDF generado",
            f"PDF creado en:\n{ruta}"
        )
        os.startfile(str(ruta))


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

        self.sincronizar_alturas_tablas()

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
                font-size: 18px;
                font-weight: bold;
                padding: 12px;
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
                border-radius: 5px;
                padding: 5px;
                min-height: 24px;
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

            QLabel#totales {
                background-color: #E7F0FA;
                border: 1px solid #B9C9DA;
                padding: 10px;
                font-weight: bold;
                color: #164B83;
            }


            QCheckBox {
                spacing: 0px;
                background: transparent;
            }

            QCheckBox::indicator {
                width: 10px;
                height: 10px;
                border: 1px solid #7A8A9A;
                border-radius: 1px;
                background-color: white;
            }

            QCheckBox::indicator:hover {
                border: 1px solid #1765AD;
            }

            QCheckBox::indicator:checked {
                background-color: #1765AD;
                border: 1px solid #1765AD;
            }
        """)


def crear_pdf(
    registros,
    ruta
):

    c = canvas.Canvas(
        str(ruta),
        pagesize=landscape(A4)
    )

    ancho, alto = landscape(A4)

    primero = registros[0]

    c.setFont(
        "Helvetica-Bold",
        13
    )

    c.drawCentredString(
        ancho / 2,
        alto - 25,
        "CENTRO DE SALUD DEMOSTRATIVO"
    )

    c.setFont(
        "Helvetica-Bold",
        11
    )

    c.drawCentredString(
        ancho / 2,
        alto - 42,
        "PROGRAMA DE PLANIFICACIÓN FAMILIAR"
    )

    c.drawCentredString(
        ancho / 2,
        alto - 58,
        "C - REGISTRO DIARIO DE CONSULTAS MÉDICAS"
    )

    c.setFont(
        "Helvetica",
        8
    )

    c.drawString(
        25,
        alto - 80,
        (
            f"Centro: {primero['centro_codigo']} - "
            f"{primero['centro_atencion']}"
        )
    )

    c.drawRightString(
        ancho - 25,
        alto - 80,
        (
            f"Mes: {primero['mes']}   "
            f"Año: {primero['anio']}"
        )
    )

    c.drawString(
        25,
        alto - 90,
        (
            "Responsable: "
            f"{primero.get('responsable', RESPONSABLE_PREDETERMINADO)}"
        )
    )


    encabezados = [
        "Día",
        "Afiliación",
        "INS\nOrales",
        "INS\nDIU",
        "INS\nIny M",
        "INS\nIny T",
        "INS\nEst.",
        "INS\nImpl.",
        "NORMAL\nOrales",
        "NORMAL\nDIU",
        "NORMAL\nIny M",
        "NORMAL\nIny T",
        "MORB.\nOrales",
        "MORB.\nDIU",
        "MORB.\nIny M",
        "MORB.\nIny T",
        "FALLA\nOrales",
        "FALLA\nDIU",
        "FALLA\nIny M",
        "FALLA\nIny T",
    ]

    data = [
        encabezados
    ]

    for r in registros:

        data.append([
            r["dia"],
            r["afiliacion"],
            r["ins_orales"],
            r["ins_diu"],
            r["ins_iny_mensual"],
            r["ins_iny_trimestral"],
            r["ins_esterilizacion"],
            r["ins_implante"],
            r["sub_orales"],
            r["sub_diu"],
            r["sub_iny_mensual"],
            r["sub_iny_trimestral"],
            r["morb_orales"],
            r["morb_diu"],
            r["morb_iny_mensual"],
            r["morb_iny_trimestral"],
            r["falla_orales"],
            r["falla_diu"],
            r["falla_iny_mensual"],
            r["falla_iny_trimestral"],
        ])


    totals = obtener_totales_consultas(
        primero["centro_codigo"],
        primero["mes"],
        primero["anio"]
    )

    data.append([
        "TOTAL",
        "",
        totals["ins_orales"],
        totals["ins_diu"],
        totals["ins_iny_mensual"],
        totals["ins_iny_trimestral"],
        totals["ins_esterilizacion"],
        totals["ins_implante"],
        totals["sub_orales"],
        totals["sub_diu"],
        totals["sub_iny_mensual"],
        totals["sub_iny_trimestral"],
        totals["morb_orales"],
        totals["morb_diu"],
        totals["morb_iny_mensual"],
        totals["morb_iny_trimestral"],
        totals["falla_orales"],
        totals["falla_diu"],
        totals["falla_iny_mensual"],
        totals["falla_iny_trimestral"],
    ])

    col_widths = [
        25,
        70,
    ] + [36] * 18

    tabla = Table(
        data,
        colWidths=col_widths,
        repeatRows=1
    )

    tabla.setStyle(
        TableStyle([
            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor("#D9E7F5")
            ),
            (
                "FONTNAME",
                (0, 0),
                (-1, 0),
                "Helvetica-Bold"
            ),
            (
                "FONTNAME",
                (0, -1),
                (-1, -1),
                "Helvetica-Bold"
            ),
            (
                "FONTSIZE",
                (0, 0),
                (-1, -1),
                5.5
            ),
            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.4,
                colors.black
            ),
            (
                "ALIGN",
                (0, 0),
                (-1, -1),
                "CENTER"
            ),
            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "MIDDLE"
            ),
        ])
    )

    _, tabla_h = tabla.wrap(
        ancho - 30,
        alto - 110
    )

    tabla.drawOn(
        c,
        15,
        alto - 95 - tabla_h
    )

    c.save()


if __name__ == "__main__":

    app = QApplication(
        sys.argv
    )

    ventana = Formulario3()

    ventana.show()

    sys.exit(
        app.exec()
    )
