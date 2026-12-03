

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


from PySide6.QtCore import Qt

from PySide6.QtGui import QIntValidator, QKeySequence, QShortcut


from responsables import SelectorResponsable, RESPONSABLE_PREDETERMINADO

from reportlab.pdfgen import canvas

from reportlab.lib.pagesizes import A4, landscape


from database import (
    crear_tablas,
    guardar_captura,
    listar_capturas,
    obtener_captura,
    modificar_captura,
    eliminar_captura,
    buscar_captura,
    conectar,
    listar_informes_anticonceptivos,
    obtener_informe_anticonceptivos,
    obtener_consultas_periodo,
    obtener_totales_consultas,
    obtener_entregas_periodo,
    obtener_totales_entregas,
    obtener_informe_realizaciones,
    obtener_totales_tabulador,
)


def carpeta_base():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent

    return Path(__file__).resolve().parent


CARPETA_PDF = (
    carpeta_base()
    / "PDF"
    / "Formulario_1_Captura"
)

CARPETA_PDF.mkdir(
    parents=True,
    exist_ok=True
)

CARPETA_PDF.mkdir(

    parents=True,

    exist_ok=True

)


CENTRO_CODIGO = "900000"

CENTROS_COMPATIBLES = (
    "900000",
    "90000",
)


CAMPOS_DESDE_FORM3 = {
    "orales_inscripcion": "ins_orales",
    "orales_subsecuentes": "sub_orales",
    "diu_inscripcion": "ins_diu",
    "diu_subsecuentes": "sub_diu",
    "iny_ins_mensual": "ins_iny_mensual",
    "iny_ins_trimestral": "ins_iny_trimestral",
    "iny_sub_mensual": "sub_iny_mensual",
    "iny_sub_trimestral": "sub_iny_trimestral",
    "implante_inscripcion": "ins_implante",
    "implante_subsecuentes": "sub_implante",

    "morb_orales": "morb_orales",
    "morb_diu": "morb_diu",
    "morb_iny_mensual": "morb_iny_mensual",
    "morb_iny_trimestral": "morb_iny_trimestral",
    "morb_implante": "morb_implante",

    "fallas_orales": "falla_orales",
    "fallas_diu": "falla_diu",
    "fallas_iny_mensual": "falla_iny_mensual",
    "fallas_iny_trimestral": "falla_iny_trimestral",
    "fallas_implante": "falla_implante",
}

CAMPOS_DESDE_FORM4 = {
    "entrega_orales": "oral",
    "entrega_diu": "diu_cobre",
    "entrega_condones": "condones",
    "entrega_iny_mensual": "iny_mensual",
    "entrega_iny_trimestral": "iny_trimestral",
    "entrega_implante": "implante",
}


CAMPOS_DESDE_FORM5 = {
    "ester_postparto": "ester_postparto",
    "ester_minilaparo": "ester_minilaparo",
    "ester_vasectomias": "ester_vasectomia",
}


SECCIONES_PANTALLA_1 = [


    (

        "Anticonceptivos Orales",

        [

            ("orales_inscripcion", "Cons. de Inscripción"),

            ("orales_subsecuentes", "Cons. Subsecuentes"),

        ]

    ),


    (

        "Dispositivo Intra Uterino",

        [

            ("diu_inscripcion", "Cons. de Inscripción"),

            ("diu_subsecuentes", "Cons. Subsecuentes"),

        ]

    ),


    (

        "Anticonceptivos Inyectados",

        [

            (

                "iny_ins_mensual",

                "Consultas de Inscripción - Mensual"

            ),


            (

                "iny_ins_trimestral",

                "Consultas de Inscripción - Trimestral"

            ),


            (

                "iny_sub_mensual",

                "Consultas Subsecuentes - Mensual"

            ),


            (

                "iny_sub_trimestral",

                "Consultas Subsecuentes - Trimestral"

            ),

        ]

    ),


    (

        "Implante Subdérmico",

        [

            ("implante_inscripcion", "Cons. de Inscripción"),

            ("implante_subsecuentes", "Cons. Subsecuentes"),

        ]

    ),


    (

        "Entrega Anticonceptivos",

        [

            ("entrega_orales", "Orales"),

            ("entrega_diu", "DIU"),

            ("entrega_iny_mensual", "Inyectables - Mensual"),

            ("entrega_iny_trimestral", "Inyectables - Trimestral"),

            ("entrega_condones", "Condones"),

            ("entrega_implante", "Implante Subdérmico"),

        ]

    ),


    (

        "Esterilizaciones",

        [

            ("ester_postparto", "Post Parto"),

            ("ester_laparoscopia", "Laparoscopia"),

            ("ester_minilaparo", "Mini Laparo"),

            ("ester_vasectomias", "Vasectomías"),

        ]

    ),


    (

        "Consulta Subsecuente Esterilizaciones",

        [

            ("ester_sub_masculina", "Masculina"),

            ("ester_sub_femenina", "Femenina"),

        ]

    ),


    (

        "Usuarios Activos",

        [

            ("activos_orales", "Anti. Orales"),

            ("activos_diu", "DIU"),


            (

                "activos_iny_mensual",

                "Anti. Inyectables - Mensual"

            ),


            (

                "activos_iny_trimestral",

                "Anti. Inyectables - Trimestral"

            ),


            (

                "activos_ester_femeninas",

                "Esterilizaciones - Femeninas"

            ),


            (

                "activos_ester_masculinas",

                "Esterilizaciones - Masculinas"

            ),


            ("activos_condones", "Condones"),

            ("activos_implante", "Implante Subdérmico"),

        ]

    ),


]


SECCIONES_PANTALLA_2 = [

    (

        "Consultas Morbilidad",

        [

            ("morb_orales", "Anti. Orales"),

            ("morb_diu", "DIU"),


            (

                "morb_iny_mensual",

                "Anti. Inyectables - Mensual"

            ),


            (

                "morb_iny_trimestral",

                "Anti. Inyectables - Trimestral"

            ),


            (

                "morb_ester_masculinas",

                "Esterilizaciones - Masculinas"

            ),


            (

                "morb_ester_femeninas",

                "Esterilizaciones - Femeninas"

            ),


            ("morb_implante", "Implante Subdérmico"),

        ]

    ),


    (

        "Fallas de Métodos",

        [

            ("fallas_orales", "Anti. Orales"),

            ("fallas_diu", "DIU"),


            (

                "fallas_iny_mensual",

                "Anti. Inyectables - Mensual"

            ),


            (

                "fallas_iny_trimestral",

                "Anti. Inyectables - Trimestral"

            ),


            (

                "fallas_ester_masculinas",

                "Esterilizaciones - Masculinas"

            ),


            (

                "fallas_ester_femeninas",

                "Esterilizaciones - Femeninas"

            ),


            ("fallas_implante", "Implante Subdérmico"),

        ]

    ),


]


class DialogoRegistros(QDialog):


    def __init__(self, parent=None):


        super().__init__(parent)


        self.registro_id = None


        self.setWindowTitle(

            "Consultar registros - Planificación Familiar"

        )


        self.resize(800, 480)


        layout = QVBoxLayout(self)


        titulo = QLabel("Registros guardados")


        titulo.setStyleSheet("""

            font-size: 19px;

            font-weight: bold;

            color: #164B83;

        """)


        layout.addWidget(titulo)


        self.tabla = QTableWidget()


        self.tabla.setColumnCount(5)


        self.tabla.setHorizontalHeaderLabels([

            "ID",

            "Centro",

            "Nombre del centro",

            "Período",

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


        boton_abrir = QPushButton("Seleccionar")


        boton_abrir.clicked.connect(

            self.seleccionar

        )


        boton_cancelar = QPushButton("Cancelar")


        boton_cancelar.clicked.connect(

            self.reject

        )


        botones.addStretch()


        botones.addWidget(boton_abrir)


        botones.addWidget(boton_cancelar)


        layout.addLayout(botones)


        self.cargar_registros()


    def cargar_registros(self):


        registros = listar_capturas()


        self.tabla.setRowCount(

            len(registros)

        )


        for fila, registro in enumerate(registros):


            valores = [

                registro["id"],

                registro["centro"],

                registro["nombre_centro"],

                registro["periodo"],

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


        self.registro_id = int(

            item.text()

        )


        self.accept()


class DialogoPeriodosConectados(QDialog):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.periodo = None
        self.registro_id = None

        self.setWindowTitle(
            "Consultar período - Planificación Familiar"
        )

        self.resize(850, 480)

        layout = QVBoxLayout(self)

        titulo = QLabel("Períodos disponibles")

        titulo.setStyleSheet("""
            font-size: 19px;
            font-weight: bold;
            color: #164B83;
        """)

        layout.addWidget(titulo)

        ayuda = QLabel(
            "Se muestran períodos encontrados en Captura, "
            "Consultas Médicas, Entrega de Anticonceptivos "
            "e Informe Mensual B."
        )

        ayuda.setWordWrap(True)
        layout.addWidget(ayuda)

        self.tabla = QTableWidget()
        self.tabla.setColumnCount(4)

        self.tabla.setHorizontalHeaderLabels([
            "Período",
            "Centro",
            "Fuentes disponibles",
            "Captura guardada",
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

        self.cargar_periodos()

    def tabla_existe(self, conexion, tabla):

        fila = conexion.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type='table'
            AND name=?
            """,
            (tabla,)
        ).fetchone()

        return fila is not None

    def cargar_periodos(self):

        periodos = {}

        meses = {
            "enero": 1, "febrero": 2, "marzo": 3,
            "abril": 4, "mayo": 5, "junio": 6,
            "julio": 7, "agosto": 8, "septiembre": 9,
            "setiembre": 9, "octubre": 10,
            "noviembre": 11, "diciembre": 12,
        }

        def mes_numero(valor):
            texto = str(valor).strip().lower()
            if texto in meses:
                return meses[texto]
            try:
                numero = int(texto)
                if 1 <= numero <= 12:
                    return numero
            except ValueError:
                pass
            return None

        def agregar(centro, mes, anio, fuente, captura_id=None):
            mes = mes_numero(mes)
            try:
                anio = int(anio)
            except Exception:
                return
            if mes is None:
                return

            clave = ( mes, anio)
            if clave not in periodos:
                periodos[clave] = {
                    "centro": CENTRO_CODIGO,
                     "mes": mes,
                     "anio": anio,
                     "fuentes": set(),
                     "captura_id": None,
    }
            

            periodos[clave]["fuentes"].add(fuente)
            if captura_id is not None:
                periodos[clave]["captura_id"] = int(captura_id)

        for registro in listar_capturas():
            texto = str(registro["periodo"]).replace("-", "/")
            partes = texto.split("/")
            if len(partes) == 2:
                agregar(
                    registro["centro"],
                    partes[0],
                    partes[1],
                    "Captura",
                    registro["id"]
                )

        try:
            for registro in listar_informes_anticonceptivos():
                agregar(
                    "90000",
                    registro["mes"],
                    registro["anio"],
                    "Informe de anticonceptivos"
                )
        except Exception:
            pass

        try:
            with conectar() as conexion:
                tablas = [
                    ("registro_consultas_medicas", "Consultas médicas"),
                    ("registro_entrega_anticonceptivos", "Entrega diaria"),
                    ("informe_mensual_realizaciones", "Informe mensual B"),
                ]

                for tabla, fuente in tablas:
                    if not self.tabla_existe(conexion, tabla):
                        continue

                    filas = conexion.execute(
                        f"""
                        SELECT DISTINCT centro_codigo, mes, anio
                        FROM {tabla}
                        """
                    ).fetchall()

                    for fila in filas:
                        agregar(
                            fila["centro_codigo"],
                            fila["mes"],
                            fila["anio"],
                            fuente
                        )
        except Exception:
            pass

        self._datos = sorted(
            periodos.values(),
            key=lambda dato: (dato["anio"], dato["mes"]),
            reverse=True
        )

        self.tabla.setRowCount(len(self._datos))

        for fila, dato in enumerate(self._datos):
            valores = [
                f"{dato['mes']:02d}/{dato['anio']}",
                dato["centro"],
                ", ".join(sorted(dato["fuentes"])),
                "Sí" if dato["captura_id"] is not None else "No",
            ]

            for columna, valor in enumerate(valores):
                self.tabla.setItem(
                    fila, columna, QTableWidgetItem(str(valor))
                )


    def seleccionar(self, *args):

        fila = self.tabla.currentRow()

        if fila < 0:

            QMessageBox.warning(
                self,
                "Seleccionar período",
                "Seleccione un período."
            )

            return

        dato = self._datos[fila]

        self.periodo = (
            f"{dato['mes']:02d}/"
            f"{dato['anio']}"
        )

        self.registro_id = (
            dato["captura_id"]
        )

        self.accept()


class Formulario1(QWidget):


    def __init__(self):


        super().__init__()


        crear_tablas()


        self.registro_actual = None


        self.campos = {}


        self.setWindowTitle(

            "DEMO - Formulario de Captura de Planificación Familiar"

        )


        self.resize(1100, 800)


        self.setMinimumSize(780, 600)


        self.crear_interfaz()


        self.aplicar_estilos()


        self.configurar_zoom_accesible()


    def crear_interfaz(self):


        principal = QVBoxLayout(self)


        principal.setContentsMargins(

            0, 0, 0, 0

        )


        principal.setSpacing(0)


        encabezado = QLabel(

            "CENTRO DE SALUD DEMOSTRATIVO\n"

            "PROGRAMA DE PLANIFICACIÓN FAMILIAR"

        )


        encabezado.setObjectName(

            "encabezado"

        )


        encabezado.setAlignment(

            Qt.AlignCenter

        )


        encabezado.setMinimumHeight(90)


        principal.addWidget(encabezado)


        self.paginas = QStackedWidget()


        self.pagina1 = self.crear_pantalla_1()


        self.pagina2 = self.crear_pantalla_2()


        self.paginas.addWidget(

            self.pagina1

        )


        self.paginas.addWidget(

            self.pagina2

        )


        principal.addWidget(

            self.paginas

        )


    def crear_datos_generales(self, numero):

        contenedor = QGroupBox(
            f"Formulario de Captura - Pantalla {numero}"
        )

        layout = QGridLayout(contenedor)
        layout.setSpacing(12)

        etiqueta_centro = QLabel("Centro:")
        etiqueta_nombre = QLabel("Nombre del centro:")
        etiqueta_periodo = QLabel("Período:")
        etiqueta_responsable = QLabel("Responsable:")

        if numero == 1:

            self.centro = QLineEdit()
            self.centro.setText("900000")

            self.nombre_centro = QLineEdit()
            self.nombre_centro.setText(
                "Centro de Salud Demostrativo"
            )

            self.periodo = QLineEdit()
            self.periodo.setPlaceholderText(
                "Ejemplo: 09/2026"
            )

            self.responsable = SelectorResponsable(
            self,
            RESPONSABLE_PREDETERMINADO
        )

            campo_centro = self.centro
            campo_nombre = self.nombre_centro
            campo_periodo = self.periodo
            campo_responsable = self.responsable

            self.centro.textChanged.connect(
                self.sincronizar_encabezados
            )
            self.nombre_centro.textChanged.connect(
                self.sincronizar_encabezados
            )
            self.periodo.textChanged.connect(
                self.sincronizar_encabezados
            )
            self.responsable.textChanged.connect(
                self.sincronizar_encabezados
            )

        else:

            self.centro_2 = QLineEdit()
            self.nombre_centro_2 = QLineEdit()
            self.periodo_2 = QLineEdit()
            self.responsable_2 = QLineEdit()

            self.centro_2.setReadOnly(True)
            self.nombre_centro_2.setReadOnly(True)
            self.periodo_2.setReadOnly(True)
            self.responsable_2.setReadOnly(True)

            campo_centro = self.centro_2
            campo_nombre = self.nombre_centro_2
            campo_periodo = self.periodo_2
            campo_responsable = self.responsable_2

            if hasattr(self, "centro"):
                self.centro_2.setText(self.centro.text())

            if hasattr(self, "nombre_centro"):
                self.nombre_centro_2.setText(
                    self.nombre_centro.text()
                )

            if hasattr(self, "periodo"):
                self.periodo_2.setText(self.periodo.text())

            if hasattr(self, "responsable"):
                self.responsable_2.setText(
                    self.responsable.text()
                )

        layout.addWidget(etiqueta_centro, 0, 0)
        layout.addWidget(campo_centro, 0, 1)
        layout.addWidget(etiqueta_periodo, 0, 2)
        layout.addWidget(campo_periodo, 0, 3)
        layout.addWidget(etiqueta_nombre, 1, 0)
        layout.addWidget(campo_nombre, 1, 1, 1, 3)
        layout.addWidget(etiqueta_responsable, 2, 0)
        layout.addWidget(
            campo_responsable,
            2,
            1,
            1,
            3
        )

        return contenedor


    def sincronizar_encabezados(self):

        if not hasattr(self, "centro_2"):
            return

        if not hasattr(self, "nombre_centro_2"):
            return

        if not hasattr(self, "periodo_2"):
            return

        if not hasattr(self, "responsable_2"):
            return

        self.centro_2.setText(
            self.centro.text()
        )

        self.nombre_centro_2.setText(
            self.nombre_centro.text()
        )

        self.periodo_2.setText(
            self.periodo.text()
        )

        self.responsable_2.setText(
            self.responsable.text()
        )


    def crear_campo_numerico(self):


        campo = QLineEdit()


        campo.setText("0")


        validador = QIntValidator(

            0,

            999999999,

            campo

        )


        campo.setValidator(

            validador

        )


        campo.setAlignment(

            Qt.AlignRight

        )


        campo.setMinimumWidth(85)


        campo.setMaximumHeight(38)


        campo.setPlaceholderText("0")


        return campo


    def crear_seccion(

        self,

        titulo,

        campos

    ):


        grupo = QGroupBox(titulo)


        layout = QGridLayout(grupo)


        layout.setContentsMargins(

            15, 22, 15, 15

        )


        layout.setHorizontalSpacing(14)


        layout.setVerticalSpacing(10)


        for indice, (clave, nombre) in enumerate(campos):


            fila = indice // 2


            columna = (indice % 2) * 2


            etiqueta = QLabel(nombre)


            etiqueta.setWordWrap(True)


            campo = self.crear_campo_numerico()


            self.campos[clave] = campo


            layout.addWidget(

                etiqueta,

                fila,

                columna

            )


            layout.addWidget(

                campo,

                fila,

                columna + 1

            )


        return grupo


    def crear_pantalla_1(self):


        pagina = QWidget()


        layout = QVBoxLayout(pagina)


        scroll = QScrollArea()


        scroll.setWidgetResizable(True)


        scroll.setFrameShape(

            QScrollArea.NoFrame

        )


        contenido = QWidget()


        vertical = QVBoxLayout(contenido)


        vertical.setContentsMargins(

            25, 20, 25, 20

        )


        vertical.setSpacing(15)


        vertical.addWidget(

            self.crear_datos_generales(1)

        )


        fila_consultas = QGridLayout()


        for indice in range(4):


            titulo, campos = (

                SECCIONES_PANTALLA_1[indice]

            )


            grupo = self.crear_seccion(

                titulo,

                campos

            )


            fila_consultas.addWidget(

                grupo,

                indice // 2,

                indice % 2

            )


        vertical.addLayout(

            fila_consultas

        )


        titulo, campos = (

            SECCIONES_PANTALLA_1[4]

        )


        vertical.addWidget(

            self.crear_seccion(

                titulo,

                campos

            )

        )


        titulo, campos = (

            SECCIONES_PANTALLA_1[5]

        )


        vertical.addWidget(

            self.crear_seccion(

                titulo,

                campos

            )

        )


        titulo, campos = (

            SECCIONES_PANTALLA_1[6]

        )


        vertical.addWidget(

            self.crear_seccion(

                titulo,

                campos

            )

        )


        titulo, campos = (

            SECCIONES_PANTALLA_1[7]

        )


        vertical.addWidget(

            self.crear_seccion(

                titulo,

                campos

            )

        )


        vertical.addStretch()


        scroll.setWidget(

            contenido

        )


        layout.addWidget(

            scroll

        )


        botones = QHBoxLayout()


        boton_agregar = self.crear_boton(

            "Agregar",

            self.agregar

        )


        boton_eliminar = self.crear_boton(

            "Eliminar",

            self.eliminar

        )


        boton_consultar = self.crear_boton(

            "Consultar",

            self.consultar

        )


        boton_actualizar = self.crear_boton(

            "Actualizar datos",

            lambda: self.actualizar_desde_registros(
                mostrar_mensaje=True
            )

        )

        boton_pdf = self.crear_boton(

            "Generar PDF",

            self.generar_pdf

        )


        boton_siguiente = self.crear_boton(

            "Siguiente →",

            self.ir_pantalla_2

        )


        boton_salir = self.crear_boton(

            "Salir",

            self.close

        )


        for boton in [

            boton_agregar,


            boton_eliminar,

            boton_consultar,

            boton_actualizar,

            boton_pdf,

            boton_siguiente,

            boton_salir,

        ]:


            botones.addWidget(

                boton

            )


        layout.addLayout(

            botones

        )


        return pagina


    def crear_pantalla_2(self):


        pagina = QWidget()


        layout = QVBoxLayout(pagina)


        scroll = QScrollArea()


        scroll.setWidgetResizable(True)


        scroll.setFrameShape(

            QScrollArea.NoFrame

        )


        contenido = QWidget()


        vertical = QVBoxLayout(contenido)


        vertical.setContentsMargins(

            25, 20, 25, 20

        )


        vertical.setSpacing(20)


        vertical.addWidget(

            self.crear_datos_generales(2)

        )


        for titulo, campos in SECCIONES_PANTALLA_2:


            vertical.addWidget(

                self.crear_seccion(

                    titulo,

                    campos

                )

            )


        vertical.addStretch()


        scroll.setWidget(

            contenido

        )


        layout.addWidget(

            scroll

        )


        botones = QHBoxLayout()


        boton_anterior = self.crear_boton(

            "← Anterior",

            self.ir_pantalla_1

        )


        boton_guardar = self.crear_boton(

            "Guardar",

            self.guardar

        )


        boton_cancelar = self.crear_boton(

            "Cancelar",

            self.cancelar

        )


        botones.addStretch()


        botones.addWidget(

            boton_anterior

        )


        botones.addWidget(

            boton_guardar

        )


        botones.addWidget(

            boton_cancelar

        )


        botones.addStretch()


        layout.addLayout(

            botones

        )


        return pagina


    def crear_boton(

        self,

        texto,

        funcion

    ):


        boton = QPushButton(

            texto

        )


        boton.setMinimumHeight(

            42

        )


        boton.setCursor(

            Qt.PointingHandCursor

        )


        boton.clicked.connect(

            funcion

        )


        return boton


    def ir_pantalla_1(self):


        self.paginas.setCurrentIndex(

            0

        )


    def ir_pantalla_2(self):


        if not self.validar_encabezado():

            return


        self.paginas.setCurrentIndex(

            1

        )


    def obtener_mes_anio(self):

        texto = self.periodo.text().strip()

        if not texto:
            return None, None

        for separador in ["/", "-", "."]:

            if separador not in texto:
                continue

            partes = [
                p.strip()
                for p in texto.split(
                    separador
                )
                if p.strip()
            ]

            if len(partes) != 2:
                continue

            try:
                primero = int(partes[0])
                segundo = int(partes[1])
            except ValueError:
                continue

            if 1 <= primero <= 12 and segundo >= 1900:
                return primero, segundo

            if primero >= 1900 and 1 <= segundo <= 12:
                return segundo, primero

        return None, None

    def desbloquear_campos_conectados(self):

        claves = (
            list(CAMPOS_DESDE_FORM3.keys())
            + list(CAMPOS_DESDE_FORM4.keys())
            + list(CAMPOS_DESDE_FORM5.keys())
            + [
                "ester_laparoscopia",
                "activos_orales",
                "activos_diu",
                "activos_implante",
                "activos_iny_mensual",
                "activos_iny_trimestral",
                "activos_condones",
                "ester_sub_masculina",
                "ester_sub_femenina",
                "activos_ester_femeninas",
                "activos_ester_masculinas",
                "morb_ester_masculinas",
                "morb_ester_femeninas",
                "fallas_ester_masculinas",
                "fallas_ester_femeninas",
            ]
        )

        for clave in claves:

            if clave not in self.campos:
                continue

            campo = self.campos[clave]

            campo.setReadOnly(False)
            campo.setToolTip("")
            campo.setStyleSheet("")

    def establecer_automatico(
        self,
        clave,
        valor,
        origen
    ):

        if clave not in self.campos:
            return

        campo = self.campos[clave]

        campo.setText(
            str(int(valor or 0))
        )

        campo.setReadOnly(True)

        campo.setToolTip(
            f"Dato automático desde {origen}."
        )

        campo.setStyleSheet(
            "background-color: #E9F2FB; "
            "font-weight: bold;"
        )

    def normalizar_mes(self, valor):

        texto = str(valor).strip().lower()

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

    def obtener_informe2_del_mes(self, mes, anio):

        try:
            registros = listar_informes_anticonceptivos()
        except Exception:
            return None

        for registro in registros:

            mes_registro = self.normalizar_mes(
                registro.get("mes", "")
            )

            try:
                anio_registro = int(
                    registro.get("anio", 0)
                )
            except (TypeError, ValueError):
                continue

            if mes_registro == mes and anio_registro == anio:

                try:
                    return obtener_informe_anticonceptivos(
                        registro["id"]
                    )
                except Exception:
                    return None

        return None

    def actualizar_desde_registros(
        self,
        mostrar_mensaje=True
    ):

        mes, anio = self.obtener_mes_anio()

        if mes is None or anio is None:

            if mostrar_mensaje:
                QMessageBox.warning(
                    self,
                    "Período",
                    (
                        "Ingrese el período en formato MM/AAAA.\n\n"
                        "Ejemplo: 07/2026"
                    )
                )

            return False

        self.desbloquear_campos_conectados()
        fuentes = []


        informe2 = self.obtener_informe2_del_mes(
            mes,
            anio
        )

        if informe2:
            datos2 = informe2.get(
                "datos",
                {}
            )

            def entregado(clave):
                bloque = datos2.get(
                    clave,
                    {}
                )

                if isinstance(
                    bloque,
                    dict
                ):
                    return int(
                        bloque.get(
                            "entregado",
                            0
                        )
                        or 0
                    )

                return 0

            respaldo = {
                "entrega_orales":
                    entregado("total_orales"),
                "entrega_diu":
                    entregado("total_diu"),
                "entrega_condones":
                    entregado("total_condones"),
                "entrega_iny_mensual":
                    entregado("iny_mensual"),
                "entrega_iny_trimestral":
                    entregado("iny_trimestral"),
                "entrega_implante":
                    entregado("implante"),
            }

            for clave, valor in respaldo.items():
                self.establecer_automatico(
                    clave,
                    valor,
                    "Informe mensual de anticonceptivos"
                )

            fuentes.append(
                "Informe mensual de anticonceptivos"
            )


        def obtener_tabulador_compatible(
            tipo
        ):
            for centro in CENTROS_COMPATIBLES:
                try:
                    datos = obtener_totales_tabulador(
                        tipo,
                        centro,
                        mes,
                        anio
                    )
                except Exception:
                    datos = None

                if datos:
                    return datos

            return None


        t6 = obtener_tabulador_compatible(
            "salud_reproductiva"
        )

        if t6:

            mapa6 = {
                "orales_inscripcion":
                    "ins_orales",
                "orales_subsecuentes":
                    "sub_orales",
                "diu_inscripcion":
                    "ins_diu",
                "diu_subsecuentes":
                    "sub_diu",
                "implante_inscripcion":
                    "ins_implante",
                "implante_subsecuentes":
                    "sub_implante",
                "iny_ins_mensual":
                    "ins_iny_mensual",
                "iny_ins_trimestral":
                    "ins_iny_trimestral",
                "iny_sub_mensual":
                    "sub_iny_mensual",
                "iny_sub_trimestral":
                    "sub_iny_trimestral",
                "morb_orales":
                    "morb_orales",
                "morb_diu":
                    "morb_diu",
                "morb_implante":
                    "morb_implante",
                "morb_iny_mensual":
                    "morb_iny_mensual",
                "morb_iny_trimestral":
                    "morb_iny_trimestral",
                "fallas_orales":
                    "falla_orales",
                "fallas_diu":
                    "falla_diu",
                "fallas_implante":
                    "falla_implante",
                "fallas_iny_mensual":
                    "falla_iny_mensual",
                "fallas_iny_trimestral":
                    "falla_iny_trimestral",
            }

            for destino, origen in mapa6.items():
                self.establecer_automatico(
                    destino,
                    t6.get(
                        origen,
                        0
                    ),
                    "Tabulador de Salud Reproductiva"
                )

            fuentes.append(
                "Tabulador de Salud Reproductiva"
            )


        t7 = obtener_tabulador_compatible(
            "tabulador_n3"
        )

        if t7:

            mapa7 = {
                "activos_orales":
                    "activas_orales",
                "activos_diu":
                    "activas_diu",
                "activos_implante":
                    "activas_implante",
                "activos_iny_mensual":
                    "activas_iny_mensual",
                "activos_iny_trimestral":
                    "activas_iny_trimestral",
                "activos_condones":
                    "activas_condones",
            }

            for destino, origen in mapa7.items():
                self.establecer_automatico(
                    destino,
                    t7.get(
                        origen,
                        0
                    ),
                    "Tabulador N.º 3"
                )

            fuentes.append(
                "Tabulador N.º 3"
            )


        t8 = obtener_tabulador_compatible(
            "planificacion_enfermeria"
        )

        if t8:

            mapa8 = {
                "entrega_orales":
                    "entrega_orales",
                "entrega_diu":
                    "entrega_diu",
                "entrega_implante":
                    "entrega_implante",
                "entrega_condones":
                    "entrega_condones",
            }

            for destino, origen in mapa8.items():
                self.establecer_automatico(
                    destino,
                    t8.get(
                        origen,
                        0
                    ),
                    "Tabulador de Planificación"
                )

            fuentes.append(
                "Tabulador de Planificación"
            )


        registros_f3 = []
        centro_f3 = None

        for centro in CENTROS_COMPATIBLES:

            try:
                registros = obtener_consultas_periodo(
                    centro,
                    mes,
                    anio
                )
            except Exception:
                registros = []

            if registros:
                registros_f3 = registros
                centro_f3 = centro
                break

        if (
            registros_f3
            and centro_f3 is not None
            and not t6
        ):
            try:
                t3 = obtener_totales_consultas(
                    centro_f3,
                    mes,
                    anio
                )
            except Exception:
                t3 = {}

            for destino, origen in (
                CAMPOS_DESDE_FORM3.items()
            ):
                self.establecer_automatico(
                    destino,
                    t3.get(
                        origen,
                        0
                    ),
                    "Registro diario de consultas médicas"
                )

            fuentes.append(
                "Registro diario de consultas médicas"
            )


        registros_f4 = []
        centro_f4 = None

        for centro in CENTROS_COMPATIBLES:

            try:
                registros = obtener_entregas_periodo(
                    centro,
                    mes,
                    anio
                )
            except Exception:
                registros = []

            if registros:
                registros_f4 = registros
                centro_f4 = centro
                break

        if (
            registros_f4
            and centro_f4 is not None
        ):
            try:
                t4 = obtener_totales_entregas(
                    centro_f4,
                    mes,
                    anio
                )
            except Exception:
                t4 = {}

            for destino, origen in (
                CAMPOS_DESDE_FORM4.items()
            ):
                self.establecer_automatico(
                    destino,
                    t4.get(
                        origen,
                        0
                    ),
                    "Registro diario de entrega de anticonceptivos"
                )

            fuentes.append(
                "Registro diario de entrega de anticonceptivos"
            )


        informe5 = None

        for centro in CENTROS_COMPATIBLES:

            try:
                encontrado = obtener_informe_realizaciones(
                    centro,
                    mes,
                    anio
                )
            except Exception:
                encontrado = None

            if encontrado:
                informe5 = encontrado
                break

        if informe5:
            datos5 = informe5.get(
                "datos",
                {}
            )

            for destino, origen in (
                CAMPOS_DESDE_FORM5.items()
            ):
                self.establecer_automatico(
                    destino,
                    datos5.get(
                        origen,
                        0
                    ),
                    "Informe mensual B"
                )

            laparoscopia = (
                int(
                    datos5.get(
                        "ester_lap_anillos",
                        0
                    )
                    or 0
                )
                + int(
                    datos5.get(
                        "ester_lap_cauterio",
                        0
                    )
                    or 0
                )
            )

            self.establecer_automatico(
                "ester_laparoscopia",
                laparoscopia,
                "Informe mensual B"
            )


            ester_femeninas = (
                int(
                    datos5.get(
                        "ester_postparto",
                        0
                    )
                    or 0
                )
                + int(
                    datos5.get(
                        "ester_lap_anillos",
                        0
                    )
                    or 0
                )
                + int(
                    datos5.get(
                        "ester_lap_cauterio",
                        0
                    )
                    or 0
                )
                + int(
                    datos5.get(
                        "ester_minilaparo",
                        0
                    )
                    or 0
                )
                + int(
                    datos5.get(
                        "ester_histerectomia",
                        0
                    )
                    or 0
                )
            )

            ester_masculinas = int(
                datos5.get(
                    "ester_vasectomia",
                    0
                )
                or 0
            )

            campos_femeninos = [
                "ester_sub_femenina",
                "activos_ester_femeninas",
                "morb_ester_femeninas",
                "fallas_ester_femeninas",
            ]

            campos_masculinos = [
                "ester_sub_masculina",
                "activos_ester_masculinas",
                "morb_ester_masculinas",
                "fallas_ester_masculinas",
            ]

            for clave in campos_femeninos:
                self.establecer_automatico(
                    clave,
                    ester_femeninas,
                    (
                        "Informe mensual B - "
                        "procedimientos femeninos"
                    )
                )

            for clave in campos_masculinos:
                self.establecer_automatico(
                    clave,
                    ester_masculinas,
                    (
                        "Informe mensual B - "
                        "vasectomías"
                    )
                )

            fuentes.append(
                "Informe mensual B"
            )

        self.sincronizar_encabezados()

        if mostrar_mensaje:

            if fuentes:
                QMessageBox.information(
                    self,
                    "Datos actualizados",
                    (
                        f"Se consolidó el período "
                        f"{mes:02d}/{anio}.\n\n"
                        "Fuentes encontradas:\n• "
                        + "\n• ".join(fuentes)
                        + (
                            "\n\nLos registros diarios se "
                            "sumaron dentro del mes. "
                            "Los resultados repetidos entre "
                            "formularios no se sumaron otra vez."
                        )
                    )
                )

            else:
                QMessageBox.information(
                    self,
                    "Sin datos",
                    (
                        "No se encontraron datos para "
                        f"{mes:02d}/{anio}."
                    )
                )

        return bool(fuentes)


    def validar_encabezado(self):


        if not self.centro.text().strip():


            QMessageBox.warning(

                self,

                "Campo obligatorio",

                "Debe ingresar el código del centro."

            )


            self.centro.setFocus()


            return False


        if not self.periodo.text().strip():


            QMessageBox.warning(

                self,

                "Campo obligatorio",

                "Debe ingresar el período."

            )


            self.periodo.setFocus()


            return False


        return True


    def obtener_datos(self):


        datos = {}


        for clave, campo in self.campos.items():


            texto = campo.text().strip()


            if texto == "":


                datos[clave] = 0


            else:


                datos[clave] = int(texto)


        datos["responsable"] = (
            self.responsable.text().strip()
            or RESPONSABLE_PREDETERMINADO
        )

        return datos


    def limpiar(self):


        self.registro_actual = None


        self.centro.clear()


        self.nombre_centro.clear()


        self.periodo.clear()

        self.responsable.setText(
            RESPONSABLE_PREDETERMINADO
        )


        for campo in self.campos.values():


            campo.setText("0")


        self.paginas.setCurrentIndex(

            0

        )


    def agregar(self):


        if self.registro_actual is not None:


            respuesta = QMessageBox.question(

                self,

                "Nuevo registro",

                (

                    "Hay un registro seleccionado.\n\n"

                    "¿Desea comenzar un registro nuevo?"

                ),

                QMessageBox.Yes | QMessageBox.No,

                QMessageBox.No

            )


            if respuesta != QMessageBox.Yes:

                return


            self.limpiar()


            return


        self.ir_pantalla_2()


    def guardar(self):


        if not self.validar_encabezado():

            return


        centro = self.centro.text().strip()


        nombre = self.nombre_centro.text().strip()


        periodo = self.periodo.text().strip()


        datos = self.obtener_datos()


        try:


            if self.registro_actual is None:


                existente = buscar_captura(

                    centro,

                    periodo

                )


                registro_id = guardar_captura(

                    centro,

                    nombre,

                    periodo,

                    datos

                )


                self.registro_actual = registro_id


                mensaje = (

                    "Registro guardado correctamente."

                )


            else:


                modificado = modificar_captura(

                    self.registro_actual,

                    centro,

                    nombre,

                    periodo,

                    datos

                )


                if not modificado:


                    QMessageBox.warning(

                        self,

                        "Registro no encontrado",

                        "No se encontró el registro para modificar."

                    )


                    return


                mensaje = (

                    "Registro modificado correctamente."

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

                    "Ya existe un registro con "

                    "este centro y período."

                )

            )


        except Exception as error:


            QMessageBox.critical(

                self,

                "Error",

                (

                    "No se pudo guardar el registro.\n\n"

                    f"Detalle: {error}"

                )

            )


    def seleccionar_registro(self):


        dialogo = DialogoRegistros(

            self

        )


        resultado = dialogo.exec()


        if resultado != QDialog.Accepted:

            return None


        return dialogo.registro_id


    def cargar_registro(self, registro_id):


        registro = obtener_captura(

            registro_id

        )


        if registro is None:


            QMessageBox.warning(

                self,

                "Registro no encontrado",

                "No se encontró el registro seleccionado."

            )


            return False


        self.registro_actual = registro["id"]


        self.centro.setText(

            registro["centro"]

        )


        self.nombre_centro.setText(

            registro["nombre_centro"] or ""

        )


        self.periodo.setText(

            registro["periodo"]

        )


        datos = registro["datos"]

        self.responsable.setText(
            datos.get(
                "responsable",
                RESPONSABLE_PREDETERMINADO
            )
            or RESPONSABLE_PREDETERMINADO
        )


        for clave, campo in self.campos.items():


            valor = datos.get(

                clave,

                0

            )


            campo.setText(

                str(int(valor))

            )


        self.ir_pantalla_1()


        self.actualizar_desde_registros(
            mostrar_mensaje=False
        )

        return True


    def consultar(self):

        dialogo = DialogoPeriodosConectados(
            self
        )

        if (
            dialogo.exec()
            != QDialog.Accepted
        ):
            return

        if dialogo.registro_id is not None:

            self.cargar_registro(
                dialogo.registro_id
            )

        else:

            self.registro_actual = None

            for campo in self.campos.values():

                if not campo.isReadOnly():
                    campo.setText("0")

        self.periodo.setText(
            dialogo.periodo
        )

        self.actualizar_desde_registros(
            mostrar_mensaje=False
        )

        self.ir_pantalla_1()


    def seleccionar_para_modificar(self):


        registro_id = self.seleccionar_registro()


        if registro_id is None:

            return


        if self.cargar_registro(registro_id):


            QMessageBox.information(

                self,

                "Modificar registro",

                (

                    "Puede modificar los campos.\n\n"

                    "Cuando termine, presione Siguiente "

                    "y después Guardar."

                )

            )


    def eliminar(self):


        registro_id = self.seleccionar_registro()


        if registro_id is None:

            return


        respuesta = QMessageBox.question(

            self,

            "Eliminar registro",

            (

                "¿Está segura de eliminar "

                "el registro seleccionado?\n\n"

                "Esta acción no se puede deshacer."

            ),

            QMessageBox.Yes | QMessageBox.No,

            QMessageBox.No

        )


        if respuesta != QMessageBox.Yes:

            return


        try:


            eliminado = eliminar_captura(

                registro_id

            )


            if eliminado:


                if self.registro_actual == registro_id:


                    self.limpiar()


                QMessageBox.information(

                    self,

                    "Registro eliminado",

                    "El registro fue eliminado correctamente."

                )


            else:


                QMessageBox.warning(

                    self,

                    "Registro no encontrado",

                    "No se encontró el registro."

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

                "Se limpiará el formulario actual."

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

                    "Primero debe guardar el registro "

                    "antes de generar el PDF."

                )

            )


            return


        try:


            registro = obtener_captura(

                self.registro_actual

            )


            if registro is None:


                QMessageBox.warning(

                    self,

                    "Registro no encontrado",

                    "No se encontró el registro guardado."

                )


                return


            fecha = datetime.now().strftime(

                "%Y%m%d_%H%M%S"

            )


            nombre_archivo = (

                f"Planificacion_Familiar_"

                f"{self.registro_actual}_{fecha}.pdf"

            )


            ruta = (

                CARPETA_PDF / nombre_archivo

            )


            crear_pdf(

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
            os.startfile(str(ruta))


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

                font-size: 12px;

                color: #243247;

                background-color: #F3F6FA;

            }



            QLabel#encabezado {

                background-color: #123F72;

                color: white;

                font-size: 19px;

                font-weight: bold;

                padding: 15px;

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

                background-color: #FFFFFF;

                border: 1px solid #B9C9DA;

                border-radius: 5px;

                padding: 6px;

                min-height: 25px;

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



            QScrollArea {

                border: none;

            }



            QTableWidget {

                background-color: white;

                alternate-background-color: #EDF4FC;

                gridline-color: #DCE5EF;

            }



        """)


def pdf_texto(c, texto, x, y, tamano=8):


    c.setFont(

        "Helvetica",

        tamano

    )


    texto = str(

        texto if texto is not None else ""

    )


    texto = texto.encode(

        "cp1252",

        errors="replace"

    ).decode("cp1252")


    c.drawString(

        x,

        y,

        texto

    )


def pdf_encabezado(

    c,

    registro,

    numero

):


    ancho, alto = landscape(A4)


    c.setFillColorRGB(

        0.07, 0.25, 0.45

    )


    c.rect(

        0,

        alto - 72,

        ancho,

        72,

        fill=1,

        stroke=0

    )


    c.setFillColorRGB(

        1, 1, 1

    )


    c.setFont(

        "Helvetica-Bold",

        14

    )


    c.drawCentredString(

        ancho / 2,

        alto - 30,

        "CENTRO DE SALUD DEMOSTRATIVO"

    )


    c.setFont(

        "Helvetica-Bold",

        12

    )


    c.drawCentredString(

        ancho / 2,

        alto - 50,

        "PROGRAMA DE PLANIFICACIÓN FAMILIAR"

    )


    c.setFillColorRGB(

        0, 0, 0

    )


    pdf_texto(

        c,

        f"Centro: {registro['centro']}",

        35,

        alto - 95,

        10

    )


    pdf_texto(

        c,

        f"Nombre del centro: {registro['nombre_centro']}",

        170,

        alto - 95,

        10

    )


    pdf_texto(

        c,

        f"Período: {registro['periodo']}",

        650,

        alto - 95,

        10

    )


    pdf_texto(

        c,

        f"Formulario de Captura - Pantalla {numero}",

        35,

        alto - 117,

        10

    )

    pdf_texto(
        c,
        (
            "Responsable: "
            f"{registro['datos'].get('responsable', RESPONSABLE_PREDETERMINADO)}"
        ),
        350,
        alto - 117,
        10
    )


def pdf_seccion(

    c,

    titulo,

    campos,

    datos,

    x,

    y,

    ancho

):


    alto_fila = 15


    alto_titulo = 21


    alto_total = (

        alto_titulo

        + len(campos) * alto_fila

    )


    c.setFillColorRGB(

        0.10, 0.30, 0.52

    )


    c.rect(

        x,

        y - alto_titulo,

        ancho,

        alto_titulo,

        fill=1,

        stroke=0

    )


    c.setFillColorRGB(

        1, 1, 1

    )


    c.setFont(

        "Helvetica-Bold",

        8

    )


    titulo_pdf = titulo.encode(

        "cp1252",

        errors="replace"

    ).decode("cp1252")


    c.drawString(

        x + 7,

        y - 14,

        titulo_pdf

    )


    c.setFillColorRGB(

        0, 0, 0

    )


    for indice, (clave, nombre) in enumerate(campos):


        fila_y = (

            y

            - alto_titulo

            - (indice + 1) * alto_fila

        )


        c.setStrokeColorRGB(

            0.72, 0.78, 0.84

        )


        c.rect(

            x,

            fila_y,

            ancho,

            alto_fila,

            fill=0,

            stroke=1

        )


        pdf_texto(

            c,

            nombre,

            x + 7,

            fila_y + 4,

            7

        )


        valor = datos.get(

            clave,

            0

        )


        c.setFont(

            "Helvetica-Bold",

            8

        )


        c.drawRightString(

            x + ancho - 8,

            fila_y + 4,

            str(valor)

        )


    return y - alto_total


def crear_pdf(

    registro,

    ruta

):


    c = canvas.Canvas(

        str(ruta),

        pagesize=landscape(A4)

    )


    ancho, alto = landscape(A4)


    datos = registro["datos"]


    pdf_encabezado(

        c,

        registro,

        1

    )


    margen = 35


    separacion = 12


    ancho_columna = (

        ancho

        - margen * 2

        - separacion

    ) / 2


    izquierda = margen


    derecha = (

        margen

        + ancho_columna

        + separacion

    )


    y_inicio = alto - 135


    y_izq = pdf_seccion(

        c,

        *SECCIONES_PANTALLA_1[0],

        datos,

        izquierda,

        y_inicio,

        ancho_columna

    )


    y_izq -= 12


    y_izq = pdf_seccion(

        c,

        *SECCIONES_PANTALLA_1[1],

        datos,

        izquierda,

        y_izq,

        ancho_columna

    )


    y_izq -= 12


    y_izq = pdf_seccion(

        c,

        *SECCIONES_PANTALLA_1[3],

        datos,

        izquierda,

        y_izq,

        ancho_columna

    )


    y_izq -= 12


    y_izq = pdf_seccion(

        c,

        *SECCIONES_PANTALLA_1[5],

        datos,

        izquierda,

        y_izq,

        ancho_columna

    )


    y_izq -= 12


    pdf_seccion(

        c,

        *SECCIONES_PANTALLA_1[6],

        datos,

        izquierda,

        y_izq,

        ancho_columna

    )


    y_der = pdf_seccion(

        c,

        *SECCIONES_PANTALLA_1[2],

        datos,

        derecha,

        y_inicio,

        ancho_columna

    )


    y_der -= 12


    y_der = pdf_seccion(

        c,

        *SECCIONES_PANTALLA_1[4],

        datos,

        derecha,

        y_der,

        ancho_columna

    )


    y_der -= 12


    pdf_seccion(

        c,

        *SECCIONES_PANTALLA_1[7],

        datos,

        derecha,

        y_der,

        ancho_columna

    )


    c.showPage()


    pdf_encabezado(

        c,

        registro,

        2

    )


    pdf_seccion(

        c,

        *SECCIONES_PANTALLA_2[0],

        datos,

        izquierda,

        y_inicio,

        ancho_columna

    )


    pdf_seccion(

        c,

        *SECCIONES_PANTALLA_2[1],

        datos,

        derecha,

        y_inicio,

        ancho_columna

    )


    c.save()


if __name__ == "__main__":


    app = QApplication(sys.argv)


    ventana = Formulario1()


    ventana.show()


    sys.exit(

        app.exec()

    )