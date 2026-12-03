
from tabulador_base import TabuladorDiarioBase


class Formulario7(TabuladorDiarioBase):

    TIPO = "tabulador_n3"

    TITULO = "TABULADOR N.º 3"

    SUBTITULO = "B - Actividades realizadas"

    SECCIONES = [
        (
            "Entregado",
            [
                (
                    "ent_depoprovera",
                    "Inyectable Depoprovera"
                ),
                (
                    "ent_norigynon",
                    "Norigynon"
                ),
                (
                    "ent_condones",
                    "Condones"
                ),
                (
                    "ent_implante",
                    "Implante"
                ),
            ]
        ),
        (
            "Usuarias Nuevas en P.F.",
            [
                ("nuevas_orales", "Orales"),
                ("nuevas_diu", "DIU"),
                ("nuevas_implante", "Implante"),
                (
                    "nuevas_iny_mensual",
                    "Inyectable Mensual"
                ),
                (
                    "nuevas_iny_trimestral",
                    "Inyectable Trimestral"
                ),
                (
                    "nuevas_condones",
                    "Condones"
                ),
            ]
        ),
        (
            "Usuarias Activas",
            [
                (
                    "activas_orales",
                    "Anovulatorios Orales"
                ),
                ("activas_diu", "DIU"),
                ("activas_implante", "Implante"),
                (
                    "activas_iny_mensual",
                    "Inyectables Mensuales"
                ),
                (
                    "activas_iny_trimestral",
                    "Inyectables Trimestrales"
                ),
                (
                    "activas_condones",
                    "Condones"
                ),
            ]
        ),
        (
            "Salud Reproductiva",
            [
                ("sr_charlas", "Charlas"),
                (
                    "sr_entrevistas",
                    "Entrevistas"
                ),
            ]
        ),
    ]
