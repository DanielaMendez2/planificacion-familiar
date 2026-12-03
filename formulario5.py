
import sys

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

from PySide6.QtCore import Qt, QTimer, QEvent
from PySide6.QtGui import QIntValidator, QKeySequence, QShortcut

from responsables import SelectorResponsable, RESPONSABLE_PREDETERMINADO

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.platypus import Table, TableStyle

from database import (
    crear_tablas,
    guardar_informe_realizaciones,
    obtener_informe_realizaciones,
    listar_informes_realizaciones,
    eliminar_informe_realizaciones,
    obtener_totales_consultas,
    obtener_consultas_periodo,
    obtener_entregas_periodo,
    obtener_primeras_entregas_por_metodo,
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
    / "Formulario_5_Realizaciones"
)

CARPETA_PDF.mkdir(
    parents=True,
    exist_ok=True
)


class CampoNumerico(QLineEdit):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.setText("0")

        self.setValidator(
            QIntValidator(
                0,
                999999999,
                self
            )
        )

        self.setAlignment(
            Qt.AlignRight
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


class DialogoInformes(QDialog):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.registro_id = None

        self.setWindowTitle(
            "Consultar informes mensuales"
        )

        self.resize(
            850,
            450
        )

        layout = QVBoxLayout(self)

        titulo = QLabel(
            "Informes mensuales guardados"
        )

        titulo.setStyleSheet("""
            font-size: 18px;
            font-weight: bold;
            color: #164B83;
        """)

        layout.addWidget(titulo)

        self.tabla = QTableWidget()

        self.tabla.setColumnCount(7)

        self.tabla.setHorizontalHeaderLabels([
            "ID",
            "Centro",
            "Nombre",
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

        layout.addWidget(self.tabla)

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

        layout.addLayout(botones)

        self.cargar()

    def cargar(self):

        registros = (
            listar_informes_realizaciones()
        )

        self.tabla.setRowCount(
            len(registros)
        )

        for fila, registro in enumerate(
            registros
        ):

            valores = [
                registro["id"],
                registro["centro_codigo"],
                registro["centro_atencion"],
                registro["mes"],
                registro["anio"],
                registro["responsable"] or RESPONSABLE_PREDETERMINADO,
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

    def seleccionar(self):

        fila = self.tabla.currentRow()

        if fila < 0:

            QMessageBox.warning(
                self,
                "Seleccionar",
                "Seleccione un informe."
            )

            return

        self.registro_id = int(
            self.tabla.item(
                fila,
                0
            ).text()
        )

        self.accept()


class Formulario5(QWidget):

    def __init__(self):

        super().__init__()

        crear_tablas()

        self.registro_actual = None

        self.campos = {}

        self.setWindowTitle(
            "DEMO - Informe Mensual B - Realizaciones del Programa"
        )

        self.resize(
            1450,
            850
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
            "INFORME MENSUAL “B” - REALIZACIONES DEL PROGRAMA"
        )

        encabezado.setObjectName(
            "encabezado"
        )

        encabezado.setAlignment(
            Qt.AlignCenter
        )

        encabezado.setMinimumHeight(
            110
        )

        principal.addWidget(
            encabezado
        )

        self.paginas = QStackedWidget()

        self.paginas.addWidget(
            self.crear_pagina_1()
        )

        self.paginas.addWidget(
            self.crear_pagina_2()
        )

        principal.addWidget(
            self.paginas
        )


    def crear_datos_generales(
        self,
        pagina
    ):

        grupo = QGroupBox(
            "Datos generales"
        )

        grid = QGridLayout(grupo)

        if pagina == 1:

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

            self.mes.setValidator(
                QIntValidator(
                    1,
                    12,
                    self.mes
                )
            )

            self.mes.setPlaceholderText(
                "1 - 12"
            )

            self.anio = QLineEdit()

            self.anio.setValidator(
                QIntValidator(
                    1900,
                    9999,
                    self.anio
                )
            )

            self.anio.setPlaceholderText(
                "Ejemplo: 2026"
            )

            self.responsable = SelectorResponsable(
            self,
            RESPONSABLE_PREDETERMINADO
        )


            self.mes.textChanged.connect(
                self.programar_actualizacion_automatica
            )

            self.anio.textChanged.connect(
                self.programar_actualizacion_automatica
            )

            centro = self.centro_codigo
            nombre = self.centro_nombre
            mes = self.mes
            anio = self.anio
            responsable = self.responsable

        else:

            self.centro_codigo_2 = QLineEdit()
            self.centro_nombre_2 = QLineEdit()
            self.mes_2 = QLineEdit()
            self.anio_2 = QLineEdit()
            self.responsable_2 = QLineEdit()

            for campo in [
                self.centro_codigo_2,
                self.centro_nombre_2,
                self.mes_2,
                self.anio_2,
                self.responsable_2,
            ]:
                campo.setReadOnly(True)

            centro = self.centro_codigo_2
            nombre = self.centro_nombre_2
            mes = self.mes_2
            anio = self.anio_2
            responsable = self.responsable_2

        grid.addWidget(
            QLabel("Código:"),
            0,
            0
        )

        grid.addWidget(
            centro,
            0,
            1
        )

        grid.addWidget(
            QLabel("Mes:"),
            0,
            2
        )

        grid.addWidget(
            mes,
            0,
            3
        )

        grid.addWidget(
            QLabel("Año:"),
            0,
            4
        )

        grid.addWidget(
            anio,
            0,
            5
        )

        grid.addWidget(
            QLabel("Centro de atención:"),
            1,
            0
        )

        grid.addWidget(
            nombre,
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
            responsable,
            2,
            1,
            1,
            5
        )

        return grupo

    def sincronizar_encabezado(self):

        if not hasattr(
            self,
            "centro_codigo_2"
        ):
            return

        self.centro_codigo_2.setText(
            self.centro_codigo.text()
        )

        self.centro_nombre_2.setText(
            self.centro_nombre.text()
        )

        self.mes_2.setText(
            self.mes.text()
        )

        self.anio_2.setText(
            self.anio.text()
        )

        self.responsable_2.setText(
            self.responsable.text()
        )


    def nuevo_campo(
        self,
        clave,
        automatico=False
    ):

        campo = CampoNumerico()

        if automatico:

            campo.setReadOnly(True)

            campo.setStyleSheet(
                "background-color: #E9F2FB; "
                "font-weight: bold;"
            )

        self.campos[clave] = campo

        return campo

    def valor(
        self,
        clave
    ):

        if clave not in self.campos:
            return 0

        texto = (
            self.campos[
                clave
            ].text().strip()
        )

        try:
            return int(texto or 0)

        except ValueError:
            return 0


    def crear_pagina_1(self):

        pagina = QWidget()

        layout = QVBoxLayout(pagina)

        scroll = QScrollArea()

        scroll.setWidgetResizable(
            True
        )

        contenido = QWidget()

        vertical = QVBoxLayout(
            contenido
        )

        vertical.setContentsMargins(
            22,
            18,
            22,
            18
        )

        vertical.setSpacing(
            14
        )

        vertical.addWidget(
            self.crear_datos_generales(
                1
            )
        )


        grupo_consultas = QGroupBox(
            "Consultas de Planificación Familiar"
        )

        grid = QGridLayout(
            grupo_consultas
        )

        encabezados = [
            "Método",
            "Inscripción",
            "Subsecuente\nNormal",
            "Por Morbilidad",
            "Por Falla",
            "Total",
        ]

        for columna, titulo in enumerate(
            encabezados
        ):

            etiqueta = QLabel(
                titulo
            )

            etiqueta.setAlignment(
                Qt.AlignCenter
            )

            etiqueta.setStyleSheet(
                "font-weight: bold;"
            )

            grid.addWidget(
                etiqueta,
                0,
                columna
            )

        metodos = [
            (
                "orales",
                "Orales"
            ),
            (
                "diu",
                "DIU"
            ),
            (
                "iny",
                "Inyectables"
            ),
            (
                "ester",
                "Esterilización"
            ),
        ]

        for fila, (
            clave,
            nombre
        ) in enumerate(
            metodos,
            start=1
        ):

            grid.addWidget(
                QLabel(nombre),
                fila,
                0
            )

            for columna, sufijo in enumerate(
                [
                    "ins",
                    "normal",
                    "morb",
                    "falla",
                ],
                start=1
            ):

                campo = self.nuevo_campo(
                    f"consulta_{clave}_{sufijo}",
                    automatico=True
                )

                grid.addWidget(
                    campo,
                    fila,
                    columna
                )

            total = self.nuevo_campo(
                f"consulta_{clave}_total",
                automatico=True
            )

            grid.addWidget(
                total,
                fila,
                5
            )

        vertical.addWidget(
            grupo_consultas
        )


        grupo_ester = QGroupBox(
            "Esterilizaciones Quirúrgicas"
        )

        grid_e = QGridLayout(
            grupo_ester
        )

        esterilizaciones = [
            (
                "ester_postparto",
                "Post-parto"
            ),
            (
                "ester_lap_anillos",
                "Laparoscopia por anillos"
            ),
            (
                "ester_lap_cauterio",
                "Laparoscopia por cauterio"
            ),
            (
                "ester_minilaparo",
                "Minilaparotomía"
            ),
            (
                "ester_histerectomia",
                "Histerectomía"
            ),
            (
                "ester_vasectomia",
                "Vasectomía"
            ),
        ]

        for indice, (
            clave,
            nombre
        ) in enumerate(
            esterilizaciones
        ):

            fila = indice // 3
            columna = (
                indice % 3
            ) * 2

            grid_e.addWidget(
                QLabel(nombre),
                fila,
                columna
            )

            grid_e.addWidget(
                self.nuevo_campo(
                    clave
                ),
                fila,
                columna + 1
            )

        grid_e.addWidget(
            QLabel("TOTAL:"),
            2,
            4
        )

        self.nuevo_campo(
            "ester_total",
            automatico=True
        )

        grid_e.addWidget(
            self.campos[
                "ester_total"
            ],
            2,
            5
        )

        for clave, _ in esterilizaciones:

            self.campos[
                clave
            ].textChanged.connect(
                self.calcular_totales
            )

        vertical.addWidget(
            grupo_ester
        )

        vertical.addStretch()

        scroll.setWidget(
            contenido
        )

        layout.addWidget(
            scroll
        )


        botones = QHBoxLayout()

        btn_nuevo = QPushButton(
            "Nuevo"
        )

        btn_guardar = QPushButton(
            "Guardar"
        )

        btn_consultar = QPushButton(
            "Consultar"
        )

        btn_eliminar = QPushButton(
            "Eliminar"
        )

        btn_actualizar = QPushButton(
            "Actualizar desde registros"
        )

        btn_pdf = QPushButton(
            "Generar PDF"
        )

        btn_siguiente = QPushButton(
            "Siguiente →"
        )

        btn_salir = QPushButton(
            "Salir"
        )

        btn_nuevo.clicked.connect(
            self.limpiar
        )

        btn_guardar.clicked.connect(
            self.guardar
        )

        btn_consultar.clicked.connect(
            self.consultar
        )

        btn_eliminar.clicked.connect(
            self.eliminar
        )

        btn_actualizar.clicked.connect(
            lambda:
            self.actualizar_desde_registros(
                mostrar_mensaje=True
            )
        )

        btn_pdf.clicked.connect(
            self.generar_pdf
        )

        btn_siguiente.clicked.connect(
            self.ir_pagina_2
        )

        btn_salir.clicked.connect(
            self.close
        )

        for boton in [
            btn_nuevo,
            btn_guardar,
            btn_consultar,
            btn_eliminar,
            btn_actualizar,
            btn_pdf,
            btn_siguiente,
            btn_salir,
        ]:

            boton.setMinimumHeight(
                42
            )

            botones.addWidget(
                boton
            )

        layout.addLayout(
            botones
        )

        return pagina


    def crear_pagina_2(self):

        pagina = QWidget()

        layout = QVBoxLayout(
            pagina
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
            22,
            18,
            22,
            18
        )

        vertical.setSpacing(
            14
        )

        vertical.addWidget(
            self.crear_datos_generales(
                2
            )
        )


        grupo_primera = QGroupBox(
            "Usuarias / Usuarios de Primera Entrega"
        )

        grid = QGridLayout(
            grupo_primera
        )


        oral = QGroupBox(
            "Orales"
        )

        oral_grid = QGridLayout(
            oral
        )

        campos_oral = [
            (
                "prim_oral_lofemenal",
                "Lofemenal"
            ),
            (
                "prim_oral_neogynon",
                "Neogynon"
            ),
            (
                "prim_oral_otro1",
                "Otro (*) 1"
            ),
            (
                "prim_oral_otro2",
                "Otro (*) 2"
            ),
        ]

        for fila, (
            clave,
            nombre
        ) in enumerate(
            campos_oral
        ):

            oral_grid.addWidget(
                QLabel(nombre),
                fila,
                0
            )

            oral_grid.addWidget(
                self.nuevo_campo(
                    clave
                ),
                fila,
                1
            )

        oral_grid.addWidget(
            QLabel("Total orales"),
            len(campos_oral),
            0
        )

        oral_grid.addWidget(
            self.nuevo_campo(
                "prim_total_orales",
                automatico=True
            ),
            len(campos_oral),
            1
        )


        diu = QGroupBox(
            "DIU"
        )

        diu_grid = QGridLayout(
            diu
        )

        campos_diu = [
            (
                "prim_diu_cobre",
                "T de Cobre 350A"
            ),
            (
                "prim_diu_otro1",
                "Otro (*) 1"
            ),
            (
                "prim_diu_otro2",
                "Otro (*) 2"
            ),
            (
                "prim_diu_otro3",
                "Otro (*) 3"
            ),
        ]

        for fila, (
            clave,
            nombre
        ) in enumerate(
            campos_diu
        ):

            diu_grid.addWidget(
                QLabel(nombre),
                fila,
                0
            )

            diu_grid.addWidget(
                self.nuevo_campo(
                    clave
                ),
                fila,
                1
            )

        diu_grid.addWidget(
            QLabel("Total DIU"),
            len(campos_diu),
            0
        )

        diu_grid.addWidget(
            self.nuevo_campo(
                "prim_total_diu",
                automatico=True
            ),
            len(campos_diu),
            1
        )


        otros = QGroupBox(
            "Otros métodos"
        )

        otros_grid = QGridLayout(
            otros
        )

        otros_campos = [
            (
                "prim_condones",
                "Total condones",
                True
            ),
            (
                "prim_conceptrol",
                "Total Conceptrol",
                False
            ),
            (
                "prim_iny_1",
                "Inyectable (*) 1",
                False
            ),
            (
                "prim_iny_2",
                "Inyectable (*) 2",
                False
            ),
            (
                "prim_total_inyectables",
                "Total inyectables",
                True
            ),
            (
                "prim_norplant",
                "Total Norplant / Implante",
                True
            ),
            (
                "prim_otro",
                "Total otro (*)",
                False
            ),
            (
                "prim_total_general",
                "TOTAL GENERAL",
                True
            ),
        ]

        for fila, (
            clave,
            nombre,
            automatico
        ) in enumerate(
            otros_campos
        ):

            otros_grid.addWidget(
                QLabel(nombre),
                fila,
                0
            )

            otros_grid.addWidget(
                self.nuevo_campo(
                    clave,
                    automatico=automatico
                ),
                fila,
                1
            )

        grid.addWidget(
            oral,
            0,
            0
        )

        grid.addWidget(
            diu,
            0,
            1
        )

        grid.addWidget(
            otros,
            0,
            2
        )

        nota = QLabel(
            "(*) Especifique nombre comercial. "
            "Los totales que se pueden obtener del Registro Diario "
            "de Entrega se cargan automáticamente; las divisiones "
            "por marca permanecen manuales."
        )

        nota.setWordWrap(
            True
        )

        grid.addWidget(
            nota,
            1,
            0,
            1,
            3
        )

        vertical.addWidget(
            grupo_primera
        )


        grupo_activas = QGroupBox(
            "Usuarias Activas"
        )

        grid_a = QGridLayout(
            grupo_activas
        )

        activas = [
            (
                "activas_orales",
                "Total A.O. / Orales"
            ),
            (
                "activas_diu",
                "Total DIU"
            ),
            (
                "activas_condones",
                "Total Condones"
            ),
            (
                "activas_conceptrol",
                "Total Conceptrol"
            ),
            (
                "activas_inyectables",
                "Total Inyectables"
            ),
            (
                "activas_norplant",
                "Total Norplant / Implante"
            ),
            (
                "activas_otro",
                "Total Otro"
            ),
        ]

        for indice, (
            clave,
            nombre
        ) in enumerate(
            activas
        ):

            fila = indice // 4
            columna = (
                indice % 4
            ) * 2

            grid_a.addWidget(
                QLabel(nombre),
                fila,
                columna
            )

            campo = self.nuevo_campo(
                clave
            )

            grid_a.addWidget(
                campo,
                fila,
                columna + 1
            )

            campo.textChanged.connect(
                self.calcular_totales
            )

        grid_a.addWidget(
            QLabel("TOTAL GENERAL"),
            2,
            6
        )

        grid_a.addWidget(
            self.nuevo_campo(
                "activas_total_general",
                automatico=True
            ),
            2,
            7
        )

        nota_activas = QLabel(
            "Nota del formulario original: "
            "para el dato de usuarias activas se contarán las tarjetas."
        )

        nota_activas.setWordWrap(
            True
        )

        grid_a.addWidget(
            nota_activas,
            3,
            0,
            1,
            8
        )

        vertical.addWidget(
            grupo_activas
        )

        vertical.addStretch()

        scroll.setWidget(
            contenido
        )

        layout.addWidget(
            scroll
        )

        botones = QHBoxLayout()

        btn_anterior = QPushButton(
            "← Anterior"
        )

        btn_guardar = QPushButton(
            "Guardar"
        )

        btn_actualizar = QPushButton(
            "Actualizar desde registros"
        )

        btn_pdf = QPushButton(
            "Generar PDF"
        )

        btn_salir = QPushButton(
            "Salir"
        )

        btn_anterior.clicked.connect(
            self.ir_pagina_1
        )

        btn_guardar.clicked.connect(
            self.guardar
        )

        btn_actualizar.clicked.connect(
            lambda:
            self.actualizar_desde_registros(
                mostrar_mensaje=True
            )
        )

        btn_pdf.clicked.connect(
            self.generar_pdf
        )

        btn_salir.clicked.connect(
            self.close
        )

        for boton in [
            btn_anterior,
            btn_guardar,
            btn_actualizar,
            btn_pdf,
            btn_salir,
        ]:

            boton.setMinimumHeight(
                42
            )

            botones.addWidget(
                boton
            )

        layout.addLayout(
            botones
        )

        return pagina


    def programar_actualizacion_automatica(
        self,
        *args
    ):


        QTimer.singleShot(
            250,
            self.actualizar_automaticamente
        )

    def actualizar_automaticamente(
        self
    ):

        if not hasattr(
            self,
            "mes"
        ):
            return

        if not hasattr(
            self,
            "anio"
        ):
            return

        mes_texto = (
            self.mes.text().strip()
        )

        anio_texto = (
            self.anio.text().strip()
        )

        if not mes_texto or not anio_texto:
            return

        try:

            mes = int(
                mes_texto
            )

            anio = int(
                anio_texto
            )

        except ValueError:
            return

        if not (
            1 <= mes <= 12
            and 1900 <= anio <= 9999
        ):
            return

        self.actualizar_desde_registros(
            mostrar_mensaje=False
        )

    def event(
        self,
        evento
    ):

        resultado = super().event(
            evento
        )

        if (
            evento.type()
            == QEvent.WindowActivate
        ):

            QTimer.singleShot(
                100,
                self.actualizar_automaticamente
            )

        return resultado


    def ir_pagina_1(self):

        self.paginas.setCurrentIndex(
            0
        )

    def ir_pagina_2(self):

        self.sincronizar_encabezado()

        self.paginas.setCurrentIndex(
            1
        )


    def calcular_totales(self):

        ester_total = sum([
            self.valor("ester_postparto"),
            self.valor("ester_lap_anillos"),
            self.valor("ester_lap_cauterio"),
            self.valor("ester_minilaparo"),
            self.valor("ester_histerectomia"),
            self.valor("ester_vasectomia"),
        ])

        self.campos[
            "ester_total"
        ].setText(
            str(ester_total)
        )

        activas_total = sum([
            self.valor("activas_orales"),
            self.valor("activas_diu"),
            self.valor("activas_condones"),
            self.valor("activas_conceptrol"),
            self.valor("activas_inyectables"),
            self.valor("activas_norplant"),
            self.valor("activas_otro"),
        ])

        self.campos[
            "activas_total_general"
        ].setText(
            str(activas_total)
        )

    def calcular_totales_consultas(self):

        for metodo in [
            "orales",
            "diu",
            "iny",
            "ester",
        ]:

            total = sum([
                self.valor(
                    f"consulta_{metodo}_ins"
                ),
                self.valor(
                    f"consulta_{metodo}_normal"
                ),
                self.valor(
                    f"consulta_{metodo}_morb"
                ),
                self.valor(
                    f"consulta_{metodo}_falla"
                ),
            ])

            self.campos[
                f"consulta_{metodo}_total"
            ].setText(
                str(total)
            )


    def actualizar_desde_registros(
        self,
        mostrar_mensaje=True
    ):

        if not self.validar_periodo(
            mostrar=mostrar_mensaje
        ):
            return

        mes = int(
            self.mes.text()
        )

        anio = int(
            self.anio.text()
        )

        fuentes = []


        try:

            registros_f3 = (
                obtener_consultas_periodo(
                    CENTRO_CODIGO,
                    mes,
                    anio
                )
            )

        except Exception:

            registros_f3 = []

        if registros_f3:

            t = obtener_totales_consultas(
                CENTRO_CODIGO,
                mes,
                anio
            )


            self.campos[
                "consulta_orales_ins"
            ].setText(
                str(
                    t.get(
                        "ins_orales",
                        0
                    )
                )
            )

            self.campos[
                "consulta_orales_normal"
            ].setText(
                str(
                    t.get(
                        "sub_orales",
                        0
                    )
                )
            )

            self.campos[
                "consulta_orales_morb"
            ].setText(
                str(
                    t.get(
                        "morb_orales",
                        0
                    )
                )
            )

            self.campos[
                "consulta_orales_falla"
            ].setText(
                str(
                    t.get(
                        "falla_orales",
                        0
                    )
                )
            )


            self.campos[
                "consulta_diu_ins"
            ].setText(
                str(
                    t.get(
                        "ins_diu",
                        0
                    )
                )
            )

            self.campos[
                "consulta_diu_normal"
            ].setText(
                str(
                    t.get(
                        "sub_diu",
                        0
                    )
                )
            )

            self.campos[
                "consulta_diu_morb"
            ].setText(
                str(
                    t.get(
                        "morb_diu",
                        0
                    )
                )
            )

            self.campos[
                "consulta_diu_falla"
            ].setText(
                str(
                    t.get(
                        "falla_diu",
                        0
                    )
                )
            )


            grupos_iny = {
                "ins": (
                    t.get(
                        "ins_iny_mensual",
                        0
                    )
                    + t.get(
                        "ins_iny_trimestral",
                        0
                    )
                ),
                "normal": (
                    t.get(
                        "sub_iny_mensual",
                        0
                    )
                    + t.get(
                        "sub_iny_trimestral",
                        0
                    )
                ),
                "morb": (
                    t.get(
                        "morb_iny_mensual",
                        0
                    )
                    + t.get(
                        "morb_iny_trimestral",
                        0
                    )
                ),
                "falla": (
                    t.get(
                        "falla_iny_mensual",
                        0
                    )
                    + t.get(
                        "falla_iny_trimestral",
                        0
                    )
                ),
            }

            for sufijo, valor in (
                grupos_iny.items()
            ):

                self.campos[
                    f"consulta_iny_{sufijo}"
                ].setText(
                    str(valor)
                )


            self.campos[
                "consulta_ester_ins"
            ].setText(
                str(
                    t.get(
                        "ins_esterilizacion",
                        0
                    )
                )
            )

            self.campos[
                "consulta_ester_normal"
            ].setText(
                str(
                    t.get(
                        "sub_esterilizacion",
                        0
                    )
                )
            )

            self.campos[
                "consulta_ester_morb"
            ].setText(
                str(
                    t.get(
                        "morb_esterilizacion",
                        0
                    )
                )
            )

            self.campos[
                "consulta_ester_falla"
            ].setText(
                str(
                    t.get(
                        "falla_esterilizacion",
                        0
                    )
                )
            )

            self.calcular_totales_consultas()

            fuentes.append(
                "Registro diario de consultas médicas"
            )


        try:

            registros_f4 = (
                obtener_entregas_periodo(
                    CENTRO_CODIGO,
                    mes,
                    anio
                )
            )

        except Exception:

            registros_f4 = []

        if registros_f4:

            p = (
                obtener_primeras_entregas_por_metodo(
                    CENTRO_CODIGO,
                    mes,
                    anio
                )
            )

            self.campos[
                "prim_total_orales"
            ].setText(
                str(
                    p.get(
                        "total_orales",
                        0
                    )
                )
            )

            self.campos[
                "prim_total_diu"
            ].setText(
                str(
                    p.get(
                        "total_diu",
                        0
                    )
                )
            )

            self.campos[
                "prim_condones"
            ].setText(
                str(
                    p.get(
                        "total_condones",
                        0
                    )
                )
            )

            self.campos[
                "prim_total_inyectables"
            ].setText(
                str(
                    p.get(
                        "total_inyectables",
                        0
                    )
                )
            )

            self.campos[
                "prim_norplant"
            ].setText(
                str(
                    p.get(
                        "total_implante",
                        0
                    )
                )
            )


            self.campos[
                "prim_total_general"
            ].setText(
                str(
                    p.get(
                        "total_general",
                        0
                    )
                )
            )

            fuentes.append(
                "Registro diario de entrega de anticonceptivos"
            )

        if mostrar_mensaje:

            if fuentes:

                QMessageBox.information(
                    self,
                    "Datos actualizados",
                    (
                        "Se actualizaron los datos que tienen "
                        "una fuente conocida:\\n\\n• "
                        + "\\n• ".join(
                            fuentes
                        )
                        + "\\n\\nLos campos que el documento "
                        "no permite determinar automáticamente "
                        "continúan manuales."
                    )
                )

            else:

                QMessageBox.information(
                    self,
                    "Sin datos relacionados",
                    (
                        "No existen registros de los formularios "
                        "3 o 4 para ese mes y año."
                    )
                )


    def validar_periodo(
        self,
        mostrar=True
    ):

        if not self.mes.text().strip():

            if mostrar:
                QMessageBox.warning(
                    self,
                    "Mes",
                    "Ingrese el mes."
                )

            return False

        if not self.anio.text().strip():

            if mostrar:
                QMessageBox.warning(
                    self,
                    "Año",
                    "Ingrese el año."
                )

            return False

        return True


    def obtener_datos(self):

        return {
            clave: self.valor(
                clave
            )
            for clave in self.campos
        }

    def cargar_datos(
        self,
        datos
    ):

        for clave, campo in (
            self.campos.items()
        ):

            campo.setText(
                str(
                    int(
                        datos.get(
                            clave,
                            0
                        )
                    )
                )
            )

        self.calcular_totales()
        self.calcular_totales_consultas()


    def guardar(self):

        if not self.validar_periodo():
            return

        self.calcular_totales()
        self.calcular_totales_consultas()

        try:

            self.registro_actual = (
                guardar_informe_realizaciones(
                    CENTRO_CODIGO,
                    CENTRO_NOMBRE,
                    int(
                        self.mes.text()
                    ),
                    int(
                        self.anio.text()
                    ),
                    self.responsable.text(),
                    self.obtener_datos()
                )
            )

            QMessageBox.information(
                self,
                "Guardado",
                (
                    "El Informe Mensual B se guardó "
                    "correctamente."
                )
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Error",
                str(error)
            )


    def consultar(self):

        dialogo = DialogoInformes(
            self
        )

        if (
            dialogo.exec()
            != QDialog.Accepted
        ):
            return

        registro_id = (
            dialogo.registro_id
        )


        elegido = None

        for item in (
            listar_informes_realizaciones()
        ):

            if (
                int(item["id"])
                == registro_id
            ):
                elegido = item
                break

        if elegido is None:
            return

        registro = (
            obtener_informe_realizaciones(
                elegido[
                    "centro_codigo"
                ],
                elegido["mes"],
                elegido["anio"]
            )
        )

        if registro is None:
            return

        self.registro_actual = (
            registro["id"]
        )

        self.mes.setText(
            str(
                registro["mes"]
            )
        )

        self.anio.setText(
            str(
                registro["anio"]
            )
        )

        self.responsable.setText(
            registro[
                "responsable"
            ]
            or ""
        )

        self.cargar_datos(
            registro["datos"]
        )


        self.actualizar_desde_registros(
            mostrar_mensaje=False
        )

        self.sincronizar_encabezado()
        self.ir_pagina_1()


    def eliminar(self):

        if self.registro_actual is None:

            QMessageBox.warning(
                self,
                "Eliminar",
                (
                    "Primero consulte un informe "
                    "guardado."
                )
            )

            return

        respuesta = QMessageBox.question(
            self,
            "Eliminar",
            "¿Desea eliminar este informe?",
            QMessageBox.Yes
            | QMessageBox.No,
            QMessageBox.No
        )

        if respuesta != QMessageBox.Yes:
            return

        eliminar_informe_realizaciones(
            self.registro_actual
        )

        self.limpiar()

        QMessageBox.information(
            self,
            "Eliminado",
            "El informe fue eliminado."
        )


    def limpiar(self):

        self.registro_actual = None

        self.mes.clear()
        self.anio.clear()
        self.responsable.setText(
            RESPONSABLE_PREDETERMINADO
        )

        for campo in self.campos.values():
            campo.setText("0")

        self.calcular_totales()
        self.calcular_totales_consultas()

        self.ir_pagina_1()


    def generar_pdf(self):

        if not self.validar_periodo():
            return


        self.guardar()

        if self.registro_actual is None:
            return

        fecha = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        ruta = (
            CARPETA_PDF
            / (
                "Informe_Mensual_B_"
                f"{self.mes.text()}_"
                f"{self.anio.text()}_"
                f"{fecha}.pdf"
            )
        )

        crear_pdf(
            self,
            ruta
        )

        QMessageBox.information(
            self,
            "PDF generado",
            f"PDF creado en:\\n{ruta}"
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
                background-color: #E9F2FB;
            }

            QPushButton {
                background-color: #1765AD;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 10px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #0E4B86;
            }
        """)


def crear_pdf(
    form,
    ruta
):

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
        "PROGRAMA DE PLANIFICACION FAMILIAR"
    )

    c.drawCentredString(
        ancho / 2,
        alto - 62,
        'INFORME MENSUAL "B" - REALIZACIONES DEL PROGRAMA'
    )

    c.setFont(
        "Helvetica",
        8
    )

    c.drawString(
        25,
        alto - 85,
        f"CODIGO: {CENTRO_CODIGO}"
    )

    c.drawRightString(
        ancho - 25,
        alto - 85,
        (
            f"MES: {form.mes.text()}    "
            f"ANO: {form.anio.text()}"
        )
    )

    consultas = [
        [
            "METODOS",
            "INSCRIPCION",
            "NORMAL",
            "MORBILIDAD",
            "POR FALLA",
            "TOTAL",
        ]
    ]

    for clave, nombre in [
        ("orales", "ORALES"),
        ("diu", "DIU"),
        ("iny", "INYECTABLES"),
        ("ester", "ESTERILIZACION"),
    ]:

        consultas.append([
            nombre,
            form.valor(
                f"consulta_{clave}_ins"
            ),
            form.valor(
                f"consulta_{clave}_normal"
            ),
            form.valor(
                f"consulta_{clave}_morb"
            ),
            form.valor(
                f"consulta_{clave}_falla"
            ),
            form.valor(
                f"consulta_{clave}_total"
            ),
        ])

    consultas.append([
        "TOTAL CONSULTAS",
        sum(
            form.valor(
                f"consulta_{m}_ins"
            )
            for m in [
                "orales",
                "diu",
                "iny",
                "ester",
            ]
        ),
        sum(
            form.valor(
                f"consulta_{m}_normal"
            )
            for m in [
                "orales",
                "diu",
                "iny",
                "ester",
            ]
        ),
        sum(
            form.valor(
                f"consulta_{m}_morb"
            )
            for m in [
                "orales",
                "diu",
                "iny",
                "ester",
            ]
        ),
        sum(
            form.valor(
                f"consulta_{m}_falla"
            )
            for m in [
                "orales",
                "diu",
                "iny",
                "ester",
            ]
        ),
        sum(
            form.valor(
                f"consulta_{m}_total"
            )
            for m in [
                "orales",
                "diu",
                "iny",
                "ester",
            ]
        ),
    ])

    tabla_c = Table(
        consultas,
        colWidths=[
            145,
            115,
            115,
            115,
            115,
            115,
        ]
    )

    tabla_c.setStyle(
        TableStyle([
            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.6,
                colors.black
            ),
            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor("#E7F0FA")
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
            (
                "FONTSIZE",
                (0, 0),
                (-1, -1),
                8
            ),
        ])
    )

    _, h1 = tabla_c.wrap(
        ancho - 50,
        240
    )

    tabla_c.drawOn(
        c,
        25,
        alto - 110 - h1
    )

    ester = [
        [
            "POST-PARTO",
            "LAP. ANILLOS",
            "LAP. CAUTERIO",
            "MINILAPAROTOMIA",
            "HISTERECTOMIA",
            "VASECTOMIA",
            "TOTAL",
        ],
        [
            form.valor(
                "ester_postparto"
            ),
            form.valor(
                "ester_lap_anillos"
            ),
            form.valor(
                "ester_lap_cauterio"
            ),
            form.valor(
                "ester_minilaparo"
            ),
            form.valor(
                "ester_histerectomia"
            ),
            form.valor(
                "ester_vasectomia"
            ),
            form.valor(
                "ester_total"
            ),
        ],
    ]

    tabla_e = Table(
        ester,
        colWidths=[
            108,
            108,
            108,
            108,
            108,
            108,
            108,
        ]
    )

    tabla_e.setStyle(
        TableStyle([
            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.6,
                colors.black
            ),
            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor("#E7F0FA")
            ),
            (
                "FONTNAME",
                (0, 0),
                (-1, 0),
                "Helvetica-Bold"
            ),
            (
                "FONTNAME",
                (-1, 0),
                (-1, -1),
                "Helvetica-Bold"
            ),
            (
                "ALIGN",
                (0, 0),
                (-1, -1),
                "CENTER"
            ),
            (
                "FONTSIZE",
                (0, 0),
                (-1, -1),
                7
            ),
        ])
    )

    _, h2 = tabla_e.wrap(
        ancho - 50,
        120
    )

    y2 = (
        alto - 155 - h1 - h2
    )

    c.setFont(
        "Helvetica-Bold",
        10
    )

    c.drawString(
        25,
        y2 + h2 + 8,
        "ESTERILIZACIONES QUIRURGICAS"
    )

    tabla_e.drawOn(
        c,
        25,
        y2
    )

    c.showPage()


    c.setFont(
        "Helvetica-Bold",
        13
    )

    c.drawCentredString(
        ancho / 2,
        alto - 28,
        'INFORME MENSUAL "B" - REALIZACIONES DEL PROGRAMA'
    )

    c.setFont(
        "Helvetica",
        8
    )

    c.drawRightString(
        ancho - 25,
        alto - 48,
        (
            f"MES: {form.mes.text()}    "
            f"ANO: {form.anio.text()}"
        )
    )

    primera = [
        [
            "ORALES",
            "TOTAL ORALES",
            "DIU",
            "TOTAL DIU",
            "CONDONES",
            "CONCEPTROL",
            "INYECTABLES",
            "NORPLANT",
            "OTRO",
            "TOTAL GENERAL",
        ],
        [
            (
                f"Lofemenal {form.valor('prim_oral_lofemenal')} / "
                f"Neogynon {form.valor('prim_oral_neogynon')} / "
                f"Otros {form.valor('prim_oral_otro1') + form.valor('prim_oral_otro2')}"
            ),
            form.valor(
                "prim_total_orales"
            ),
            (
                f"T Cobre {form.valor('prim_diu_cobre')} / "
                f"Otros {form.valor('prim_diu_otro1') + form.valor('prim_diu_otro2') + form.valor('prim_diu_otro3')}"
            ),
            form.valor(
                "prim_total_diu"
            ),
            form.valor(
                "prim_condones"
            ),
            form.valor(
                "prim_conceptrol"
            ),
            (
                form.valor(
                    "prim_iny_1"
                )
                + form.valor(
                    "prim_iny_2"
                )
            ),
            form.valor(
                "prim_norplant"
            ),
            form.valor(
                "prim_otro"
            ),
            form.valor(
                "prim_total_general"
            ),
        ],
    ]

    tabla_p = Table(
        primera,
        colWidths=[
            125,
            65,
            125,
            60,
            60,
            60,
            70,
            60,
            55,
            75,
        ]
    )

    tabla_p.setStyle(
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
                colors.HexColor("#E7F0FA")
            ),
            (
                "FONTNAME",
                (0, 0),
                (-1, 0),
                "Helvetica-Bold"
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
            (
                "FONTSIZE",
                (0, 0),
                (-1, -1),
                6.5
            ),
        ])
    )

    _, hp = tabla_p.wrap(
        ancho - 50,
        160
    )

    c.setFont(
        "Helvetica-Bold",
        10
    )

    c.drawString(
        25,
        alto - 75,
        "USUARIAS / USUARIOS DE PRIMERA ENTREGA"
    )

    tabla_p.drawOn(
        c,
        25,
        alto - 90 - hp
    )

    activas = [
        [
            "A.O.",
            "DIU",
            "COND.",
            "CONC.",
            "INY.",
            "NORPLANT",
            "OTRO",
            "TOTAL GRAL.",
        ],
        [
            form.valor(
                "activas_orales"
            ),
            form.valor(
                "activas_diu"
            ),
            form.valor(
                "activas_condones"
            ),
            form.valor(
                "activas_conceptrol"
            ),
            form.valor(
                "activas_inyectables"
            ),
            form.valor(
                "activas_norplant"
            ),
            form.valor(
                "activas_otro"
            ),
            form.valor(
                "activas_total_general"
            ),
        ],
    ]

    tabla_a = Table(
        activas,
        colWidths=[
            90,
            90,
            90,
            90,
            90,
            90,
            90,
            100,
        ]
    )

    tabla_a.setStyle(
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
                colors.HexColor("#E7F0FA")
            ),
            (
                "FONTNAME",
                (0, 0),
                (-1, 0),
                "Helvetica-Bold"
            ),
            (
                "ALIGN",
                (0, 0),
                (-1, -1),
                "CENTER"
            ),
        ])
    )

    _, ha = tabla_a.wrap(
        ancho - 50,
        120
    )

    ya = (
        alto - 150 - hp - ha
    )

    c.setFont(
        "Helvetica-Bold",
        10
    )

    c.drawString(
        25,
        ya + ha + 8,
        "USUARIAS ACTIVAS"
    )

    tabla_a.drawOn(
        c,
        25,
        ya
    )

    c.setFont(
        "Helvetica",
        8
    )

    c.drawString(
        25,
        ya - 18,
        (
            "NOTA: Para el dato de usuarias activas "
            "se contaran las tarjetas."
        )
    )

    c.drawString(
        25,
        ya - 40,
        (
            "Nombre del responsable: "
            f"{form.responsable.text()}"
        )
    )

    c.save()


if __name__ == "__main__":

    app = QApplication(
        sys.argv
    )

    ventana = Formulario5()

    ventana.show()

    sys.exit(
        app.exec()
    )
