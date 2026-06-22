"""Tests para analisis.datos — generador del experimento A/B simulado."""

import numpy as np
import pandas as pd

from analisis.datos import cargar, generar_experimento, guardar, resumen_grupos


class TestReproducibilidad:
    """La misma semilla debe producir exactamente los mismos resultados."""

    def test_misma_semilla_misma_tasa_control(self):
        df1 = generar_experimento(semilla=42)
        df2 = generar_experimento(semilla=42)
        res1 = resumen_grupos(df1).set_index("grupo")
        res2 = resumen_grupos(df2).set_index("grupo")
        assert res1.loc["control", "tasa"] == res2.loc["control", "tasa"]

    def test_misma_semilla_mismo_dataframe(self):
        df1 = generar_experimento(semilla=7)
        df2 = generar_experimento(semilla=7)
        pd.testing.assert_frame_equal(df1.reset_index(drop=True), df2.reset_index(drop=True))

    def test_semillas_distintas_producen_resultados_distintos(self):
        df1 = generar_experimento(semilla=1)
        df2 = generar_experimento(semilla=999)
        # Es estadisticamente imposible que coincidan bit a bit
        assert not df1["convirtio"].equals(df2["convirtio"])


class TestEstructura:
    """El DataFrame debe tener las columnas y tipos correctos."""

    def test_columnas_esperadas(self):
        df = generar_experimento(n=100)
        assert set(df.columns) == {"id_usuario", "grupo", "convirtio"}

    def test_tipos_columnas(self):
        df = generar_experimento(n=100)
        assert df["id_usuario"].dtype == np.int64 or np.issubdtype(
            df["id_usuario"].dtype, np.integer
        )
        assert df["convirtio"].isin([0, 1]).all()

    def test_ids_unicos_y_consecutivos(self):
        n = 500
        df = generar_experimento(n=n)
        assert df["id_usuario"].nunique() == n
        assert df["id_usuario"].min() == 1
        assert df["id_usuario"].max() == n

    def test_grupos_validos(self):
        df = generar_experimento(n=200)
        assert set(df["grupo"].unique()) == {"control", "tratamiento"}


class TestReparto:
    """El reparto entre grupos debe ser aproximadamente 50/50."""

    def test_reparto_exacto_n_par(self):
        n = 1000
        df = generar_experimento(n=n)
        conteos = df["grupo"].value_counts()
        assert conteos["control"] == n // 2
        assert conteos["tratamiento"] == n - n // 2

    def test_reparto_n_impar(self):
        n = 1001
        df = generar_experimento(n=n)
        conteos = df["grupo"].value_counts()
        assert conteos["control"] + conteos["tratamiento"] == n


class TestTasasConversion:
    """Las tasas de conversión deben respetar p_base y el efecto."""

    def test_tasa_control_aproxima_p_base(self):
        # Con n grande la tasa debe estar muy cerca de p_base
        df = generar_experimento(n=500_000, p_base=0.12, efecto=0.0, semilla=42)
        res = resumen_grupos(df).set_index("grupo")
        tasa_control = res.loc["control", "tasa"]
        assert abs(tasa_control - 0.12) < 0.005

    def test_sin_efecto_tasas_similares(self):
        df = generar_experimento(n=200_000, p_base=0.10, efecto=0.0, semilla=42)
        res = resumen_grupos(df).set_index("grupo")
        dif = abs(res.loc["tratamiento", "tasa"] - res.loc["control", "tasa"])
        assert dif < 0.005

    def test_con_efecto_positivo_tasa_tratamiento_mayor(self):
        df = generar_experimento(n=200_000, p_base=0.10, efecto=0.02, semilla=42)
        res = resumen_grupos(df).set_index("grupo")
        assert res.loc["tratamiento", "tasa"] > res.loc["control", "tasa"]

    def test_efecto_se_refleja_en_magnitud(self):
        df = generar_experimento(n=500_000, p_base=0.10, efecto=0.03, semilla=42)
        res = resumen_grupos(df).set_index("grupo")
        dif = res.loc["tratamiento", "tasa"] - res.loc["control", "tasa"]
        assert abs(dif - 0.03) < 0.005


class TestResumenGrupos:
    """resumen_grupos debe devolver columnas correctas y valores coherentes."""

    def test_columnas_resumen(self):
        df = generar_experimento(n=100)
        res = resumen_grupos(df)
        assert set(res.columns) == {"grupo", "usuarios", "conversiones", "tasa"}

    def test_tasa_es_cociente(self):
        df = generar_experimento(n=1000)
        res = resumen_grupos(df).set_index("grupo")
        for grupo in ["control", "tratamiento"]:
            esperada = res.loc[grupo, "conversiones"] / res.loc[grupo, "usuarios"]
            assert abs(res.loc[grupo, "tasa"] - esperada) < 1e-10

    def test_total_usuarios_igual_n(self):
        n = 800
        df = generar_experimento(n=n)
        res = resumen_grupos(df)
        assert res["usuarios"].sum() == n


class TestGuardarCargar:
    """guardar/cargar deben producir el mismo DataFrame (valores)."""

    def test_guardar_y_cargar_idempotente(self, tmp_path):
        df = generar_experimento(n=200, semilla=42)
        ruta = str(tmp_path / "exp.csv")
        guardar(df, ruta)
        df2 = cargar(ruta)
        pd.testing.assert_frame_equal(
            df.reset_index(drop=True),
            df2.reset_index(drop=True),
        )
