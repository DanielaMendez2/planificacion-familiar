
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

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QIntValidator, QKeySequence, QShortcut

from responsables import SelectorResponsable, RESPONSABLE_PREDETERMINADO

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.platypus import Table, TableStyle

from database import (
    crear_tablas,
    guardar_entregas_periodo,
    obtener_entregas_periodo,
    listar_periodos_entregas,
    eliminar_entregas_periodo,
    obtener_totales_entregas,
)


CENTRO_CODIGO = "900000"
CENTRO_NOMBRE = "Centro de Salud Demostrativo"


def carpeta_base():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent

    return Path(__file__).resolve().parent


CARPETA_PDF = (
    carpeta_base()
    / "PDF"
    / "Formulario_4_Entregas"
)

CARPETA_PDF.mkdir(
    parents=True,
    exist_ok=True
)

CARPETA_PDF.mkdir(
    parents=True,
    exist_ok=True
)


class CampoNumerico(QLineEdit):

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


class DialogoPeriodos(QDialog):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.seleccion = None

        self.setWindowTitle(
            "Consultar entregas de anticonceptivos"
        )

        self.resize(
            850,
            450
        )

        layout = QVBoxLayout(self)

        titulo = QLabel(
            "Períodos guardados"
        )

        titulo.setStyleSheet("""
            font-size: 18px;
            font-weight: bold;
            color: #164B83;
        """)

        layout.addWidget(
            titulo
        )

        self.tabla = QTableWidget()

        self.tabla.setColumnCount(
            6
        )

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

        layout.addWidget(
            self.tabla
        )

        botones = QHBoxLayout()

        btn_abrir = QPushButton(
            "Seleccionar"
        )

        btn_cancelar = QPushButton(
            "Cancelar"
        )

        btn_abrir.clicked.connect(
            self.seleccionar
        )

        btn_cancelar.clicked.connect(
            self.reject
        )

        botones.addStretch()
        botones.addWidget(btn_abrir)
        botones.addWidget(btn_cancelar)

        layout.addLayout(
            botones
        )

        self.cargar()

    def cargar(self):

        registros = (
            listar_periodos_entregas()
        )

        self.tabla.setRowCount(
            len(registros)
        )

        for fila, registro in enumerate(
            registros
        ):

            valores = [
                registro[
                    "centro_codigo"
                ],
                registro[
                    "centro_atencion"
                ],
                registro["mes"],
                registro["anio"],
                registro["registros"],
                registro[
                    "fecha_creacion"
                ],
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
            "centro_codigo":
                self.tabla.item(
                    fila,
                    0
                ).text(),

            "mes":
                int(
                    self.tabla.item(
                        fila,
                        2
                    ).text()
                ),

            "anio":
                int(
                    self.tabla.item(
                        fila,
                        3
                    ).text()
                ),
        }

        self.accept()


class Formulario4(QWidget):

    def __init__(self):

        super().__init__()

        crear_tablas()

        self.setWindowTitle(
            "DEMO - Registro Diario de Entrega de Anticonceptivos"
        )

        self.resize(
            1300,
            800
        )

        self.setMinimumSize(
            900,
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

        principal.setSpacing(
            0
        )

        encabezado = QLabel(
            "CENTRO DE SALUD DEMOSTRATIVO\n"
            "SUBDIRECCIÓN DE SALUD\n"
            "COMPONENTE DE PLANIFICACIÓN FAMILIAR\n"
            "A - REGISTRO DIARIO DE ENTREGA DE ANTICONCEPTIVOS"
        )

        encabezado.setObjectName(
            "encabezado"
        )

        encabezado.setAlignment(
            Qt.AlignCenter
        )

        encabezado.setMinimumHeight(
            120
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

        grid = QGridLayout(
            datos
        )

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
            "Cantidades entregadas de anticonceptivos"
        )

        tabla_layout = QVBoxLayout(
            grupo_tabla
        )

        self.tabla = QTableWidget()

        self.tabla.setColumnCount(
            10
        )

        self.tabla.setHorizontalHeaderLabels([
            "Día",
            "N.º Afiliación",
            "Primera entrega\nusuaria (marcar)",
            "Primera entrega\nusuario (marcar)",
            "Anovulatorios\norales",
            "DIU T. de\nCobre",
            "Condones",
            "Inyectable\nMensual",
            "Inyectable\nTrimestral",
            "Implante",
        ])

        self.tabla.setRowCount(
            20
        )

        self.tabla.verticalHeader().setVisible(
            False
        )

        self.tabla.setAlternatingRowColors(
            True
        )

        header = (
            self.tabla.horizontalHeader()
        )

        header.setSectionResizeMode(
            QHeaderView.Stretch
        )

        self.tabla.setColumnWidth(
            1,
            150
        )

        for fila in range(
            self.tabla.rowCount()
        ):

            self.preparar_fila(
                fila
            )

        tabla_layout.addWidget(
            self.tabla
        )

        nota = QLabel(
            "En las columnas de «Primera entrega» no se escribe un número. "
            "Marque la casilla «Sí» cuando corresponda."
        )

        nota.setWordWrap(True)

        nota.setStyleSheet(
            "background-color: #E7F0FA; "
            "padding: 7px; "
            "border: 1px solid #C8D8E8;"
        )

        tabla_layout.addWidget(
            nota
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


        grupo_totales = QGroupBox(
            "Totales"
        )

        grid_totales = QGridLayout(
            grupo_totales
        )

        self.total_oral = self.crear_total()
        self.total_diu = self.crear_total()
        self.total_condones = self.crear_total()
        self.total_iny_mensual = self.crear_total()
        self.total_iny_trimestral = self.crear_total()
        self.total_implante = self.crear_total()

        self.total_primera_usuaria = self.crear_total()
        self.total_primera_usuario = self.crear_total()

        campos_total = [
            (
                "Total anovulatorios orales:",
                self.total_oral
            ),
            (
                "Total DIU T. de Cobre:",
                self.total_diu
            ),
            (
                "Total condones:",
                self.total_condones
            ),
            (
                "Total inyectable mensual:",
                self.total_iny_mensual
            ),
            (
                "Total inyectable trimestral:",
                self.total_iny_trimestral
            ),
            (
                "Total implante:",
                self.total_implante
            ),
            (
                "Total usuarias 1.ª entrega:",
                self.total_primera_usuaria
            ),
            (
                "Total usuarios 1.ª entrega:",
                self.total_primera_usuario
            ),
        ]

        for indice, (
            texto,
            campo
        ) in enumerate(
            campos_total
        ):

            fila = (
                indice // 2
            )

            columna = (
                indice % 2
            ) * 2

            grid_totales.addWidget(
                QLabel(texto),
                fila,
                columna
            )

            grid_totales.addWidget(
                campo,
                fila,
                columna + 1
            )

        vertical.addWidget(
            grupo_totales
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

        dia = CampoNumerico()

        dia.setText("")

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

        primera_usuaria = QCheckBox("Sí")
        primera_usuario = QCheckBox("Sí")

        primera_usuaria.setToolTip(
            "Marque esta casilla si es la primera entrega a una usuaria."
        )

        primera_usuario.setToolTip(
            "Marque esta casilla si es la primera entrega a un usuario."
        )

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

        self.tabla.setCellWidget(
            fila,
            2,
            self.contenedor_check(
                primera_usuaria
            )
        )

        self.tabla.setCellWidget(
            fila,
            3,
            self.contenedor_check(
                primera_usuario
            )
        )

        primera_usuaria.stateChanged.connect(
            self.actualizar_totales
        )

        primera_usuario.stateChanged.connect(
            self.actualizar_totales
        )

        for columna in range(
            4,
            10
        ):

            campo = CampoNumerico()
            campo.setText("0")

            campo.setValidator(
                QIntValidator(
                    0,
                    999999999,
                    campo
                )
            )

            campo.setAlignment(
                Qt.AlignRight
            )

            campo.textChanged.connect(
                self.actualizar_totales
            )

            self.tabla.setCellWidget(
                fila,
                columna,
                campo
            )

    def contenedor_check(
        self,
        check
    ):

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

        layout.setAlignment(
            Qt.AlignCenter
        )

        layout.addWidget(
            check
        )

        return contenedor

    def obtener_check(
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

    def crear_total(self):

        campo = QLineEdit("0")

        campo.setReadOnly(
            True
        )

        campo.setAlignment(
            Qt.AlignRight
        )

        return campo

    def agregar_fila(self):

        fila = self.tabla.rowCount()

        self.tabla.insertRow(
            fila
        )

        self.preparar_fila(
            fila
        )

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

        self.actualizar_totales()


    def valor_entero(
        self,
        campo
    ):

        texto = campo.text().strip()

        if not texto:
            return 0

        try:
            return int(texto)

        except ValueError:
            return 0

    def calcular_totales_tabla(self):

        totales = {
            "oral": 0,
            "diu_cobre": 0,
            "condones": 0,
            "iny_mensual": 0,
            "iny_trimestral": 0,
            "implante": 0,
            "primera_entrega_usuaria": 0,
            "primera_entrega_usuario": 0,
        }

        for fila in range(
            self.tabla.rowCount()
        ):

            check_usuaria = (
                self.obtener_check(
                    fila,
                    2
                )
            )

            check_usuario = (
                self.obtener_check(
                    fila,
                    3
                )
            )

            if (
                check_usuaria
                and check_usuaria.isChecked()
            ):
                totales[
                    "primera_entrega_usuaria"
                ] += 1

            if (
                check_usuario
                and check_usuario.isChecked()
            ):
                totales[
                    "primera_entrega_usuario"
                ] += 1

            columnas = {
                "oral": 4,
                "diu_cobre": 5,
                "condones": 6,
                "iny_mensual": 7,
                "iny_trimestral": 8,
                "implante": 9,
            }

            for clave, columna in (
                columnas.items()
            ):

                campo = self.tabla.cellWidget(
                    fila,
                    columna
                )

                if campo:

                    totales[clave] += (
                        self.valor_entero(
                            campo
                        )
                    )

        return totales

    def actualizar_totales(
        self,
        *args
    ):

        t = self.calcular_totales_tabla()

        self.total_oral.setText(
            str(t["oral"])
        )

        self.total_diu.setText(
            str(t["diu_cobre"])
        )

        self.total_condones.setText(
            str(t["condones"])
        )

        self.total_iny_mensual.setText(
            str(t["iny_mensual"])
        )

        self.total_iny_trimestral.setText(
            str(t["iny_trimestral"])
        )

        self.total_implante.setText(
            str(t["implante"])
        )

        self.total_primera_usuaria.setText(
            str(
                t[
                    "primera_entrega_usuaria"
                ]
            )
        )

        self.total_primera_usuario.setText(
            str(
                t[
                    "primera_entrega_usuario"
                ]
            )
        )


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

    def obtener_registros(self):

        registros = []

        for fila in range(
            self.tabla.rowCount()
        ):

            dia_widget = (
                self.tabla.cellWidget(
                    fila,
                    0
                )
            )

            afiliacion_widget = (
                self.tabla.cellWidget(
                    fila,
                    1
                )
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

            valores = []

            for columna in range(
                4,
                10
            ):

                campo = (
                    self.tabla.cellWidget(
                        fila,
                        columna
                    )
                )

                valores.append(
                    self.valor_entero(
                        campo
                    )
                    if campo
                    else 0
                )

            check_usuaria = (
                self.obtener_check(
                    fila,
                    2
                )
            )

            check_usuario = (
                self.obtener_check(
                    fila,
                    3
                )
            )

            tiene_datos = (
                bool(dia)
                or bool(afiliacion)
                or any(valores)
                or (
                    check_usuaria
                    and check_usuaria.isChecked()
                )
                or (
                    check_usuario
                    and check_usuario.isChecked()
                )
            )

            if not tiene_datos:
                continue

            if not dia or not afiliacion:

                raise ValueError(
                    f"La fila {fila + 1} debe tener día y número de afiliación."
                )

            registro = {
                "dia": int(dia),
                "afiliacion": afiliacion,

                "primera_entrega_usuaria":
                    1
                    if (
                        check_usuaria
                        and check_usuaria.isChecked()
                    )
                    else 0,

                "primera_entrega_usuario":
                    1
                    if (
                        check_usuario
                        and check_usuario.isChecked()
                    )
                    else 0,

                "oral": valores[0],
                "diu_cobre": valores[1],
                "condones": valores[2],
                "iny_mensual": valores[3],
                "iny_trimestral": valores[4],
                "implante": valores[5],
            }

            registros.append(
                registro
            )

        return registros


    def guardar(self):

        if not self.validar():
            return

        try:

            registros = self.obtener_registros()

            if not registros:

                QMessageBox.warning(
                    self,
                    "Sin registros",
                    "No hay entregas para guardar."
                )

                return

            guardar_entregas_periodo(
                self.centro_codigo.text(),
                self.centro_nombre.text(),
                int(self.mes.text()),
                int(self.anio.text()),
                self.responsable.text(),
                registros
            )

            QMessageBox.information(
                self,
                "Guardado",
                (
                    "El registro diario fue guardado correctamente.\n\n"
                    "Estos totales ya pueden reflejarse en "
                    "Formulario 1 y Formulario 2."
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

        seleccion = (
            dialogo.seleccion
        )

        registros = (
            obtener_entregas_periodo(
                seleccion[
                    "centro_codigo"
                ],
                seleccion["mes"],
                seleccion["anio"]
            )
        )

        if not registros:
            return

        self.limpiar()

        self.centro_codigo.setText(
            seleccion[
                "centro_codigo"
            ]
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

            check_usuaria = (
                self.obtener_check(
                    fila,
                    2
                )
            )

            check_usuario = (
                self.obtener_check(
                    fila,
                    3
                )
            )

            if check_usuaria:

                check_usuaria.setChecked(
                    bool(
                        registro[
                            "primera_entrega_usuaria"
                        ]
                    )
                )

            if check_usuario:

                check_usuario.setChecked(
                    bool(
                        registro[
                            "primera_entrega_usuario"
                        ]
                    )
                )

            valores = [
                registro["oral"],
                registro["diu_cobre"],
                registro["condones"],
                registro["iny_mensual"],
                registro["iny_trimestral"],
                registro["implante"],
            ]

            for indice, columna in enumerate(
                range(
                    4,
                    10
                )
            ):

                self.tabla.cellWidget(
                    fila,
                    columna
                ).setText(
                    str(
                        valores[indice]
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
                f"¿Eliminar todas las entregas de "
                f"{seleccion['mes']}/{seleccion['anio']}?"
            ),
            QMessageBox.Yes
            | QMessageBox.No,
            QMessageBox.No
        )

        if respuesta != QMessageBox.Yes:
            return

        eliminar_entregas_periodo(
            seleccion[
                "centro_codigo"
            ],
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

        while (
            self.tabla.rowCount()
            > 20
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

            check_usuaria = (
                self.obtener_check(
                    fila,
                    2
                )
            )

            check_usuario = (
                self.obtener_check(
                    fila,
                    3
                )
            )

            if check_usuaria:
                check_usuaria.setChecked(
                    False
                )

            if check_usuario:
                check_usuario.setChecked(
                    False
                )

            for columna in range(
                4,
                10
            ):

                self.tabla.cellWidget(
                    fila,
                    columna
                ).setText(
                    "0"
                )

        self.actualizar_totales()


    def generar_pdf(self):

        if not self.validar():
            return

        registros = (
            obtener_entregas_periodo(
                self.centro_codigo.text(),
                int(self.mes.text()),
                int(self.anio.text())
            )
        )

        if not registros:

            QMessageBox.warning(
                self,
                "Guardar primero",
                "Primero guarde el período."
            )

            return

        fecha = (
            datetime.now().strftime(
                "%Y%m%d_%H%M%S"
            )
        )

        ruta = (
            CARPETA_PDF
            / (
                "Registro_Diario_Entrega_"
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

        for tabla in self.findChildren(
            QTableWidget
        ):
            tabla.resizeRowsToContents()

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
        alto - 24,
        "CENTRO DE SALUD DEMOSTRATIVO"
    )

    c.setFont(
        "Helvetica-Bold",
        10
    )

    c.drawCentredString(
        ancho / 2,
        alto - 40,
        "SUBDIRECCIÓN DE SALUD"
    )

    c.drawCentredString(
        ancho / 2,
        alto - 55,
        "COMPONENTE DE PLANIFICACIÓN FAMILIAR"
    )

    c.drawCentredString(
        ancho / 2,
        alto - 70,
        "A - REGISTRO DIARIO DE ENTREGA DE ANTICONCEPTIVOS"
    )

    c.setFont(
        "Helvetica",
        8
    )

    c.drawString(
        28,
        alto - 92,
        (
            f"Centro: {primero['centro_codigo']} - "
            f"{primero['centro_atencion']}"
        )
    )

    c.drawRightString(
        ancho - 28,
        alto - 92,
        (
            f"Mes: {primero['mes']}   "
            f"Año: {primero['anio']}"
        )
    )

    c.drawString(
        28,
        alto - 105,
        (
            "Responsable: "
            f"{primero.get('responsable', RESPONSABLE_PREDETERMINADO)}"
        )
    )

    encabezados = [
        "Día",
        "Afiliación",
        "1.ª entrega\nUsuaria",
        "1.ª entrega\nUsuario",
        "Orales",
        "DIU",
        "Condones",
        "Iny.\nMensual",
        "Iny.\nTrimestral",
        "Implante",
    ]

    data = [
        encabezados
    ]

    for r in registros:

        data.append([
            r["dia"],
            r["afiliacion"],
            "✓"
            if r[
                "primera_entrega_usuaria"
            ]
            else "",
            "✓"
            if r[
                "primera_entrega_usuario"
            ]
            else "",
            r["oral"],
            r["diu_cobre"],
            r["condones"],
            r["iny_mensual"],
            r["iny_trimestral"],
            r["implante"],
        ])

    totales = obtener_totales_entregas(
        primero["centro_codigo"],
        primero["mes"],
        primero["anio"]
    )

    data.append([
        "TOTAL",
        "",
        totales[
            "primera_entrega_usuaria"
        ],
        totales[
            "primera_entrega_usuario"
        ],
        totales["oral"],
        totales["diu_cobre"],
        totales["condones"],
        totales["iny_mensual"],
        totales["iny_trimestral"],
        totales["implante"],
    ])

    tabla = Table(
        data,
        colWidths=[
            35,
            105,
            65,
            65,
            65,
            65,
            65,
            65,
            65,
            65,
        ],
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
                7
            ),
            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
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
        ancho - 50,
        alto - 135
    )

    tabla.drawOn(
        c,
        25,
        alto - 112 - tabla_h
    )

    c.setFont(
        "Helvetica",
        8
    )

    y_pie = (
        alto - 125 - tabla_h
    )

    c.drawString(
        28,
        y_pie,
        (
            "Total cantidades entregadas: "
            f"Orales {totales['oral']} | "
            f"DIU {totales['diu_cobre']} | "
            f"Condones {totales['condones']} | "
            f"Iny. M {totales['iny_mensual']} | "
            f"Iny. T {totales['iny_trimestral']} | "
            f"Implante {totales['implante']}"
        )
    )

    c.drawString(
        28,
        y_pie - 15,
        (
            "Total usuarias 1.ª entrega: "
            f"{totales['primera_entrega_usuaria']}   "
            "Total usuarios 1.ª entrega: "
            f"{totales['primera_entrega_usuario']}"
        )
    )

    c.save()


if __name__ == "__main__":

    app = QApplication(
        sys.argv
    )

    ventana = Formulario4()

    ventana.show()

    sys.exit(
        app.exec()
    )
