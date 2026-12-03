import sys
import sqlite3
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
    QStackedWidget,
    QMessageBox,
    QDialog,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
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
    guardar_informe_anticonceptivos,
    listar_informes_anticonceptivos,
    obtener_informe_anticonceptivos,
    buscar_informe_anticonceptivos,
    modificar_informe_anticonceptivos,
    eliminar_informe_anticonceptivos,
    conectar,
)


def carpeta_base():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent

    return Path(__file__).resolve().parent


CARPETA_PDF = (
    carpeta_base()
    / "PDF"
    / "Formulario_2_Anticonceptivos"
)

CARPETA_PDF.mkdir(
    parents=True,
    exist_ok=True
)

CARPETA_PDF.mkdir(
    parents=True,
    exist_ok=True
)


CENTRO_CODIGO = "90000"


ENTREGADOS_DESDE_FORM4 = {
    "diu_t_cobre": "diu_cobre",
    "total_condones": "condones",
    "iny_mensual": "iny_mensual",
    "iny_trimestral": "iny_trimestral",
    "implante": "implante",
}


COLUMNA_ORALES_FORM4 = "oral"


FILAS_METODOS = [
    ("orales_dosis_baja_1", "Orales - Dosis baja (*)"),
    ("orales_dosis_baja_2", "Orales - Dosis baja (**)"),
    ("orales_dosis_baja_3", "Orales - Dosis baja (***)"),
    ("orales_dosis_alta", "Orales - Dosis alta"),
    ("total_orales", "Total orales", True),

    ("diu_t_cobre", "DIU - T de Cobre"),
    ("diu_otro", "DIU - (*)"),
    ("total_diu", "Total DIU", True),

    ("total_condones", "Total de condones"),
    ("total_tabletas_vaginales", "Total de tabletas vaginales"),

    ("iny_mensual", "Inyectable - Mensual (*)"),
    ("iny_trimestral", "Inyectable - Trimestral (*)"),
    ("total_inyectable", "Total de inyectable", True),

    ("total_anillo", "Total de anillo"),
    ("implante", "Implante"),

    ("otros_1", "Otros 1"),
    ("otros_2", "Otros 2"),
]


COLUMNAS_AJUSTES = [
    ("dia", "Día"),
    ("oral_baja_1", "Oral baja (*)"),
    ("oral_baja_2", "Oral baja (**)"),
    ("oral_baja_3", "Oral baja (***)"),
    ("oral_alta", "Oral alta"),
    ("diu_cobre", "DIU T cobre"),
    ("diu_otro", "DIU (*)"),
    ("condones", "Condones"),
    ("tabletas_vaginales", "Tabletas vaginales"),
    ("iny_mensual_1", "Iny. mensual (*)"),
    ("iny_mensual_2", "Iny. mensual (**)"),
    ("iny_trimestral", "Iny. trimestral (*)"),
    ("anillo", "Anillo"),
    ("justificacion", "Justificación de ajuste"),
]


class CampoNumerico(QLineEdit):

    def seleccionar_cero(self):

        if self.text() == "0":
            self.selectAll()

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


class DialogoRegistros(QDialog):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.registro_id = None

        self.setWindowTitle(
            "Consultar informes mensuales de anticonceptivos"
        )

        self.resize(900, 480)

        layout = QVBoxLayout(self)

        titulo = QLabel("Informes guardados")
        titulo.setStyleSheet("""
            font-size: 19px;
            font-weight: bold;
            color: #164B83;
        """)
        layout.addWidget(titulo)

        self.tabla = QTableWidget()
        self.tabla.setColumnCount(6)

        self.tabla.setHorizontalHeaderLabels([
            "ID",
            "Mes",
            "Año",
            "Centro de atención",
            "Responsable",
            "Fecha de creación",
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

        btn_seleccionar = QPushButton("Seleccionar")
        btn_cancelar = QPushButton("Cancelar")

        btn_seleccionar.clicked.connect(self.seleccionar)
        btn_cancelar.clicked.connect(self.reject)

        botones.addStretch()
        botones.addWidget(btn_seleccionar)
        botones.addWidget(btn_cancelar)

        layout.addLayout(botones)

        self.cargar_registros()

    def cargar_registros(self):
        registros = listar_informes_anticonceptivos()

        self.tabla.setRowCount(len(registros))

        for fila, registro in enumerate(registros):
            valores = [
                registro["id"],
                registro["mes"],
                registro["anio"],
                registro["centro_atencion"],
                registro["responsable"],
                registro["fecha_creacion"],
            ]

            for columna, valor in enumerate(valores):
                item = QTableWidgetItem(
                    str(valor if valor is not None else "")
                )
                self.tabla.setItem(
                    fila,
                    columna,
                    item
                )

    def seleccionar(self, *args):
        fila = self.tabla.currentRow()

        if fila < 0:
            QMessageBox.warning(
                self,
                "Seleccionar registro",
                "Seleccione un registro de la tabla."
            )
            return

        item = self.tabla.item(fila, 0)

        if item is None:
            return

        self.registro_id = int(item.text())
        self.accept()


class Formulario2(QWidget):

    def __init__(self):
        super().__init__()

        crear_tablas()

        self.registro_actual = None

        self.campos_metodos = {}
        self.campos_observaciones = {}
        self.campos_ajustes = []

        self.setWindowTitle(
            "DEMO - Informe Mensual - Entrega de Anticonceptivos"
        )

        self.resize(1250, 820)
        self.setMinimumSize(900, 650)

        self.crear_interfaz()
        self.aplicar_estilos()

    
        self.configurar_zoom_accesible()


    def crear_interfaz(self):

        principal = QVBoxLayout(self)
        principal.setContentsMargins(0, 0, 0, 0)
        principal.setSpacing(0)

        encabezado = QLabel(
            "CENTRO DE SALUD DEMOSTRATIVO\n"
            "PROGRAMA DE PLANIFICACIÓN FAMILIAR\n"
            "INFORME MENSUAL - ENTREGA DE ANTICONCEPTIVOS"
        )

        encabezado.setObjectName("encabezado")
        encabezado.setAlignment(Qt.AlignCenter)
        encabezado.setMinimumHeight(105)

        principal.addWidget(encabezado)

        self.paginas = QStackedWidget()

        self.pagina1 = self.crear_pantalla_1()
        self.pagina2 = self.crear_pantalla_2()

        self.paginas.addWidget(self.pagina1)
        self.paginas.addWidget(self.pagina2)

        principal.addWidget(self.paginas)


    def crear_campo_numerico(self, permitir_signo=False):

        campo = CampoNumerico()
        campo.setText("0")
        campo.setAlignment(Qt.AlignRight)
        campo.setMinimumWidth(75)
        campo.setMaximumHeight(34)

        if permitir_signo:

            from PySide6.QtGui import QRegularExpressionValidator
            from PySide6.QtCore import QRegularExpression

            expresion = QRegularExpression(r"^-?\d{0,9}$")

            campo.setValidator(
                QRegularExpressionValidator(
                    expresion,
                    campo
                )
            )

        else:

            campo.setValidator(
                QIntValidator(
                    0,
                    999999999,
                    campo
                )
            )

        return campo


    def crear_pantalla_1(self):

        pagina = QWidget()
        layout = QVBoxLayout(pagina)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.NoFrame)

        contenido = QWidget()
        vertical = QVBoxLayout(contenido)

        vertical.setContentsMargins(20, 18, 20, 18)
        vertical.setSpacing(14)


        grupo_datos = QGroupBox("Datos generales")
        grid_datos = QGridLayout(grupo_datos)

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
        self.anio.setPlaceholderText("Ejemplo: 2026")
        self.anio.setValidator(QIntValidator(1900, 9999, self.anio))

        self.centro_atencion = QLineEdit()
        self.centro_atencion.setText(
            "Centro de Salud Demostrativo"
        )

        self.responsable = SelectorResponsable(
            self,
            RESPONSABLE_PREDETERMINADO
        )

        grid_datos.addWidget(QLabel("Mes:"), 0, 0)
        grid_datos.addWidget(self.mes, 0, 1)

        grid_datos.addWidget(QLabel("Año:"), 0, 2)
        grid_datos.addWidget(self.anio, 0, 3)

        grid_datos.addWidget(
            QLabel("Centro de Atención y sello:"),
            1,
            0
        )
        grid_datos.addWidget(
            self.centro_atencion,
            1,
            1,
            1,
            3
        )

        grid_datos.addWidget(
            QLabel("Nombre y firma del responsable:"),
            2,
            0
        )
        grid_datos.addWidget(
            self.responsable,
            2,
            1,
            1,
            3
        )

        vertical.addWidget(grupo_datos)


        grupo_tabla = QGroupBox(
            "Control mensual de anticonceptivos"
        )

        tabla_layout = QVBoxLayout(grupo_tabla)

        self.tabla_metodos = QTableWidget()
        self.tabla_metodos.setColumnCount(7)

        self.tabla_metodos.setHorizontalHeaderLabels([
            "Método",
            "Saldo inicial del mes",
            "Recibido este mes",
            "Ajustes (+) o (-)",
            "Entregado este mes",
            "Saldo al final del mes",
            "Observaciones",
        ])

        self.tabla_metodos.setRowCount(
            len(FILAS_METODOS)
        )

        self.tabla_metodos.setAlternatingRowColors(True)

        self.tabla_metodos.verticalHeader().setVisible(False)

        self.tabla_metodos.setSelectionMode(
            QAbstractItemView.NoSelection
        )

        self.tabla_metodos.setEditTriggers(
            QAbstractItemView.NoEditTriggers
        )

        header = self.tabla_metodos.horizontalHeader()
        header.setSectionResizeMode(
            0,
            QHeaderView.ResizeToContents
        )

        for col in range(1, 6):
            header.setSectionResizeMode(
                col,
                QHeaderView.Stretch
            )

        header.setSectionResizeMode(
            6,
            QHeaderView.Stretch
        )

        for fila, item_fila in enumerate(FILAS_METODOS):

            clave = item_fila[0]
            nombre = item_fila[1]
            es_total = len(item_fila) >= 3 and item_fila[2]

            nombre_item = QTableWidgetItem(nombre)
            nombre_item.setFlags(
                nombre_item.flags()
                & ~Qt.ItemIsEditable
            )

            if es_total:
                fuente = nombre_item.font()
                fuente.setBold(True)
                nombre_item.setFont(fuente)

            self.tabla_metodos.setItem(
                fila,
                0,
                nombre_item
            )

            saldo_inicial = self.crear_campo_numerico()
            recibido = self.crear_campo_numerico()
            ajustes = self.crear_campo_numerico(
                permitir_signo=True
            )
            entregado = self.crear_campo_numerico()
            saldo_final = self.crear_campo_numerico()

            saldo_final.setReadOnly(True)

            observacion = QLineEdit()

            self.campos_metodos[clave] = {
                "saldo_inicial": saldo_inicial,
                "recibido": recibido,
                "ajustes": ajustes,
                "entregado": entregado,
                "saldo_final": saldo_final,
            }

            self.campos_observaciones[clave] = observacion

            self.tabla_metodos.setCellWidget(
                fila,
                1,
                saldo_inicial
            )

            self.tabla_metodos.setCellWidget(
                fila,
                2,
                recibido
            )

            self.tabla_metodos.setCellWidget(
                fila,
                3,
                ajustes
            )

            self.tabla_metodos.setCellWidget(
                fila,
                4,
                entregado
            )

            self.tabla_metodos.setCellWidget(
                fila,
                5,
                saldo_final
            )

            self.tabla_metodos.setCellWidget(
                fila,
                6,
                observacion
            )

            for campo in [
                saldo_inicial,
                recibido,
                ajustes,
                entregado,
            ]:
                campo.textChanged.connect(
                    lambda _, k=clave:
                    self.calcular_saldo_final(k)
                )

            self.calcular_saldo_final(clave)

        self.tabla_metodos.resizeRowsToContents()

        self.conectar_totales_automaticos()

        tabla_layout.addWidget(self.tabla_metodos)

        vertical.addWidget(grupo_tabla)

        scroll.setWidget(contenido)
        layout.addWidget(scroll)


        botones = QHBoxLayout()

        btn_nuevo = self.crear_boton(
            "Nuevo",
            self.nuevo
        )

        btn_modificar = self.crear_boton(
            "Modificar",
            self.seleccionar_para_modificar
        )

        btn_eliminar = self.crear_boton(
            "Eliminar",
            self.eliminar
        )

        btn_consultar = self.crear_boton(
            "Consultar",
            self.consultar
        )

        btn_actualizar = self.crear_boton(
            "Actualizar entregados",
            lambda: self.actualizar_entregados_desde_form4(
                mostrar_mensaje=True
            )
        )

        btn_pdf = self.crear_boton(
            "Generar PDF",
            self.generar_pdf
        )

        btn_siguiente = self.crear_boton(
            "Siguiente →",
            self.ir_pantalla_2
        )

        btn_salir = self.crear_boton(
            "Salir",
            self.close
        )

        for boton in [
            btn_nuevo,
            btn_modificar,
            btn_eliminar,
            btn_consultar,
            btn_actualizar,
            btn_pdf,
            btn_siguiente,
            btn_salir,
        ]:
            botones.addWidget(boton)

        layout.addLayout(botones)

        return pagina


    def crear_pantalla_2(self):

        pagina = QWidget()
        layout = QVBoxLayout(pagina)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.NoFrame)

        contenido = QWidget()
        vertical = QVBoxLayout(contenido)

        vertical.setContentsMargins(20, 18, 20, 18)
        vertical.setSpacing(14)

        titulo = QLabel(
            "CONTROL DE CANTIDAD DE PRODUCTOS EN AJUSTES"
        )

        titulo.setAlignment(Qt.AlignCenter)
        titulo.setStyleSheet("""
            font-size: 17px;
            font-weight: bold;
            color: #164B83;
            padding: 8px;
        """)

        vertical.addWidget(titulo)

        self.tabla_ajustes = QTableWidget()
        self.tabla_ajustes.setColumnCount(
            len(COLUMNAS_AJUSTES)
        )

        self.tabla_ajustes.setHorizontalHeaderLabels(
            [nombre for _, nombre in COLUMNAS_AJUSTES]
        )


        self.tabla_ajustes.setRowCount(31)
        self.tabla_ajustes.verticalHeader().setVisible(False)

        self.tabla_ajustes.setAlternatingRowColors(True)


        self.tabla_ajustes.setVerticalScrollMode(
            QAbstractItemView.ScrollPerPixel
        )

        header = self.tabla_ajustes.horizontalHeader()

        for col in range(
            len(COLUMNAS_AJUSTES) - 1
        ):
            header.setSectionResizeMode(
                col,
                QHeaderView.ResizeToContents
            )

        header.setSectionResizeMode(
            len(COLUMNAS_AJUSTES) - 1,
            QHeaderView.Stretch
        )

        for fila in range(31):

            fila_campos = {}

            for columna, (clave, _) in enumerate(
                COLUMNAS_AJUSTES
            ):

                if clave == "dia":
                    campo = QLineEdit(
                        str(fila + 1)
                    )
                    campo.setReadOnly(True)
                    campo.setAlignment(
                        Qt.AlignCenter
                    )

                elif clave == "justificacion":
                    campo = QLineEdit()
                    campo.setPlaceholderText(
                        "Justificación"
                    )

                else:
                    campo = self.crear_campo_numerico(
                        permitir_signo=True
                    )

                fila_campos[clave] = campo

                self.tabla_ajustes.setCellWidget(
                    fila,
                    columna,
                    campo
                )

            self.campos_ajustes.append(
                fila_campos
            )


        self.tabla_dias_fija = QTableWidget()
        self.tabla_dias_fija.setColumnCount(1)
        self.tabla_dias_fija.setRowCount(31)
        self.tabla_dias_fija.setHorizontalHeaderLabels(
            ["Día"]
        )

        self.tabla_dias_fija.verticalHeader().setVisible(False)
        self.tabla_dias_fija.setSelectionMode(
            QAbstractItemView.NoSelection
        )
        self.tabla_dias_fija.setEditTriggers(
            QAbstractItemView.NoEditTriggers
        )

        self.tabla_dias_fija.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAlwaysOn
        )


        self.tabla_dias_fija.horizontalScrollBar().setEnabled(
            False
        )
        self.tabla_dias_fija.setVerticalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )

        self.tabla_dias_fija.setVerticalScrollMode(
            QAbstractItemView.ScrollPerPixel
        )

        self.tabla_dias_fija.horizontalHeader().setSectionResizeMode(
            0,
            QHeaderView.Stretch
        )

        self.tabla_dias_fija.setFixedWidth(95)

        for fila in range(31):
            item_dia = QTableWidgetItem(
                str(fila + 1)
            )
            item_dia.setTextAlignment(
                Qt.AlignCenter
            )
            item_dia.setFlags(
                item_dia.flags()
                & ~Qt.ItemIsEditable
            )
            self.tabla_dias_fija.setItem(
                fila,
                0,
                item_dia
            )


        self.tabla_ajustes.setColumnHidden(
            0,
            True
        )


        self.tabla_ajustes.verticalScrollBar().valueChanged.connect(
            self.tabla_dias_fija.verticalScrollBar().setValue
        )

        self.tabla_dias_fija.verticalScrollBar().valueChanged.connect(
            self.tabla_ajustes.verticalScrollBar().setValue
        )


        self.sincronizar_alturas_ajustes()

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
            self.tabla_dias_fija
        )
        layout_tablas.addWidget(
            self.tabla_ajustes,
            1
        )

        vertical.addWidget(
            contenedor_tablas
        )


        grupo_totales = QGroupBox("Totales")
        grid_totales = QGridLayout(grupo_totales)

        self.campos_totales_ajustes = {}

        columnas_totalizables = [
            (clave, nombre)
            for clave, nombre in COLUMNAS_AJUSTES
            if clave not in ("dia", "justificacion")
        ]

        for indice, (clave, nombre) in enumerate(
            columnas_totalizables
        ):

            fila = indice // 4
            col = (indice % 4) * 2

            etiqueta = QLabel(nombre)

            campo_total = QLineEdit("0")
            campo_total.setReadOnly(True)
            campo_total.setAlignment(Qt.AlignRight)

            self.campos_totales_ajustes[clave] = campo_total

            grid_totales.addWidget(
                etiqueta,
                fila,
                col
            )

            grid_totales.addWidget(
                campo_total,
                fila,
                col + 1
            )

        vertical.addWidget(grupo_totales)


        for fila_campos in self.campos_ajustes:
            for clave, campo in fila_campos.items():
                if clave not in (
                    "dia",
                    "justificacion"
                ):
                    campo.textChanged.connect(
                        self.calcular_totales_ajustes
                    )

        scroll.setWidget(contenido)
        layout.addWidget(scroll)

        botones = QHBoxLayout()

        btn_anterior = self.crear_boton(
            "← Anterior",
            self.ir_pantalla_1
        )

        btn_guardar = self.crear_boton(
            "Guardar",
            self.guardar
        )

        btn_cancelar = self.crear_boton(
            "Cancelar",
            self.cancelar
        )

        botones.addStretch()
        botones.addWidget(btn_anterior)
        botones.addWidget(btn_guardar)
        botones.addWidget(btn_cancelar)
        botones.addStretch()

        layout.addLayout(botones)

        return pagina


    def sincronizar_alturas_ajustes(self):

        if not hasattr(
            self,
            "tabla_ajustes"
        ):
            return

        if not hasattr(
            self,
            "tabla_dias_fija"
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

        self.tabla_ajustes.horizontalHeader().setFixedHeight(
            alto_encabezado
        )

        self.tabla_dias_fija.horizontalHeader().setFixedHeight(
            alto_encabezado
        )

        self.tabla_ajustes.verticalHeader().setDefaultSectionSize(
            alto_fila
        )

        self.tabla_dias_fija.verticalHeader().setDefaultSectionSize(
            alto_fila
        )

        cantidad = min(
            self.tabla_ajustes.rowCount(),
            self.tabla_dias_fija.rowCount()
        )

        for fila in range(cantidad):

            self.tabla_ajustes.setRowHeight(
                fila,
                alto_fila
            )

            self.tabla_dias_fija.setRowHeight(
                fila,
                alto_fila
            )


    def crear_boton(self, texto, funcion):

        boton = QPushButton(texto)
        boton.setMinimumHeight(42)
        boton.setCursor(Qt.PointingHandCursor)
        boton.clicked.connect(funcion)

        return boton


    def tabla_existe(self, nombre_tabla):

        try:
            with conectar() as conexion:
                fila = conexion.execute(
                    """
                    SELECT name
                    FROM sqlite_master
                    WHERE type = 'table'
                    AND name = ?
                    """,
                    (nombre_tabla,)
                ).fetchone()

                return fila is not None

        except Exception:
            return False

    def obtener_mes_numero(self):

        texto = self.mes.text().strip().lower()

        if not texto:
            return None

        meses = {
            "enero": 1,
            "febrero": 2,
            "marzo": 3,
            "abril": 4,
            "mayo": 5,
            "junio": 6,
            "julio": 7,
            "agosto": 8,
            "septiembre": 9,
            "setiembre": 9,
            "octubre": 10,
            "noviembre": 11,
            "diciembre": 12,
        }

        if texto in meses:
            return meses[texto]

        try:
            numero = int(texto)

            if 1 <= numero <= 12:
                return numero

        except ValueError:
            pass

        return None

    def consultar_entregas_form4(
        self,
        mes,
        anio
    ):

        tabla = "registro_entrega_anticonceptivos"

        if not self.tabla_existe(tabla):
            return None

        columnas = sorted(
            set(
                list(
                    ENTREGADOS_DESDE_FORM4.values()
                )
                + [COLUMNA_ORALES_FORM4]
            )
        )

        expresiones = ", ".join(
            [
                f"COALESCE(SUM({col}), 0) AS {col}"
                for col in columnas
            ]
        )

        try:
            with conectar() as conexion:

                cantidad = conexion.execute(
                    f"""
                    SELECT COUNT(*) AS cantidad
                    FROM {tabla}
                    WHERE centro_codigo = ?
                    AND mes = ?
                    AND anio = ?
                    """,
                    (
                        CENTRO_CODIGO,
                        mes,
                        anio
                    )
                ).fetchone()["cantidad"]

                if cantidad == 0:
                    return None

                fila = conexion.execute(
                    f"""
                    SELECT {expresiones}
                    FROM {tabla}
                    WHERE centro_codigo = ?
                    AND mes = ?
                    AND anio = ?
                    """,
                    (
                        CENTRO_CODIGO,
                        mes,
                        anio
                    )
                ).fetchone()

                return dict(fila)

        except sqlite3.OperationalError:
            return None

    def desbloquear_entregados_automaticos(self):


        for clave in ENTREGADOS_DESDE_FORM4:

            if clave in self.campos_metodos:

                campo = self.campos_metodos[
                    clave
                ]["entregado"]

                campo.setReadOnly(False)
                campo.setToolTip("")
                campo.setStyleSheet("")


        if "total_orales" in self.campos_metodos:

            campo = self.campos_metodos[
                "total_orales"
            ]["entregado"]


            campo.setToolTip("")
            campo.setStyleSheet("")

    def marcar_entregado_automatico(
        self,
        clave,
        valor
    ):

        if clave not in self.campos_metodos:
            return

        campo = self.campos_metodos[
            clave
        ]["entregado"]

        campo.setText(
            str(int(valor or 0))
        )

        campo.setReadOnly(True)

        campo.setToolTip(
            "Dato obtenido del Registro diario "
            "de entrega de anticonceptivos."
        )

        campo.setStyleSheet(
            "background-color: #E9F2FB; "
            "font-weight: bold;"
        )

    def actualizar_entregados_desde_form4(
        self,
        mostrar_mensaje=True
    ):

        mes = self.obtener_mes_numero()

        try:
            anio = int(
                self.anio.text().strip()
            )
        except ValueError:
            anio = None

        if mes is None or anio is None:

            if mostrar_mensaje:

                QMessageBox.information(
                    self,
                    "Mes y año",
                    (
                        "Ingrese un mes válido y el año.\n\n"
                        "Ejemplo: Octubre / 2026"
                    )
                )

            return

        self.desbloquear_entregados_automaticos()

        datos = self.consultar_entregas_form4(
            mes,
            anio
        )

        if datos is None:

            if mostrar_mensaje:
                QMessageBox.information(
                    self,
                    "Sin entregas relacionadas",
                    (
                        "Todavía no existen registros del "
                        "Formulario 4 para ese mes y año.\n\n"
                        "Los campos de entregado permanecen "
                        "editables por ahora."
                    )
                )

            return


        for clave_f2, columna_f4 in (
            ENTREGADOS_DESDE_FORM4.items()
        ):

            self.marcar_entregado_automatico(
                clave_f2,
                datos.get(
                    columna_f4,
                    0
                )
            )


        if "total_orales" in self.campos_metodos:

            total_orales = self.campos_metodos[
                "total_orales"
            ]["entregado"]

            total_orales.setText(
                str(
                    int(
                        datos.get(
                            COLUMNA_ORALES_FORM4,
                            0
                        )
                    )
                )
            )

            total_orales.setReadOnly(True)

            total_orales.setToolTip(
                "Total de orales obtenido del Formulario 4. "
                "Las líneas por dosis siguen siendo manuales "
                "porque el Registro 4 no las separa."
            )

            total_orales.setStyleSheet(
                "background-color: #E9F2FB; "
                "font-weight: bold;"
            )


        self.actualizar_totales_sin_pisar_orales_form4(
            datos
        )

        if mostrar_mensaje:

            QMessageBox.information(
                self,
                "Entregas actualizadas",
                (
                    "Se cargaron desde el Formulario 4 los "
                    "totales de entregado del período.\n\n"
                    "El mismo dato se refleja aquí; no se suma "
                    "nuevamente entre formularios."
                )
            )

    def actualizar_totales_sin_pisar_orales_form4(
        self,
        datos_form4=None
    ):


        self.actualizar_fila_total(
            "total_diu",
            [
                "diu_t_cobre",
                "diu_otro",
            ]
        )

        self.actualizar_fila_total(
            "total_inyectable",
            [
                "iny_mensual",
                "iny_trimestral",
            ]
        )


        claves_orales = [
            "orales_dosis_baja_1",
            "orales_dosis_baja_2",
            "orales_dosis_baja_3",
            "orales_dosis_alta",
        ]

        columnas = [
            "saldo_inicial",
            "recibido",
            "ajustes",
            "saldo_final",
        ]

        for columna in columnas:

            total = sum(
                self.valor_entero(
                    self.campos_metodos[
                        clave
                    ][columna]
                )
                for clave in claves_orales
            )

            self.campos_metodos[
                "total_orales"
            ][columna].setText(
                str(total)
            )

        if datos_form4 is None:


            total_entregado = sum(
                self.valor_entero(
                    self.campos_metodos[
                        clave
                    ]["entregado"]
                )
                for clave in claves_orales
            )

            self.campos_metodos[
                "total_orales"
            ]["entregado"].setText(
                str(total_entregado)
            )


        campos_total = self.campos_metodos[
            "total_orales"
        ]

        saldo_final_total = (
            self.valor_entero(
                campos_total["saldo_inicial"]
            )
            + self.valor_entero(
                campos_total["recibido"]
            )
            + self.valor_entero(
                campos_total["ajustes"]
            )
            - self.valor_entero(
                campos_total["entregado"]
            )
        )

        campos_total["saldo_final"].setText(
            str(saldo_final_total)
        )


    def valor_entero(self, campo):

        texto = campo.text().strip()

        if texto in ("", "-"):
            return 0

        try:
            return int(texto)
        except ValueError:
            return 0

    def calcular_saldo_final(self, clave):

        campos = self.campos_metodos[clave]

        saldo_inicial = self.valor_entero(
            campos["saldo_inicial"]
        )

        recibido = self.valor_entero(
            campos["recibido"]
        )

        ajustes = self.valor_entero(
            campos["ajustes"]
        )

        entregado = self.valor_entero(
            campos["entregado"]
        )

        saldo_final = (
            saldo_inicial
            + recibido
            + ajustes
            - entregado
        )

        campos["saldo_final"].setText(
            str(saldo_final)
        )

    def calcular_totales_ajustes(self):

        for clave, campo_total in (
            self.campos_totales_ajustes.items()
        ):

            total = 0

            for fila_campos in self.campos_ajustes:
                total += self.valor_entero(
                    fila_campos[clave]
                )

            campo_total.setText(
                str(total)
            )


    def calcular_totales_metodos(self):


        total_orales_auto = False

        if "total_orales" in self.campos_metodos:

            campo_entregado = self.campos_metodos[
                "total_orales"
            ]["entregado"]

            total_orales_auto = bool(
                campo_entregado.toolTip()
            )

        if total_orales_auto:

            self.actualizar_totales_sin_pisar_orales_form4(
                datos_form4={"activo": True}
            )

        else:

            self.actualizar_fila_total(
                "total_orales",
                [
                    "orales_dosis_baja_1",
                    "orales_dosis_baja_2",
                    "orales_dosis_baja_3",
                    "orales_dosis_alta",
                ]
            )

        self.actualizar_fila_total(
            "total_diu",
            [
                "diu_t_cobre",
                "diu_otro",
            ]
        )

        self.actualizar_fila_total(
            "total_inyectable",
            [
                "iny_mensual",
                "iny_trimestral",
            ]
        )

    def actualizar_fila_total(
        self,
        clave_total,
        claves_componentes
    ):

        columnas = [
            "saldo_inicial",
            "recibido",
            "ajustes",
            "entregado",
            "saldo_final",
        ]

        for columna in columnas:

            total = 0

            for clave in claves_componentes:

                if clave not in self.campos_metodos:
                    continue

                campo = self.campos_metodos[
                    clave
                ][columna]

                total += self.valor_entero(
                    campo
                )

            if clave_total in self.campos_metodos:

                self.campos_metodos[
                    clave_total
                ][columna].setText(
                    str(total)
                )

    def conectar_totales_automaticos(self):

        claves_fuente = [
            "orales_dosis_baja_1",
            "orales_dosis_baja_2",
            "orales_dosis_baja_3",
            "orales_dosis_alta",
            "diu_t_cobre",
            "diu_otro",
            "iny_mensual",
            "iny_trimestral",
        ]

        columnas_fuente = [
            "saldo_inicial",
            "recibido",
            "ajustes",
            "entregado",
        ]

        for clave in claves_fuente:

            if clave not in self.campos_metodos:
                continue

            for columna in columnas_fuente:

                self.campos_metodos[
                    clave
                ][columna].textChanged.connect(
                    self.calcular_totales_metodos
                )


        for clave_total in [
            "total_orales",
            "total_diu",
            "total_inyectable",
        ]:

            if clave_total not in self.campos_metodos:
                continue

            for campo in self.campos_metodos[
                clave_total
            ].values():

                campo.setReadOnly(True)

            self.campos_observaciones[
                clave_total
            ].setReadOnly(True)

        self.calcular_totales_metodos()


    def ir_pantalla_1(self):
        self.paginas.setCurrentIndex(0)

    def ir_pantalla_2(self):

        if not self.validar_datos_generales():
            return

        self.paginas.setCurrentIndex(1)


    def validar_datos_generales(self):

        if not self.mes.text().strip():
            QMessageBox.warning(
                self,
                "Campo obligatorio",
                "Debe ingresar el mes."
            )
            self.mes.setFocus()
            return False

        if not self.anio.text().strip():
            QMessageBox.warning(
                self,
                "Campo obligatorio",
                "Debe ingresar el año."
            )
            self.anio.setFocus()
            return False

        if not self.centro_atencion.text().strip():
            QMessageBox.warning(
                self,
                "Campo obligatorio",
                "Debe ingresar el centro de atención."
            )
            self.centro_atencion.setFocus()
            return False

        return True


    def obtener_datos_metodos(self):

        datos = {}

        for clave, campos in self.campos_metodos.items():

            datos[clave] = {
                "saldo_inicial": self.valor_entero(
                    campos["saldo_inicial"]
                ),
                "recibido": self.valor_entero(
                    campos["recibido"]
                ),
                "ajustes": self.valor_entero(
                    campos["ajustes"]
                ),
                "entregado": self.valor_entero(
                    campos["entregado"]
                ),
                "saldo_final": self.valor_entero(
                    campos["saldo_final"]
                ),
                "observaciones": (
                    self.campos_observaciones[clave]
                    .text()
                    .strip()
                )
            }

        return datos

    def obtener_ajustes_diarios(self):

        registros = []

        for fila_campos in self.campos_ajustes:

            registro = {}

            for clave, campo in fila_campos.items():

                if clave == "justificacion":
                    registro[clave] = (
                        campo.text().strip()
                    )

                elif clave == "dia":
                    registro[clave] = (
                        campo.text().strip()
                    )

                else:
                    registro[clave] = (
                        self.valor_entero(campo)
                    )

            registros.append(registro)

        return registros


    def limpiar(self):

        self.registro_actual = None

        self.mes.clear()
        self.anio.clear()

        self.centro_atencion.setText(
            "Centro de Salud Demostrativo"
        )

        self.responsable.setText(
            RESPONSABLE_PREDETERMINADO
        )

        for clave, campos in self.campos_metodos.items():

            if clave in (
                "total_orales",
                "total_diu",
                "total_inyectable",
            ):
                continue

            campos["saldo_inicial"].setText("0")
            campos["recibido"].setText("0")
            campos["ajustes"].setText("0")
            campos["entregado"].setText("0")
            self.calcular_saldo_final(clave)

            self.campos_observaciones[
                clave
            ].clear()

        self.calcular_totales_metodos()

        for fila, fila_campos in enumerate(
            self.campos_ajustes
        ):

            for clave, campo in fila_campos.items():

                if clave == "dia":
                    campo.setText(str(fila + 1))

                elif clave == "justificacion":
                    campo.clear()

                else:
                    campo.setText("0")

        self.desbloquear_entregados_automaticos()
        self.calcular_totales_metodos()
        self.calcular_totales_ajustes()
        self.paginas.setCurrentIndex(0)


    def nuevo(self):

        if self.registro_actual is not None:

            respuesta = QMessageBox.question(
                self,
                "Nuevo informe",
                (
                    "Hay un informe seleccionado.\n\n"
                    "¿Desea comenzar uno nuevo?"
                ),
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )

            if respuesta != QMessageBox.Yes:
                return

        self.limpiar()


    def guardar(self):

        if not self.validar_datos_generales():
            return

        mes = self.mes.text().strip()
        anio = self.anio.text().strip()
        centro = self.centro_atencion.text().strip()
        responsable = self.responsable.text().strip()

        datos = self.obtener_datos_metodos()
        ajustes_diarios = self.obtener_ajustes_diarios()

        try:

            if self.registro_actual is None:

                existente = buscar_informe_anticonceptivos(
                    mes,
                    anio,
                    centro
                )

                if existente is not None:
                    QMessageBox.warning(
                        self,
                        "Registro duplicado",
                        (
                            "Ya existe un informe para "
                            "ese mes, año y centro.\n\n"
                            "Utilice Modificar."
                        )
                    )
                    return

                self.registro_actual = (
                    guardar_informe_anticonceptivos(
                        mes,
                        anio,
                        centro,
                        responsable,
                        datos,
                        ajustes_diarios
                    )
                )

                mensaje = (
                    "Informe guardado correctamente."
                )

            else:

                modificado = (
                    modificar_informe_anticonceptivos(
                        self.registro_actual,
                        mes,
                        anio,
                        centro,
                        responsable,
                        datos,
                        ajustes_diarios
                    )
                )

                if not modificado:
                    QMessageBox.warning(
                        self,
                        "Registro no encontrado",
                        "No se encontró el informe."
                    )
                    return

                mensaje = (
                    "Informe modificado correctamente."
                )

            QMessageBox.information(
                self,
                "Operación exitosa",
                mensaje
            )

            self.ir_pantalla_1()

        except sqlite3.IntegrityError:
            QMessageBox.warning(
                self,
                "Registro duplicado",
                (
                    "Ya existe un informe con "
                    "ese mes, año y centro."
                )
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Error",
                (
                    "No se pudo guardar el informe.\n\n"
                    f"Detalle: {error}"
                )
            )


    def seleccionar_registro(self):

        dialogo = DialogoRegistros(self)

        if dialogo.exec() != QDialog.Accepted:
            return None

        return dialogo.registro_id

    def cargar_registro(self, registro_id):

        registro = obtener_informe_anticonceptivos(
            registro_id
        )

        if registro is None:
            QMessageBox.warning(
                self,
                "Registro no encontrado",
                "No se encontró el informe."
            )
            return False

        self.registro_actual = registro["id"]

        self.mes.setText(registro["mes"])
        self.anio.setText(registro["anio"])

        self.centro_atencion.setText(
            registro["centro_atencion"]
        )

        self.responsable.setText(
            registro["responsable"] or RESPONSABLE_PREDETERMINADO
        )

        datos = registro["datos"]

        for clave, campos in self.campos_metodos.items():

            if clave in (
                "total_orales",
                "total_diu",
                "total_inyectable",
            ):
                continue

            valores = datos.get(clave, {})

            campos["saldo_inicial"].setText(
                str(valores.get("saldo_inicial", 0))
            )

            campos["recibido"].setText(
                str(valores.get("recibido", 0))
            )

            campos["ajustes"].setText(
                str(valores.get("ajustes", 0))
            )

            campos["entregado"].setText(
                str(valores.get("entregado", 0))
            )

            self.calcular_saldo_final(clave)

            self.campos_observaciones[
                clave
            ].setText(
                str(
                    valores.get(
                        "observaciones",
                        ""
                    )
                )
            )

        self.calcular_totales_metodos()

        ajustes = registro["ajustes_diarios"]

        for fila, fila_campos in enumerate(
            self.campos_ajustes
        ):

            if fila >= len(ajustes):
                break

            registro_dia = ajustes[fila]

            for clave, campo in fila_campos.items():

                if clave == "dia":
                    campo.setText(
                        str(
                            registro_dia.get(
                                "dia",
                                fila + 1
                            )
                        )
                    )

                elif clave == "justificacion":
                    campo.setText(
                        str(
                            registro_dia.get(
                                clave,
                                ""
                            )
                        )
                    )

                else:
                    campo.setText(
                        str(
                            registro_dia.get(
                                clave,
                                0
                            )
                        )
                    )

        self.calcular_totales_ajustes()
        self.ir_pantalla_1()


        self.actualizar_entregados_desde_form4(
            mostrar_mensaje=False
        )

        return True

    def consultar(self):

        registro_id = self.seleccionar_registro()

        if registro_id is None:
            return

        self.cargar_registro(registro_id)

    def seleccionar_para_modificar(self):

        registro_id = self.seleccionar_registro()

        if registro_id is None:
            return

        if self.cargar_registro(registro_id):
            QMessageBox.information(
                self,
                "Modificar informe",
                (
                    "Puede modificar los datos.\n\n"
                    "Al finalizar presione Siguiente "
                    "y luego Guardar."
                )
            )


    def eliminar(self):

        registro_id = self.seleccionar_registro()

        if registro_id is None:
            return

        respuesta = QMessageBox.question(
            self,
            "Eliminar informe",
            (
                "¿Desea eliminar el informe seleccionado?\n\n"
                "Esta acción no se puede deshacer."
            ),
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if respuesta != QMessageBox.Yes:
            return

        try:
            eliminado = (
                eliminar_informe_anticonceptivos(
                    registro_id
                )
            )

            if eliminado:

                if self.registro_actual == registro_id:
                    self.limpiar()

                QMessageBox.information(
                    self,
                    "Informe eliminado",
                    "El informe fue eliminado correctamente."
                )

            else:
                QMessageBox.warning(
                    self,
                    "Registro no encontrado",
                    "No se encontró el informe."
                )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Error",
                str(error)
            )


    def cancelar(self):

        respuesta = QMessageBox.question(
            self,
            "Cancelar",
            (
                "¿Desea cancelar la operación?\n\n"
                "Se limpiará el formulario."
            ),
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if respuesta == QMessageBox.Yes:
            self.limpiar()


    def generar_pdf(self):

        if self.registro_actual is None:
            QMessageBox.warning(
                self,
                "Guardar primero",
                (
                    "Primero debe guardar el informe "
                    "antes de generar el PDF."
                )
            )
            return

        try:

            registro = obtener_informe_anticonceptivos(
                self.registro_actual
            )

            if registro is None:
                QMessageBox.warning(
                    self,
                    "Registro no encontrado",
                    "No se encontró el informe."
                )
                return

            fecha = datetime.now().strftime(
                "%Y%m%d_%H%M%S"
            )

            nombre = (
                f"Informe_Mensual_Anticonceptivos_"
                f"{self.registro_actual}_{fecha}.pdf"
            )

            ruta = CARPETA_PDF / nombre

            crear_pdf_informe_anticonceptivos(
                registro,
                ruta
            )

            QMessageBox.information(
                self,
                "PDF generado",
                (
                    "El PDF se generó correctamente.\n\n"
                    f"Ubicación:\n{ruta}"
                )
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Error al generar PDF",
                str(error)
            )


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

        self.sincronizar_alturas_ajustes()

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
                font-size: 12px;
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

            QLineEdit:focus {
                border: 2px solid #1765AD;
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

            QPushButton:pressed {
                background-color: #08365F;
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
                padding: 6px;
                border: 1px solid #C8D8E8;
            }

            QScrollArea {
                border: none;
            }

            QCheckBox {
    spacing: 6px;
    background: transparent;
}

QCheckBox::indicator {
    width: 10px;
    height: 10px;
    border: 1px solid #7A8A9A;
    border-radius: 2px;
    background-color: white;
}

QCheckBox::indicator:hover {
    border: 2px solid #1765AD;
}

QCheckBox::indicator:checked {
    background-color: #1765AD;
    border: 1px solid #1765AD;
}
        """)


def texto_pdf(c, texto, x, y, tamano=8, negrita=False):

    fuente = (
        "Helvetica-Bold"
        if negrita
        else "Helvetica"
    )

    c.setFont(fuente, tamano)

    texto = str(
        texto if texto is not None else ""
    )

    texto = texto.encode(
        "cp1252",
        errors="replace"
    ).decode("cp1252")

    c.drawString(x, y, texto)


def crear_pdf_informe_anticonceptivos(
    registro,
    ruta
):

    c = canvas.Canvas(
        str(ruta),
        pagesize=landscape(A4)
    )

    ancho, alto = landscape(A4)


    c.setFont("Helvetica-Bold", 13)
    c.drawCentredString(
        ancho / 2,
        alto - 28,
        "CENTRO DE SALUD DEMOSTRATIVO"
    )

    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(
        ancho / 2,
        alto - 45,
        "PROGRAMA DE PLANIFICACIÓN FAMILIAR"
    )

    c.drawCentredString(
        ancho / 2,
        alto - 62,
        "INFORME MENSUAL - ENTREGA DE ANTICONCEPTIVOS"
    )

    texto_pdf(
        c,
        f"MES: {registro['mes']}",
        40,
        alto - 88,
        9,
        True
    )

    texto_pdf(
        c,
        f"AÑO: {registro['anio']}",
        260,
        alto - 88,
        9,
        True
    )

    texto_pdf(
        c,
        f"Centro de Atención y sello: {registro['centro_atencion']}",
        40,
        alto - 108,
        8
    )

    texto_pdf(
        c,
        f"Nombre y firma del responsable: {registro['responsable']}",
        40,
        alto - 126,
        8
    )

    datos = registro["datos"]

    tabla_data = [[
        "Método",
        "Saldo inicial\nmes",
        "Recibido\neste mes",
        "Ajustes\n(+/-)",
        "Entregado\neste mes",
        "Saldo final\nmes",
        "Observaciones",
    ]]

    for fila_info in FILAS_METODOS:

        clave = fila_info[0]
        nombre = fila_info[1]

        valores = datos.get(clave, {})

        tabla_data.append([
            nombre,
            valores.get("saldo_inicial", 0),
            valores.get("recibido", 0),
            valores.get("ajustes", 0),
            valores.get("entregado", 0),
            valores.get("saldo_final", 0),
            valores.get("observaciones", ""),
        ])

    tabla = Table(
        tabla_data,
        colWidths=[
            165,
            75,
            75,
            65,
            75,
            75,
            170,
        ],
        repeatRows=1
    )

    tabla.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#D9E7F5")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 7),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (1, 1), (5, -1), "CENTER"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))

    _, tabla_h = tabla.wrap(
        ancho - 70,
        alto - 160
    )

    tabla.drawOn(
        c,
        35,
        alto - 145 - tabla_h
    )

    c.showPage()


    c.setFont("Helvetica-Bold", 12)

    c.drawCentredString(
        ancho / 2,
        alto - 30,
        "CONTROL DE CANTIDAD DE PRODUCTOS EN AJUSTES"
    )

    ajustes = registro["ajustes_diarios"]

    encabezados = [
        nombre
        for _, nombre in COLUMNAS_AJUSTES
    ]

    data_ajustes = [encabezados]

    for registro_dia in ajustes:
        data_ajustes.append([
            registro_dia.get(clave, "")
            for clave, _ in COLUMNAS_AJUSTES
        ])


    fila_total = ["TOTAL"]

    for clave, _ in COLUMNAS_AJUSTES[1:]:

        if clave == "justificacion":
            fila_total.append("")

        else:
            total = sum(
                int(r.get(clave, 0) or 0)
                for r in ajustes
            )
            fila_total.append(total)

    data_ajustes.append(fila_total)

    col_widths = [
        28,
        42,
        42,
        42,
        42,
        42,
        42,
        48,
        50,
        48,
        48,
        48,
        42,
        175,
    ]

    tabla2 = Table(
        data_ajustes,
        colWidths=col_widths,
        repeatRows=1
    )

    tabla2.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#D9E7F5")),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 5.8),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.black),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (-2, -1), "CENTER"),
        ("LEFTPADDING", (0, 0), (-1, -1), 2),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))

    _, tabla2_h = tabla2.wrap(
        ancho - 40,
        alto - 80
    )

    tabla2.drawOn(
        c,
        20,
        alto - 50 - tabla2_h
    )

    c.save()


if __name__ == "__main__":

    app = QApplication(sys.argv)

    ventana = Formulario2()
    ventana.show()

    sys.exit(app.exec())
