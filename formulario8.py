
from tabulador_base import TabuladorDiarioBase


class Formulario8(TabuladorDiarioBase):

    TIPO = "planificacion_enfermeria"

    TITULO = (
        "TABULADOR DIARIO DE ACTIVIDADES DEL "
        "PROGRAMA DE PLANIFICACIÓN FAMILIAR"
    )

    SUBTITULO = "Jefatura de Enfermería"

    SECCIONES = [
        (
            "Actividades realizadas",
            [
                (
                    "entrevista_pre",
                    "Entrevista Pre. Consulta"
                ),
                (
                    "entrevista_pos",
                    "Entrevista Pos. Consulta"
                ),
                (
                    "entrevista_preconcepcional",
                    "Entrevista Preconcepcional"
                ),
                (
                    "entrevista_climaterio",
                    "Entrevista Climaterio"
                ),
                (
                    "entrevista_postparto",
                    "Entrevista Postparto"
                ),
                (
                    "alto_riesgo_reproductivo",
                    "Alto Riesgo Reproductivo"
                ),
                (
                    "preparar_pacientes",
                    "Preparar Pacientes"
                ),
                (
                    "llenado_expediente_pf",
                    "Llenado de Expediente P.F."
                ),
                (
                    "aplicar_inyectables",
                    "Aplicar Inyectables"
                ),
                (
                    "entrega_orales",
                    "Entrega de Anticonceptivos Orales"
                ),
                (
                    "entrega_diu",
                    "Entrega de DIU"
                ),
                (
                    "entrega_implante",
                    "Entrega de Implante"
                ),
                (
                    "entrega_condones",
                    "Entrega de Condones"
                ),
                (
                    "colaborador_clinica",
                    "Colaborador Clínica"
                ),
                (
                    "pedido_farmacia",
                    "Pedido a Farmacia"
                ),
                (
                    "pedido_bodega",
                    "Pedido a Bodega"
                ),
                (
                    "charlas_programadas",
                    "Charlas Programadas"
                ),
                (
                    "charlas_impartidas",
                    "Charlas Impartidas"
                ),
            ]
        ),
    ]
