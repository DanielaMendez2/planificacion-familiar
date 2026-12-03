
from tabulador_base import TabuladorDiarioBase


class Formulario6(TabuladorDiarioBase):

    TIPO = "salud_reproductiva"

    TITULO = (
        "TABULADOR DIARIO DEL PROGRAMA "
        "DE SALUD REPRODUCTIVA"
    )

    SUBTITULO = "A - Actividades realizadas"

    SECCIONES = [
        (
            "Consulta por Inscripción",
            [
                ("ins_orales", "Orales"),
                ("ins_diu", "DIU"),
                ("ins_implante", "Implante"),
                (
                    "ins_iny_mensual",
                    "Inyectable Mensual"
                ),
                (
                    "ins_iny_trimestral",
                    "Inyectable Trimestral"
                ),
            ]
        ),
        (
            "Consulta Subsecuente",
            [
                ("sub_orales", "Orales"),
                ("sub_diu", "DIU"),
                ("sub_implante", "Implante"),
                (
                    "sub_iny_mensual",
                    "Inyectable Mensual"
                ),
                (
                    "sub_iny_trimestral",
                    "Inyectable Trimestral"
                ),
                (
                    "sub_eq",
                    "Esterilización Quirúrgica (E.Q.)"
                ),
            ]
        ),
        (
            "Consulta por Morbilidad",
            [
                ("morb_orales", "Orales"),
                ("morb_diu", "DIU"),
                ("morb_implante", "Implante"),
                (
                    "morb_iny_mensual",
                    "Inyectable Mensual"
                ),
                (
                    "morb_iny_trimestral",
                    "Inyectable Trimestral"
                ),
            ]
        ),
        (
            "Consulta por Falla",
            [
                ("falla_orales", "Orales"),
                ("falla_diu", "DIU"),
                ("falla_implante", "Implante"),
                (
                    "falla_iny_mensual",
                    "Inyectable Mensual"
                ),
                (
                    "falla_iny_trimestral",
                    "Inyectable Trimestral"
                ),
            ]
        ),
        (
            "Entregado",
            [
                (
                    "ent_levonorgestrel",
                    "Levonorgestrel"
                ),
                (
                    "ent_diu_cobre_380a",
                    "T. de Cobre 380A"
                ),
            ]
        ),
    ]
