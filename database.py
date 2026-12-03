import sqlite3
import json

from pathlib import Path
from datetime import datetime


CARPETA_DATOS = (
    Path.home() / "Planificacion familiar - Demo portafolio"
)

CARPETA_DATOS.mkdir(
    parents=True,
    exist_ok=True
)

RUTA_DB = CARPETA_DATOS / "planificacion_familiar.db"


def conectar():

    conexion = sqlite3.connect(
        str(RUTA_DB),
        timeout=10
    )

    conexion.row_factory = sqlite3.Row

    conexion.execute(
        "PRAGMA foreign_keys = ON"
    )

    return conexion


def crear_tablas():

    with conectar() as conexion:


        conexion.execute("""
            CREATE TABLE IF NOT EXISTS formulario_captura (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                centro TEXT NOT NULL,

                nombre_centro TEXT,

                periodo TEXT NOT NULL,

                datos TEXT NOT NULL,

                fecha_creacion TEXT NOT NULL,

                fecha_modificacion TEXT,

                UNIQUE(centro, periodo)

            )
        """)


        conexion.execute("""
            CREATE TABLE IF NOT EXISTS informe_mensual_anticonceptivos (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                mes TEXT NOT NULL,

                anio TEXT NOT NULL,

                centro_atencion TEXT NOT NULL,

                responsable TEXT,

                datos TEXT NOT NULL,

                ajustes_diarios TEXT NOT NULL,

                fecha_creacion TEXT NOT NULL,

                fecha_modificacion TEXT,

                UNIQUE(mes, anio, centro_atencion)

            )
        """)


        conexion.execute("""
            CREATE TABLE IF NOT EXISTS registro_consultas_medicas (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                centro_codigo TEXT NOT NULL,
                centro_atencion TEXT NOT NULL,
                mes INTEGER NOT NULL,
                anio INTEGER NOT NULL,

                dia INTEGER NOT NULL,
                afiliacion TEXT NOT NULL,

                ins_oral_baja INTEGER NOT NULL DEFAULT 0,
                ins_oral_alta INTEGER NOT NULL DEFAULT 0,
                ins_orales INTEGER NOT NULL DEFAULT 0,
                ins_diu INTEGER NOT NULL DEFAULT 0,
                ins_iny_mensual INTEGER NOT NULL DEFAULT 0,
                ins_iny_trimestral INTEGER NOT NULL DEFAULT 0,
                ins_esterilizacion INTEGER NOT NULL DEFAULT 0,
                ins_implante INTEGER NOT NULL DEFAULT 0,

                sub_oral_baja INTEGER NOT NULL DEFAULT 0,
                sub_oral_alta INTEGER NOT NULL DEFAULT 0,
                sub_orales INTEGER NOT NULL DEFAULT 0,
                sub_diu INTEGER NOT NULL DEFAULT 0,
                sub_iny_mensual INTEGER NOT NULL DEFAULT 0,
                sub_iny_trimestral INTEGER NOT NULL DEFAULT 0,
                sub_esterilizacion INTEGER NOT NULL DEFAULT 0,
                sub_implante INTEGER NOT NULL DEFAULT 0,

                morb_oral_baja INTEGER NOT NULL DEFAULT 0,
                morb_oral_alta INTEGER NOT NULL DEFAULT 0,
                morb_orales INTEGER NOT NULL DEFAULT 0,
                morb_diu INTEGER NOT NULL DEFAULT 0,
                morb_iny_mensual INTEGER NOT NULL DEFAULT 0,
                morb_iny_trimestral INTEGER NOT NULL DEFAULT 0,
                morb_esterilizacion INTEGER NOT NULL DEFAULT 0,
                morb_implante INTEGER NOT NULL DEFAULT 0,

                falla_oral_baja INTEGER NOT NULL DEFAULT 0,
                falla_oral_alta INTEGER NOT NULL DEFAULT 0,
                falla_orales INTEGER NOT NULL DEFAULT 0,
                falla_diu INTEGER NOT NULL DEFAULT 0,
                falla_iny_mensual INTEGER NOT NULL DEFAULT 0,
                falla_iny_trimestral INTEGER NOT NULL DEFAULT 0,
                falla_esterilizacion INTEGER NOT NULL DEFAULT 0,
                falla_implante INTEGER NOT NULL DEFAULT 0,

                observaciones TEXT,
                responsable TEXT,

                fecha_creacion TEXT NOT NULL,
                fecha_modificacion TEXT
            )
        """)

        conexion.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_consultas_periodo
            ON registro_consultas_medicas
            (centro_codigo, mes, anio)
        """)


        conexion.execute("""
            CREATE TABLE IF NOT EXISTS registro_entrega_anticonceptivos (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                centro_codigo TEXT NOT NULL,
                centro_atencion TEXT NOT NULL,

                dia INTEGER NOT NULL,
                mes INTEGER NOT NULL,
                anio INTEGER NOT NULL,

                afiliacion TEXT NOT NULL,

                primera_entrega_usuaria INTEGER NOT NULL DEFAULT 0,
                primera_entrega_usuario INTEGER NOT NULL DEFAULT 0,

                oral INTEGER NOT NULL DEFAULT 0,
                diu_cobre INTEGER NOT NULL DEFAULT 0,
                condones INTEGER NOT NULL DEFAULT 0,
                iny_mensual INTEGER NOT NULL DEFAULT 0,
                iny_trimestral INTEGER NOT NULL DEFAULT 0,
                implante INTEGER NOT NULL DEFAULT 0,

                responsable TEXT,

                fecha_creacion TEXT NOT NULL,
                fecha_modificacion TEXT
            )
        """)

        conexion.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_entregas_periodo
            ON registro_entrega_anticonceptivos
            (centro_codigo, mes, anio)
        """)


        conexion.execute("""
            CREATE TABLE IF NOT EXISTS informe_mensual_realizaciones (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                centro_codigo TEXT NOT NULL,
                centro_atencion TEXT NOT NULL,

                mes INTEGER NOT NULL,
                anio INTEGER NOT NULL,

                responsable TEXT,

                datos TEXT NOT NULL,

                fecha_creacion TEXT NOT NULL,
                fecha_modificacion TEXT,

                UNIQUE(
                    centro_codigo,
                    mes,
                    anio
                )
            )
        """)


        conexion.execute("""
            CREATE TABLE IF NOT EXISTS tabuladores_diarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tipo TEXT NOT NULL,
                centro_codigo TEXT NOT NULL,
                centro_atencion TEXT NOT NULL,
                mes INTEGER NOT NULL,
                anio INTEGER NOT NULL,
                responsable TEXT,
                datos TEXT NOT NULL,
                fecha_creacion TEXT NOT NULL,
                fecha_modificacion TEXT,
                UNIQUE(tipo, centro_codigo, mes, anio)
            )
        """)

        conexion.commit()


def guardar_captura(
    centro,
    nombre_centro,
    periodo,
    datos
):

    centro = str(centro).strip()

    nombre_centro = str(nombre_centro).strip()

    periodo = str(periodo).strip()

    if not centro:
        raise ValueError(
            "Debe ingresar el código del centro."
        )

    if not periodo:
        raise ValueError(
            "Debe ingresar el período."
        )

    fecha = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    datos_json = json.dumps(
        datos,
        ensure_ascii=False
    )

    with conectar() as conexion:

        cursor = conexion.execute(
            """
            INSERT INTO formulario_captura
            (
                centro,
                nombre_centro,
                periodo,
                datos,
                fecha_creacion
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                centro,
                nombre_centro,
                periodo,
                datos_json,
                fecha
            )
        )

        conexion.commit()

        return cursor.lastrowid


def listar_capturas():

    with conectar() as conexion:

        registros = conexion.execute(
            """
            SELECT
                id,
                centro,
                nombre_centro,
                periodo,
                fecha_creacion,
                fecha_modificacion

            FROM formulario_captura

            ORDER BY id DESC
            """
        ).fetchall()

        return [
            dict(registro)
            for registro in registros
        ]


def obtener_captura(registro_id):

    with conectar() as conexion:

        registro = conexion.execute(
            """
            SELECT *

            FROM formulario_captura

            WHERE id = ?
            """,
            (registro_id,)
        ).fetchone()

        if registro is None:
            return None

        resultado = dict(registro)

        resultado["datos"] = json.loads(
            resultado["datos"]
        )

        return resultado


def buscar_captura(centro, periodo):

    with conectar() as conexion:

        registro = conexion.execute(
            """
            SELECT *

            FROM formulario_captura

            WHERE centro = ?
            AND periodo = ?
            """,
            (
                str(centro).strip(),
                str(periodo).strip()
            )
        ).fetchone()

        if registro is None:
            return None

        resultado = dict(registro)

        resultado["datos"] = json.loads(
            resultado["datos"]
        )

        return resultado


def modificar_captura(
    registro_id,
    centro,
    nombre_centro,
    periodo,
    datos
):

    fecha = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    datos_json = json.dumps(
        datos,
        ensure_ascii=False
    )

    with conectar() as conexion:

        cursor = conexion.execute(
            """
            UPDATE formulario_captura

            SET
                centro = ?,
                nombre_centro = ?,
                periodo = ?,
                datos = ?,
                fecha_modificacion = ?

            WHERE id = ?
            """,
            (
                str(centro).strip(),
                str(nombre_centro).strip(),
                str(periodo).strip(),
                datos_json,
                fecha,
                registro_id
            )
        )

        conexion.commit()

        return cursor.rowcount > 0


def eliminar_captura(registro_id):

    with conectar() as conexion:

        cursor = conexion.execute(
            """
            DELETE FROM formulario_captura

            WHERE id = ?
            """,
            (registro_id,)
        )

        conexion.commit()

        return cursor.rowcount > 0


def guardar_informe_anticonceptivos(
    mes,
    anio,
    centro_atencion,
    responsable,
    datos,
    ajustes_diarios
):

    mes = str(mes).strip()
    anio = str(anio).strip()
    centro_atencion = str(
        centro_atencion
    ).strip()
    responsable = str(
        responsable
    ).strip()

    if not mes:
        raise ValueError(
            "Debe ingresar el mes."
        )

    if not anio:
        raise ValueError(
            "Debe ingresar el año."
        )

    if not centro_atencion:
        raise ValueError(
            "Debe ingresar el centro de atención."
        )

    fecha = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    datos_json = json.dumps(
        datos,
        ensure_ascii=False
    )

    ajustes_json = json.dumps(
        ajustes_diarios,
        ensure_ascii=False
    )

    with conectar() as conexion:

        cursor = conexion.execute(
            """
            INSERT INTO informe_mensual_anticonceptivos
            (
                mes,
                anio,
                centro_atencion,
                responsable,
                datos,
                ajustes_diarios,
                fecha_creacion
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                mes,
                anio,
                centro_atencion,
                responsable,
                datos_json,
                ajustes_json,
                fecha
            )
        )

        conexion.commit()

        return cursor.lastrowid


def listar_informes_anticonceptivos():

    with conectar() as conexion:

        registros = conexion.execute(
            """
            SELECT
                id,
                mes,
                anio,
                centro_atencion,
                responsable,
                fecha_creacion,
                fecha_modificacion

            FROM informe_mensual_anticonceptivos

            ORDER BY id DESC
            """
        ).fetchall()

        return [
            dict(registro)
            for registro in registros
        ]


def obtener_informe_anticonceptivos(
    registro_id
):

    with conectar() as conexion:

        registro = conexion.execute(
            """
            SELECT *

            FROM informe_mensual_anticonceptivos

            WHERE id = ?
            """,
            (registro_id,)
        ).fetchone()

        if registro is None:
            return None

        resultado = dict(registro)

        resultado["datos"] = json.loads(
            resultado["datos"]
        )

        resultado["ajustes_diarios"] = json.loads(
            resultado["ajustes_diarios"]
        )

        return resultado


def buscar_informe_anticonceptivos(
    mes,
    anio,
    centro_atencion
):

    with conectar() as conexion:

        registro = conexion.execute(
            """
            SELECT *

            FROM informe_mensual_anticonceptivos

            WHERE mes = ?
            AND anio = ?
            AND centro_atencion = ?
            """,
            (
                str(mes).strip(),
                str(anio).strip(),
                str(centro_atencion).strip()
            )
        ).fetchone()

        if registro is None:
            return None

        resultado = dict(registro)

        resultado["datos"] = json.loads(
            resultado["datos"]
        )

        resultado["ajustes_diarios"] = json.loads(
            resultado["ajustes_diarios"]
        )

        return resultado


def modificar_informe_anticonceptivos(
    registro_id,
    mes,
    anio,
    centro_atencion,
    responsable,
    datos,
    ajustes_diarios
):

    fecha = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    datos_json = json.dumps(
        datos,
        ensure_ascii=False
    )

    ajustes_json = json.dumps(
        ajustes_diarios,
        ensure_ascii=False
    )

    with conectar() as conexion:

        cursor = conexion.execute(
            """
            UPDATE informe_mensual_anticonceptivos

            SET
                mes = ?,
                anio = ?,
                centro_atencion = ?,
                responsable = ?,
                datos = ?,
                ajustes_diarios = ?,
                fecha_modificacion = ?

            WHERE id = ?
            """,
            (
                str(mes).strip(),
                str(anio).strip(),
                str(centro_atencion).strip(),
                str(responsable).strip(),
                datos_json,
                ajustes_json,
                fecha,
                registro_id
            )
        )

        conexion.commit()

        return cursor.rowcount > 0


def eliminar_informe_anticonceptivos(
    registro_id
):

    with conectar() as conexion:

        cursor = conexion.execute(
            """
            DELETE FROM informe_mensual_anticonceptivos

            WHERE id = ?
            """,
            (registro_id,)
        )

        conexion.commit()

        return cursor.rowcount > 0


def guardar_consultas_periodo(
    centro_codigo,
    centro_atencion,
    mes,
    anio,
    responsable,
    observaciones,
    registros
):

    centro_codigo = str(
        centro_codigo
    ).strip()

    centro_atencion = str(
        centro_atencion
    ).strip()

    mes = int(mes)
    anio = int(anio)

    responsable = str(
        responsable
    ).strip()

    observaciones = str(
        observaciones
    ).strip()

    if not centro_codigo:
        raise ValueError(
            "Debe ingresar el código del centro."
        )

    if not centro_atencion:
        raise ValueError(
            "Debe ingresar el centro de atención."
        )

    fecha = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    with conectar() as conexion:


        conexion.execute(
            """
            DELETE FROM registro_consultas_medicas
            WHERE centro_codigo = ?
            AND mes = ?
            AND anio = ?
            """,
            (
                centro_codigo,
                mes,
                anio
            )
        )

        for registro in registros:

            ins_oral_baja = int(
                registro.get(
                    "ins_oral_baja",
                    0
                )
            )

            ins_oral_alta = int(
                registro.get(
                    "ins_oral_alta",
                    0
                )
            )

            sub_oral_baja = int(
                registro.get(
                    "sub_oral_baja",
                    0
                )
            )

            sub_oral_alta = int(
                registro.get(
                    "sub_oral_alta",
                    0
                )
            )

            morb_oral_baja = int(
                registro.get(
                    "morb_oral_baja",
                    0
                )
            )

            morb_oral_alta = int(
                registro.get(
                    "morb_oral_alta",
                    0
                )
            )

            falla_oral_baja = int(
                registro.get(
                    "falla_oral_baja",
                    0
                )
            )

            falla_oral_alta = int(
                registro.get(
                    "falla_oral_alta",
                    0
                )
            )

            conexion.execute(
                """
                INSERT INTO registro_consultas_medicas
                (
                    centro_codigo,
                    centro_atencion,
                    mes,
                    anio,
                    dia,
                    afiliacion,

                    ins_oral_baja,
                    ins_oral_alta,
                    ins_orales,
                    ins_diu,
                    ins_iny_mensual,
                    ins_iny_trimestral,
                    ins_esterilizacion,
                    ins_implante,

                    sub_oral_baja,
                    sub_oral_alta,
                    sub_orales,
                    sub_diu,
                    sub_iny_mensual,
                    sub_iny_trimestral,
                    sub_esterilizacion,
                    sub_implante,

                    morb_oral_baja,
                    morb_oral_alta,
                    morb_orales,
                    morb_diu,
                    morb_iny_mensual,
                    morb_iny_trimestral,
                    morb_esterilizacion,
                    morb_implante,

                    falla_oral_baja,
                    falla_oral_alta,
                    falla_orales,
                    falla_diu,
                    falla_iny_mensual,
                    falla_iny_trimestral,
                    falla_esterilizacion,
                    falla_implante,

                    observaciones,
                    responsable,
                    fecha_creacion
                )
                VALUES (
                    ?, ?, ?, ?, ?, ?,
                    ?, ?, ?, ?, ?, ?, ?, ?,
                    ?, ?, ?, ?, ?, ?, ?, ?,
                    ?, ?, ?, ?, ?, ?, ?, ?,
                    ?, ?, ?, ?, ?, ?, ?, ?,
                    ?, ?, ?
                )
                """,
                (
                    centro_codigo,
                    centro_atencion,
                    mes,
                    anio,
                    int(registro["dia"]),
                    str(
                        registro["afiliacion"]
                    ).strip(),

                    ins_oral_baja,
                    ins_oral_alta,
                    ins_oral_baja + ins_oral_alta,
                    int(registro.get("ins_diu", 0)),
                    int(registro.get("ins_iny_mensual", 0)),
                    int(registro.get("ins_iny_trimestral", 0)),
                    int(registro.get("ins_esterilizacion", 0)),
                    int(registro.get("ins_implante", 0)),

                    sub_oral_baja,
                    sub_oral_alta,
                    sub_oral_baja + sub_oral_alta,
                    int(registro.get("sub_diu", 0)),
                    int(registro.get("sub_iny_mensual", 0)),
                    int(registro.get("sub_iny_trimestral", 0)),
                    int(registro.get("sub_esterilizacion", 0)),
                    int(registro.get("sub_implante", 0)),

                    morb_oral_baja,
                    morb_oral_alta,
                    morb_oral_baja + morb_oral_alta,
                    int(registro.get("morb_diu", 0)),
                    int(registro.get("morb_iny_mensual", 0)),
                    int(registro.get("morb_iny_trimestral", 0)),
                    int(registro.get("morb_esterilizacion", 0)),
                    int(registro.get("morb_implante", 0)),

                    falla_oral_baja,
                    falla_oral_alta,
                    falla_oral_baja + falla_oral_alta,
                    int(registro.get("falla_diu", 0)),
                    int(registro.get("falla_iny_mensual", 0)),
                    int(registro.get("falla_iny_trimestral", 0)),
                    int(registro.get("falla_esterilizacion", 0)),
                    int(registro.get("falla_implante", 0)),

                    observaciones,
                    responsable,
                    fecha
                )
            )

        conexion.commit()


def obtener_consultas_periodo(
    centro_codigo,
    mes,
    anio
):

    with conectar() as conexion:

        filas = conexion.execute(
            """
            SELECT *
            FROM registro_consultas_medicas
            WHERE centro_codigo = ?
            AND mes = ?
            AND anio = ?
            ORDER BY dia, id
            """,
            (
                str(centro_codigo).strip(),
                int(mes),
                int(anio)
            )
        ).fetchall()

        return [
            dict(fila)
            for fila in filas
        ]


def listar_periodos_consultas():

    with conectar() as conexion:

        filas = conexion.execute(
            """
            SELECT
                centro_codigo,
                centro_atencion,
                mes,
                anio,
                COUNT(*) AS registros,
                MAX(fecha_creacion) AS fecha_creacion
            FROM registro_consultas_medicas
            GROUP BY
                centro_codigo,
                centro_atencion,
                mes,
                anio
            ORDER BY
                anio DESC,
                mes DESC
            """
        ).fetchall()

        return [
            dict(fila)
            for fila in filas
        ]


def eliminar_consultas_periodo(
    centro_codigo,
    mes,
    anio
):

    with conectar() as conexion:

        cursor = conexion.execute(
            """
            DELETE FROM registro_consultas_medicas
            WHERE centro_codigo = ?
            AND mes = ?
            AND anio = ?
            """,
            (
                str(centro_codigo).strip(),
                int(mes),
                int(anio)
            )
        )

        conexion.commit()

        return cursor.rowcount > 0


def obtener_totales_consultas(
    centro_codigo,
    mes,
    anio
):

    columnas = [
        "ins_orales",
        "ins_diu",
        "ins_iny_mensual",
        "ins_iny_trimestral",
        "ins_esterilizacion",
        "ins_implante",

        "sub_orales",
        "sub_diu",
        "sub_iny_mensual",
        "sub_iny_trimestral",
        "sub_esterilizacion",
        "sub_implante",

        "morb_orales",
        "morb_diu",
        "morb_iny_mensual",
        "morb_iny_trimestral",
        "morb_esterilizacion",
        "morb_implante",

        "falla_orales",
        "falla_diu",
        "falla_iny_mensual",
        "falla_iny_trimestral",
        "falla_esterilizacion",
        "falla_implante",
    ]

    expresiones = ", ".join(
        [
            f"COALESCE(SUM({col}), 0) AS {col}"
            for col in columnas
        ]
    )

    with conectar() as conexion:

        fila = conexion.execute(
            f"""
            SELECT {expresiones}
            FROM registro_consultas_medicas
            WHERE centro_codigo = ?
            AND mes = ?
            AND anio = ?
            """,
            (
                str(centro_codigo).strip(),
                int(mes),
                int(anio)
            )
        ).fetchone()

        return dict(fila)


def guardar_entregas_periodo(
    centro_codigo,
    centro_atencion,
    mes,
    anio,
    responsable,
    registros
):

    centro_codigo = str(
        centro_codigo
    ).strip()

    centro_atencion = str(
        centro_atencion
    ).strip()

    mes = int(mes)
    anio = int(anio)

    responsable = str(
        responsable
    ).strip()

    if not centro_codigo:
        raise ValueError(
            "Debe ingresar el código del centro."
        )

    if not centro_atencion:
        raise ValueError(
            "Debe ingresar el centro de atención."
        )

    fecha = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    with conectar() as conexion:


        conexion.execute(
            """
            DELETE FROM registro_entrega_anticonceptivos
            WHERE centro_codigo = ?
            AND mes = ?
            AND anio = ?
            """,
            (
                centro_codigo,
                mes,
                anio
            )
        )

        for registro in registros:

            conexion.execute(
                """
                INSERT INTO registro_entrega_anticonceptivos
                (
                    centro_codigo,
                    centro_atencion,
                    dia,
                    mes,
                    anio,
                    afiliacion,

                    primera_entrega_usuaria,
                    primera_entrega_usuario,

                    oral,
                    diu_cobre,
                    condones,
                    iny_mensual,
                    iny_trimestral,
                    implante,

                    responsable,
                    fecha_creacion
                )
                VALUES (
                    ?, ?, ?, ?, ?, ?,
                    ?, ?,
                    ?, ?, ?, ?, ?, ?,
                    ?, ?
                )
                """,
                (
                    centro_codigo,
                    centro_atencion,
                    int(registro["dia"]),
                    mes,
                    anio,
                    str(
                        registro["afiliacion"]
                    ).strip(),

                    int(
                        registro.get(
                            "primera_entrega_usuaria",
                            0
                        )
                    ),

                    int(
                        registro.get(
                            "primera_entrega_usuario",
                            0
                        )
                    ),

                    int(
                        registro.get(
                            "oral",
                            0
                        )
                    ),

                    int(
                        registro.get(
                            "diu_cobre",
                            0
                        )
                    ),

                    int(
                        registro.get(
                            "condones",
                            0
                        )
                    ),

                    int(
                        registro.get(
                            "iny_mensual",
                            0
                        )
                    ),

                    int(
                        registro.get(
                            "iny_trimestral",
                            0
                        )
                    ),

                    int(
                        registro.get(
                            "implante",
                            0
                        )
                    ),

                    responsable,
                    fecha
                )
            )

        conexion.commit()


def obtener_entregas_periodo(
    centro_codigo,
    mes,
    anio
):

    with conectar() as conexion:

        filas = conexion.execute(
            """
            SELECT *
            FROM registro_entrega_anticonceptivos
            WHERE centro_codigo = ?
            AND mes = ?
            AND anio = ?
            ORDER BY dia, id
            """,
            (
                str(centro_codigo).strip(),
                int(mes),
                int(anio)
            )
        ).fetchall()

        return [
            dict(fila)
            for fila in filas
        ]


def listar_periodos_entregas():

    with conectar() as conexion:

        filas = conexion.execute(
            """
            SELECT
                centro_codigo,
                centro_atencion,
                mes,
                anio,
                COUNT(*) AS registros,
                MAX(fecha_creacion) AS fecha_creacion
            FROM registro_entrega_anticonceptivos
            GROUP BY
                centro_codigo,
                centro_atencion,
                mes,
                anio
            ORDER BY
                anio DESC,
                mes DESC
            """
        ).fetchall()

        return [
            dict(fila)
            for fila in filas
        ]


def eliminar_entregas_periodo(
    centro_codigo,
    mes,
    anio
):

    with conectar() as conexion:

        cursor = conexion.execute(
            """
            DELETE FROM registro_entrega_anticonceptivos
            WHERE centro_codigo = ?
            AND mes = ?
            AND anio = ?
            """,
            (
                str(centro_codigo).strip(),
                int(mes),
                int(anio)
            )
        )

        conexion.commit()

        return cursor.rowcount > 0


def obtener_totales_entregas(
    centro_codigo,
    mes,
    anio
):

    with conectar() as conexion:

        fila = conexion.execute(
            """
            SELECT
                COALESCE(SUM(oral), 0) AS oral,
                COALESCE(SUM(diu_cobre), 0) AS diu_cobre,
                COALESCE(SUM(condones), 0) AS condones,
                COALESCE(SUM(iny_mensual), 0) AS iny_mensual,
                COALESCE(SUM(iny_trimestral), 0) AS iny_trimestral,
                COALESCE(SUM(implante), 0) AS implante,

                COALESCE(SUM(primera_entrega_usuaria), 0)
                    AS primera_entrega_usuaria,

                COALESCE(SUM(primera_entrega_usuario), 0)
                    AS primera_entrega_usuario

            FROM registro_entrega_anticonceptivos
            WHERE centro_codigo = ?
            AND mes = ?
            AND anio = ?
            """,
            (
                str(centro_codigo).strip(),
                int(mes),
                int(anio)
            )
        ).fetchone()

        return dict(fila)


def guardar_informe_realizaciones(
    centro_codigo,
    centro_atencion,
    mes,
    anio,
    responsable,
    datos
):

    centro_codigo = str(
        centro_codigo
    ).strip()

    centro_atencion = str(
        centro_atencion
    ).strip()

    mes = int(mes)
    anio = int(anio)

    responsable = str(
        responsable
    ).strip()

    datos_json = json.dumps(
        datos,
        ensure_ascii=False
    )

    fecha = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    with conectar() as conexion:

        existente = conexion.execute(
            """
            SELECT id
            FROM informe_mensual_realizaciones
            WHERE centro_codigo = ?
            AND mes = ?
            AND anio = ?
            """,
            (
                centro_codigo,
                mes,
                anio
            )
        ).fetchone()

        if existente:

            conexion.execute(
                """
                UPDATE informe_mensual_realizaciones
                SET
                    centro_atencion = ?,
                    responsable = ?,
                    datos = ?,
                    fecha_modificacion = ?
                WHERE id = ?
                """,
                (
                    centro_atencion,
                    responsable,
                    datos_json,
                    fecha,
                    existente["id"]
                )
            )

            registro_id = existente["id"]

        else:

            cursor = conexion.execute(
                """
                INSERT INTO informe_mensual_realizaciones
                (
                    centro_codigo,
                    centro_atencion,
                    mes,
                    anio,
                    responsable,
                    datos,
                    fecha_creacion
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    centro_codigo,
                    centro_atencion,
                    mes,
                    anio,
                    responsable,
                    datos_json,
                    fecha
                )
            )

            registro_id = cursor.lastrowid

        conexion.commit()

        return registro_id


def obtener_informe_realizaciones(
    centro_codigo,
    mes,
    anio
):

    with conectar() as conexion:

        fila = conexion.execute(
            """
            SELECT *
            FROM informe_mensual_realizaciones
            WHERE centro_codigo = ?
            AND mes = ?
            AND anio = ?
            """,
            (
                str(centro_codigo).strip(),
                int(mes),
                int(anio)
            )
        ).fetchone()

        if fila is None:
            return None

        registro = dict(fila)

        registro["datos"] = json.loads(
            registro["datos"]
        )

        return registro


def listar_informes_realizaciones():

    with conectar() as conexion:

        filas = conexion.execute(
            """
            SELECT
                id,
                centro_codigo,
                centro_atencion,
                mes,
                anio,
                responsable,
                fecha_creacion,
                fecha_modificacion
            FROM informe_mensual_realizaciones
            ORDER BY
                anio DESC,
                mes DESC
            """
        ).fetchall()

        return [
            dict(fila)
            for fila in filas
        ]


def eliminar_informe_realizaciones(
    registro_id
):

    with conectar() as conexion:

        cursor = conexion.execute(
            """
            DELETE FROM informe_mensual_realizaciones
            WHERE id = ?
            """,
            (
                int(registro_id),
            )
        )

        conexion.commit()

        return cursor.rowcount > 0


def obtener_primeras_entregas_por_metodo(
    centro_codigo,
    mes,
    anio
):

    """
    Cuenta USUARIOS/USUARIAS de primera entrega por método
    usando el Formulario 4.

    Importante:
    cuenta personas, NO cantidades entregadas.
    """

    with conectar() as conexion:

        filas = conexion.execute(
            """
            SELECT
                primera_entrega_usuaria,
                primera_entrega_usuario,
                oral,
                diu_cobre,
                condones,
                iny_mensual,
                iny_trimestral,
                implante
            FROM registro_entrega_anticonceptivos
            WHERE centro_codigo = ?
            AND mes = ?
            AND anio = ?
            """,
            (
                str(centro_codigo).strip(),
                int(mes),
                int(anio)
            )
        ).fetchall()

    totales = {
        "total_orales": 0,
        "total_diu": 0,
        "total_condones": 0,
        "total_inyectables": 0,
        "total_implante": 0,
        "total_general": 0,
    }

    for fila in filas:

        es_primera = (
            int(
                fila[
                    "primera_entrega_usuaria"
                ] or 0
            )
            or int(
                fila[
                    "primera_entrega_usuario"
                ] or 0
            )
        )

        if not es_primera:
            continue

        metodos = 0

        if int(fila["oral"] or 0) > 0:
            totales["total_orales"] += 1
            metodos += 1

        if int(fila["diu_cobre"] or 0) > 0:
            totales["total_diu"] += 1
            metodos += 1

        if int(fila["condones"] or 0) > 0:
            totales["total_condones"] += 1
            metodos += 1

        if (
            int(fila["iny_mensual"] or 0) > 0
            or int(
                fila[
                    "iny_trimestral"
                ] or 0
            ) > 0
        ):
            totales[
                "total_inyectables"
            ] += 1
            metodos += 1

        if int(fila["implante"] or 0) > 0:
            totales["total_implante"] += 1
            metodos += 1


        if metodos > 0:
            totales["total_general"] += 1

    return totales


def guardar_tabulador(
    tipo,
    centro_codigo,
    centro_atencion,
    mes,
    anio,
    responsable,
    datos
):
    fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    datos_json = json.dumps(datos, ensure_ascii=False)

    with conectar() as conexion:
        existente = conexion.execute(
            """
            SELECT id
            FROM tabuladores_diarios
            WHERE tipo = ?
              AND centro_codigo = ?
              AND mes = ?
              AND anio = ?
            """,
            (
                str(tipo).strip(),
                str(centro_codigo).strip(),
                int(mes),
                int(anio),
            )
        ).fetchone()

        if existente:
            conexion.execute(
                """
                UPDATE tabuladores_diarios
                SET centro_atencion = ?,
                    responsable = ?,
                    datos = ?,
                    fecha_modificacion = ?
                WHERE id = ?
                """,
                (
                    str(centro_atencion).strip(),
                    str(responsable).strip(),
                    datos_json,
                    fecha,
                    existente["id"],
                )
            )
            registro_id = existente["id"]
        else:
            cursor = conexion.execute(
                """
                INSERT INTO tabuladores_diarios
                (
                    tipo,
                    centro_codigo,
                    centro_atencion,
                    mes,
                    anio,
                    responsable,
                    datos,
                    fecha_creacion
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    str(tipo).strip(),
                    str(centro_codigo).strip(),
                    str(centro_atencion).strip(),
                    int(mes),
                    int(anio),
                    str(responsable).strip(),
                    datos_json,
                    fecha,
                )
            )
            registro_id = cursor.lastrowid

        conexion.commit()
        return registro_id


def obtener_tabulador(
    tipo,
    centro_codigo,
    mes,
    anio
):
    with conectar() as conexion:
        fila = conexion.execute(
            """
            SELECT *
            FROM tabuladores_diarios
            WHERE tipo = ?
              AND centro_codigo = ?
              AND mes = ?
              AND anio = ?
            """,
            (
                str(tipo).strip(),
                str(centro_codigo).strip(),
                int(mes),
                int(anio),
            )
        ).fetchone()

        if fila is None:
            return None

        registro = dict(fila)
        registro["datos"] = json.loads(registro["datos"])
        return registro


def listar_tabuladores(tipo):
    with conectar() as conexion:
        filas = conexion.execute(
            """
            SELECT *
            FROM tabuladores_diarios
            WHERE tipo = ?
            ORDER BY anio DESC, mes DESC
            """,
            (str(tipo).strip(),)
        ).fetchall()

        return [dict(fila) for fila in filas]


def eliminar_tabulador(registro_id):
    with conectar() as conexion:
        cursor = conexion.execute(
            """
            DELETE FROM tabuladores_diarios
            WHERE id = ?
            """,
            (int(registro_id),)
        )
        conexion.commit()
        return cursor.rowcount > 0


def obtener_totales_tabulador(
    tipo,
    centro_codigo,
    mes,
    anio
):
    registro = obtener_tabulador(
        tipo,
        centro_codigo,
        mes,
        anio
    )

    if registro is None:
        return None

    totales = {}

    for clave, valores in registro.get("datos", {}).items():
        if isinstance(valores, list):
            totales[clave] = sum(
                int(valor or 0)
                for valor in valores
            )
        else:
            try:
                totales[clave] = int(valores or 0)
            except Exception:
                totales[clave] = 0

    return totales


if __name__ == "__main__":

    crear_tablas()

    print(
        "Base de datos creada correctamente."
    )

    print(
        f"Ubicación: {RUTA_DB}"
    )
