
import sys

from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QPushButton,
    QFrame,
    QTabWidget,
    QMessageBox,
)
from PySide6.QtCore import Qt

from database import crear_tablas

from formulario1 import Formulario1
from formulario2 import Formulario2
from formulario3 import Formulario3
from formulario4 import Formulario4
from formulario5 import Formulario5
from formulario6 import Formulario6
from formulario7 import Formulario7
from formulario8 import Formulario8


class MenuPrincipal(QWidget):

    def __init__(self):

        super().__init__()

        crear_tablas()

        self.setWindowTitle(
            "DEMO - Sistema de Planificación Familiar"
        )

        self.resize(
            1180,
            820
        )

        self.setMinimumSize(
            950,
            650
        )

        self.ventanas = {}

        self.crear_interfaz()
        self.aplicar_estilos()
        self.showMaximized()

    def crear_interfaz(self):

        principal = QVBoxLayout(self)

        principal.setContentsMargins(
            0,
            0,
            0,
            0
        )

        principal.setSpacing(0)


        encabezado = QFrame()
        encabezado.setObjectName(
            "encabezado"
        )

        enc_layout = QVBoxLayout(
            encabezado
        )

        enc_layout.setContentsMargins(
            30,
            24,
            30,
            24
        )

        titulo = QLabel(
            "CENTRO DE SALUD DEMOSTRATIVO"
        )

        titulo.setObjectName(
            "tituloPrincipal"
        )

        titulo.setAlignment(
            Qt.AlignCenter
        )

        sistema = QLabel(
            "SISTEMA DE PLANIFICACIÓN FAMILIAR"
        )

        sistema.setObjectName(
            "tituloSistema"
        )

        sistema.setAlignment(
            Qt.AlignCenter
        )

        subtitulo = QLabel(
            "Menú principal"
        )

        subtitulo.setObjectName(
            "subtitulo"
        )

        subtitulo.setAlignment(
            Qt.AlignCenter
        )

        enc_layout.addWidget(titulo)
        enc_layout.addWidget(sistema)
        enc_layout.addWidget(subtitulo)

        principal.addWidget(
            encabezado
        )


        cuerpo = QWidget()

        cuerpo_layout = QVBoxLayout(
            cuerpo
        )

        cuerpo_layout.setContentsMargins(
            35,
            28,
            35,
            25
        )

        instruccion = QLabel(
            "Seleccione el módulo que desea utilizar"
        )

        instruccion.setObjectName(
            "instruccion"
        )

        instruccion.setAlignment(
            Qt.AlignCenter
        )

        cuerpo_layout.addWidget(
            instruccion
        )

        self.tabs = QTabWidget()

        self.tabs.addTab(
            self.crear_pestana_principales(),
            "Formularios e informes"
        )

        self.tabs.addTab(
            self.crear_pestana_tabuladores(),
            "Tabuladores diarios"
        )

        cuerpo_layout.addWidget(
            self.tabs
        )

        principal.addWidget(
            cuerpo,
            1
        )

        pie = QLabel(
            "DEMO  |  Programa de Planificación Familiar"
        )

        pie.setObjectName(
            "pie"
        )

        pie.setAlignment(
            Qt.AlignCenter
        )

        pie.setMinimumHeight(
            38
        )

        principal.addWidget(
            pie
        )

    def crear_pestana_principales(self):

        pagina = QWidget()

        grid = QGridLayout(
            pagina
        )

        grid.setContentsMargins(
            20,
            22,
            20,
            22
        )

        grid.setHorizontalSpacing(
            18
        )

        grid.setVerticalSpacing(
            18
        )

        elementos = [
            (
                "01",
                "Formulario de captura",
                "Consolidación mensual del programa",
                Formulario1,
            ),
            (
                "02",
                "Informe mensual de anticonceptivos",
                "Entrega y control de ajustes",
                Formulario2,
            ),
            (
                "03",
                "Registro diario de consultas médicas",
                "Consultas de Planificación Familiar",
                Formulario3,
            ),
            (
                "04",
                "Registro diario de entrega",
                "Entrega de anticonceptivos",
                Formulario4,
            ),
            (
                "05",
                "Informe mensual de realizaciones",
                "Realizaciones del programa",
                Formulario5,
            ),
        ]

        for indice, item in enumerate(
            elementos
        ):

            grid.addWidget(
                self.crear_tarjeta(
                    *item
                ),
                indice // 2,
                indice % 2
            )

        return pagina

    def crear_pestana_tabuladores(self):

        pagina = QWidget()

        grid = QGridLayout(
            pagina
        )

        grid.setContentsMargins(
            20,
            22,
            20,
            22
        )

        grid.setHorizontalSpacing(
            18
        )

        grid.setVerticalSpacing(
            18
        )

        elementos = [
            (
                "06",
                "Salud Reproductiva",
                (
                    "Inscripción, subsecuentes, "
                    "morbilidad y fallas"
                ),
                Formulario6,
            ),
            (
                "07",
                "Tabulador N.º 3",
                (
                    "Entregas, usuarias nuevas "
                    "y usuarias activas"
                ),
                Formulario7,
            ),
            (
                "08",
                "Tabulador de Planificación",
                (
                    "Actividades diarias del "
                    "programa de Planificación Familiar"
                ),
                Formulario8,
            ),
        ]

        for indice, item in enumerate(
            elementos
        ):

            grid.addWidget(
                self.crear_tarjeta(
                    *item
                ),
                indice // 2,
                indice % 2
            )

        return pagina

    def crear_tarjeta(
        self,
        numero,
        titulo,
        descripcion,
        clase_formulario
    ):

        tarjeta = QFrame()

        tarjeta.setObjectName(
            "tarjeta"
        )

        layout = QHBoxLayout(
            tarjeta
        )

        layout.setContentsMargins(
            18,
            16,
            18,
            16
        )

        layout.setSpacing(
            16
        )

        numero_label = QLabel(
            numero
        )

        numero_label.setObjectName(
            "numero"
        )

        numero_label.setAlignment(
            Qt.AlignCenter
        )

        numero_label.setFixedSize(
            58,
            58
        )

        textos = QVBoxLayout()

        nombre = QLabel(
            titulo
        )

        nombre.setObjectName(
            "tituloTarjeta"
        )

        nombre.setWordWrap(
            True
        )

        desc = QLabel(
            descripcion
        )

        desc.setObjectName(
            "descripcionTarjeta"
        )

        desc.setWordWrap(
            True
        )

        textos.addWidget(
            nombre
        )

        textos.addWidget(
            desc
        )

        boton = QPushButton(
            "Abrir"
        )

        boton.setObjectName(
            "botonAbrir"
        )

        boton.setFixedSize(
            105,
            44
        )

        boton.clicked.connect(
            lambda checked=False,
            n=numero,
            c=clase_formulario:
            self.abrir_formulario(
                n,
                c
            )
        )

        layout.addWidget(
            numero_label
        )

        layout.addLayout(
            textos,
            1
        )

        layout.addWidget(
            boton
        )

        return tarjeta

    def abrir_formulario(
        self,
        numero,
        clase_formulario
    ):

        try:

            if (
                numero in self.ventanas
                and self.ventanas[
                    numero
                ] is not None
            ):

                ventana = self.ventanas[
                    numero
                ]

                if ventana.isVisible():

                    ventana.raise_()
                    ventana.activateWindow()

                    return

            ventana = clase_formulario()

            self.ventanas[
                numero
            ] = ventana

            ventana.showMaximized()
            ventana.raise_()
            ventana.activateWindow()

        except Exception as error:

            QMessageBox.critical(
                self,
                "Error al abrir formulario",
                (
                    f"No se pudo abrir el módulo {numero}.\n\n"
                    f"{type(error).__name__}: {error}"
                )
            )

    def aplicar_estilos(self):

        self.setStyleSheet("""
            QWidget {
                background-color: #F3F6FA;
                color: #26364A;
                font-family: "Segoe UI";
                font-size: 12px;
            }

            QFrame#encabezado {
                background-color: #17487C;
            }

            QLabel#tituloPrincipal {
                color: white;
                font-size: 20px;
                font-weight: bold;
                background: transparent;
            }

            QLabel#tituloSistema {
                color: white;
                font-size: 24px;
                font-weight: bold;
                background: transparent;
                padding-top: 6px;
            }

            QLabel#subtitulo {
                color: white;
                font-size: 15px;
                background: transparent;
            }

            QLabel#instruccion {
                color: #134A82;
                font-size: 19px;
                font-weight: bold;
                padding-bottom: 8px;
            }

            QTabWidget::pane {
                border: 1px solid #D4DFEA;
                border-radius: 10px;
                background-color: white;
            }

            QTabBar::tab {
                background-color: #E8EEF5;
                color: #31536F;
                padding: 12px 24px;
                margin-right: 3px;
                font-weight: bold;
                border-top-left-radius: 7px;
                border-top-right-radius: 7px;
            }

            QTabBar::tab:selected {
                background-color: #176CB5;
                color: white;
            }

            QFrame#tarjeta {
                background-color: white;
                border: 1px solid #D4DFEA;
                border-radius: 13px;
            }

            QLabel#numero {
                background-color: #E6F1FC;
                color: #0E4B86;
                border-radius: 10px;
                font-size: 18px;
                font-weight: bold;
            }

            QLabel#tituloTarjeta {
                background: transparent;
                color: #123F72;
                font-size: 16px;
                font-weight: bold;
            }

            QLabel#descripcionTarjeta {
                background: transparent;
                color: #58708C;
                font-size: 12px;
            }

            QPushButton#botonAbrir {
                background-color: #176CB5;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
            }

            QPushButton#botonAbrir:hover {
                background-color: #0F568F;
            }

            QLabel#pie {
                background-color: #E8EEF5;
                color: #58708C;
                border-top: 1px solid #D4DFEA;
            }
        """)


if __name__ == "__main__":

    app = QApplication(
        sys.argv
    )

    ventana = MenuPrincipal()

    ventana.show()

    sys.exit(
        app.exec()
    )
