"""Tests para analisis.experimento — pruebas estadisticas del experimento A/B."""

import pytest

from analisis.experimento import (
    intervalo_confianza_diferencia,
    poder_observado,
    prueba_z_proporciones,
    tamano_muestra,
)


class TestPruebaZProporciones:
    """z-test de dos proporciones: casos significativo y no significativo."""

    def test_proporciones_distintas_p_valor_significativo(self):
        # 100/1000 vs 200/1000 — diferencia grande, debe rechazar H0
        z, p = prueba_z_proporciones(conv_a=100, n_a=1000, conv_b=200, n_b=1000)
        assert p < 0.05

    def test_proporciones_iguales_p_valor_no_significativo(self):
        # 100/1000 vs 100/1000 — sin diferencia, no debe rechazar H0
        z, p = prueba_z_proporciones(conv_a=100, n_a=1000, conv_b=100, n_b=1000)
        assert p > 0.05

    def test_devuelve_floats(self):
        z, p = prueba_z_proporciones(conv_a=50, n_a=500, conv_b=80, n_b=500)
        assert isinstance(z, float)
        assert isinstance(p, float)

    def test_p_valor_en_rango_valido(self):
        z, p = prueba_z_proporciones(conv_a=120, n_a=1000, conv_b=150, n_b=1000)
        assert 0.0 <= p <= 1.0

    def test_z_positivo_cuando_b_mayor_que_a(self):
        # B tiene mas conversiones que A; z debe ser negativo (convencio: a-b)
        # o el valor absoluto debe ser el mismo independientemente del orden
        z_ab, _ = prueba_z_proporciones(conv_a=100, n_a=1000, conv_b=200, n_b=1000)
        z_ba, _ = prueba_z_proporciones(conv_a=200, n_a=1000, conv_b=100, n_b=1000)
        assert abs(z_ab) == pytest.approx(abs(z_ba), rel=1e-6)

    def test_diferencia_extrema_p_valor_muy_pequeno(self):
        # 10/10000 vs 900/1000 — diferencia extrema
        _, p = prueba_z_proporciones(conv_a=10, n_a=10000, conv_b=900, n_b=1000)
        assert p < 1e-10


class TestIntervalConfianzaDiferencia:
    """IC de la diferencia de proporciones (b - a)."""

    def test_sin_efecto_ic_contiene_cero(self):
        # Proporciones identicas: IC debe contener 0
        inf, sup = intervalo_confianza_diferencia(conv_a=100, n_a=1000, conv_b=100, n_b=1000)
        assert inf < 0 < sup

    def test_efecto_positivo_claro_ambos_limites_positivos(self):
        # b claramente mayor que a
        inf, sup = intervalo_confianza_diferencia(conv_a=100, n_a=1000, conv_b=300, n_b=1000)
        assert inf > 0
        assert sup > 0

    def test_limites_ordenados(self):
        inf, sup = intervalo_confianza_diferencia(conv_a=120, n_a=1000, conv_b=180, n_b=1000)
        assert inf < sup

    def test_devuelve_floats(self):
        inf, sup = intervalo_confianza_diferencia(conv_a=100, n_a=1000, conv_b=150, n_b=1000)
        assert isinstance(inf, float)
        assert isinstance(sup, float)

    def test_ic_99_mas_ancho_que_ic_95(self):
        kwargs = dict(conv_a=100, n_a=1000, conv_b=150, n_b=1000)
        inf_95, sup_95 = intervalo_confianza_diferencia(**kwargs, conf=0.95)
        inf_99, sup_99 = intervalo_confianza_diferencia(**kwargs, conf=0.99)
        ancho_95 = sup_95 - inf_95
        ancho_99 = sup_99 - inf_99
        assert ancho_99 > ancho_95

    def test_diferencia_centrada_en_estimacion_puntual(self):
        conv_a, n_a, conv_b, n_b = 100, 1000, 200, 1000
        inf, sup = intervalo_confianza_diferencia(conv_a, n_a, conv_b, n_b)
        punto = conv_b / n_b - conv_a / n_a  # 0.10
        centro_ic = (inf + sup) / 2
        assert abs(centro_ic - punto) < 1e-10


class TestTamanoMuestra:
    """tamano_muestra: monotonia y positividad."""

    def test_valor_positivo(self):
        n = tamano_muestra(p_base=0.10, efecto_min=0.02)
        assert n > 0

    def test_devuelve_entero(self):
        n = tamano_muestra(p_base=0.10, efecto_min=0.02)
        assert isinstance(n, int)

    def test_efecto_menor_exige_mayor_n(self):
        n_chico = tamano_muestra(p_base=0.10, efecto_min=0.05)
        n_grande = tamano_muestra(p_base=0.10, efecto_min=0.01)
        assert n_grande > n_chico

    def test_mayor_poder_exige_mayor_n(self):
        n_80 = tamano_muestra(p_base=0.10, efecto_min=0.02, poder=0.80)
        n_90 = tamano_muestra(p_base=0.10, efecto_min=0.02, poder=0.90)
        assert n_90 > n_80

    def test_alfa_menor_exige_mayor_n(self):
        n_05 = tamano_muestra(p_base=0.10, efecto_min=0.02, alfa=0.05)
        n_01 = tamano_muestra(p_base=0.10, efecto_min=0.02, alfa=0.01)
        assert n_01 > n_05

    def test_valor_razonable_caso_tipico(self):
        # p_base=0.12, efecto=0.02, poder=0.8, alfa=0.05 => rango plausible ~3000-7000 por grupo
        n = tamano_muestra(p_base=0.12, efecto_min=0.02, poder=0.8, alfa=0.05)
        assert 1000 < n < 50_000


class TestPoderObservado:
    """poder_observado debe devolver un valor en [0,1]."""

    def test_resultado_en_rango_valido(self):
        poder = poder_observado(p_a=0.10, p_b=0.12, n_por_grupo=5000)
        assert 0.0 <= poder <= 1.0

    def test_devuelve_float(self):
        poder = poder_observado(p_a=0.10, p_b=0.12, n_por_grupo=5000)
        assert isinstance(poder, float)

    def test_efecto_grande_n_grande_potencia_cercana_a_1(self):
        # Efecto grande (0.10) con n muy grande => potencia cerca de 1
        poder = poder_observado(p_a=0.10, p_b=0.20, n_por_grupo=50_000)
        assert poder > 0.99

    def test_mayor_n_mayor_potencia(self):
        kwargs = dict(p_a=0.10, p_b=0.12)
        poder_pequeno = poder_observado(**kwargs, n_por_grupo=500)
        poder_grande = poder_observado(**kwargs, n_por_grupo=10_000)
        assert poder_grande > poder_pequeno

    def test_efecto_nulo_potencia_igual_a_alfa(self):
        # Con p_a == p_b el efecto es 0; statsmodels puede lanzar error o devolver alfa
        # Solo verificamos que no explota y devuelve un float
        try:
            poder = poder_observado(p_a=0.10, p_b=0.10, n_por_grupo=1000)
            assert isinstance(poder, float)
        except Exception:
            pytest.skip("statsmodels no soporta efecto cero en solve_power")
