"""Tests para analisis.graficos — verifican que las funciones generan PNGs válidos."""

import os

import pandas as pd
import pytest

from analisis.graficos import (
    grafico_curva_potencia,
    grafico_diferencia_ic,
    grafico_distribucion_diferencia,
    grafico_tasas_por_grupo,
)


@pytest.fixture()
def resumen_pequeño():
    """Resumen mínimo de dos grupos para tests."""
    return pd.DataFrame(
        {
            "grupo": ["control", "tratamiento"],
            "usuarios": [100, 100],
            "conversiones": [12, 14],
            "tasa": [0.12, 0.14],
        }
    )


@pytest.fixture()
def df_pequeño():
    """DataFrame mínimo de experimento para tests."""
    from analisis.datos import generar_experimento

    return generar_experimento(n=500, p_base=0.12, efecto=0.02, semilla=7)


class TestGraficoTasPorGrupo:
    """grafico_tasas_por_grupo debe crear un PNG en la ruta indicada."""

    def test_crea_png(self, resumen_pequeño, tmp_path):
        ruta = str(tmp_path / "tasas.png")
        grafico_tasas_por_grupo(
            resumen_pequeño,
            ic_control=(0.10, 0.14),
            ic_tratamiento=(0.12, 0.16),
            ruta=ruta,
        )
        assert os.path.exists(ruta)
        assert os.path.getsize(ruta) > 0

    def test_png_supera_tamaño_minimo(self, resumen_pequeño, tmp_path):
        ruta = str(tmp_path / "tasas2.png")
        grafico_tasas_por_grupo(
            resumen_pequeño,
            ic_control=(0.10, 0.14),
            ic_tratamiento=(0.12, 0.16),
            ruta=ruta,
        )
        assert os.path.getsize(ruta) > 5000  # al menos 5 KB


class TestGraficoDiferenciaIc:
    """grafico_diferencia_ic debe crear un PNG en la ruta indicada."""

    def test_crea_png(self, tmp_path):
        ruta = str(tmp_path / "diferencia.png")
        grafico_diferencia_ic(dif=0.02, ic_inf=-0.005, ic_sup=0.045, ruta=ruta)
        assert os.path.exists(ruta)
        assert os.path.getsize(ruta) > 0

    def test_crea_png_ic_que_cruza_cero(self, tmp_path):
        ruta = str(tmp_path / "diferencia_ns.png")
        grafico_diferencia_ic(dif=0.001, ic_inf=-0.010, ic_sup=0.012, ruta=ruta)
        assert os.path.exists(ruta)


class TestGraficoCurvaPotencia:
    """grafico_curva_potencia debe crear un PNG en la ruta indicada."""

    def test_crea_png(self, tmp_path):
        ruta = str(tmp_path / "potencia.png")
        ns = list(range(1000, 20001, 2000))
        grafico_curva_potencia(p_base=0.12, efecto_min=0.01, ns=ns, ruta=ruta)
        assert os.path.exists(ruta)
        assert os.path.getsize(ruta) > 0


class TestGraficoDistribucionDiferencia:
    """grafico_distribucion_diferencia debe crear un PNG en la ruta indicada."""

    def test_crea_png(self, df_pequeño, tmp_path):
        ruta = str(tmp_path / "bootstrap.png")
        grafico_distribucion_diferencia(df_pequeño, ruta=ruta, n_remuestreos=200, semilla=42)
        assert os.path.exists(ruta)
        assert os.path.getsize(ruta) > 0
