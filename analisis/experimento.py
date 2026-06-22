"""Funciones estadisticas para el analisis del experimento A/B."""

import numpy as np
from scipy.stats import norm
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize, proportions_ztest


def prueba_z_proporciones(conv_a, n_a, conv_b, n_b):
    """z-test de dos proporciones (dos colas). Devuelve (z, p_valor).

    Compara la proporcion del grupo A (control) con la del grupo B (tratamiento).
    """
    z, p = proportions_ztest([conv_a, conv_b], [n_a, n_b])
    return float(z), float(p)


def intervalo_confianza_diferencia(conv_a, n_a, conv_b, n_b, conf=0.95):
    """IC de la diferencia de proporciones (b - a). Devuelve (inf, sup).

    Calcula el intervalo de confianza de la diferencia usando la aproximacion normal.
    Un IC que no contiene el 0 indica diferencia estadisticamente significativa.
    """
    pa, pb = conv_a / n_a, conv_b / n_b
    dif = pb - pa
    ee = np.sqrt(pa * (1 - pa) / n_a + pb * (1 - pb) / n_b)
    z = norm.ppf(1 - (1 - conf) / 2)
    return float(dif - z * ee), float(dif + z * ee)


def tamano_muestra(p_base, efecto_min, poder=0.8, alfa=0.05) -> int:
    """Tamano por grupo para detectar efecto_min en proporciones.

    Calcula el numero minimo de observaciones por grupo necesario para
    detectar una diferencia de al menos efecto_min con el poder y alfa dados.
    """
    h = proportion_effectsize(p_base + efecto_min, p_base)
    n = NormalIndPower().solve_power(effect_size=abs(h), power=poder, alpha=alfa, ratio=1.0)
    return int(np.ceil(n))


def poder_observado(p_a, p_b, n_por_grupo, alfa=0.05) -> float:
    """Potencia para el efecto observado con el n por grupo dado.

    Estima la probabilidad de detectar la diferencia entre p_a y p_b
    con el tamano de muestra dado.
    """
    h = proportion_effectsize(p_b, p_a)
    return float(
        NormalIndPower().solve_power(
            effect_size=abs(h), nobs1=n_por_grupo, alpha=alfa, ratio=1.0
        )
    )
