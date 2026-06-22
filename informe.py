"""Informe ejecutable del experimento A/B de conversion.

Genera los datos, ejecuta el analisis estadistico completo, produce los
cuatro graficos en docs/img/ e imprime un resumen de resultados en espanol.
"""

import io
import os
import sys

# Forzar UTF-8 en stdout para que los acentos funcionen en Windows
if hasattr(sys.stdout, "buffer"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

from analisis.datos import generar_experimento, guardar, resumen_grupos
from analisis.experimento import (
    intervalo_confianza_diferencia,
    poder_observado,
    prueba_z_proporciones,
    tamano_muestra,
)
from analisis.graficos import (
    grafico_curva_potencia,
    grafico_diferencia_ic,
    grafico_distribucion_diferencia,
    grafico_tasas_por_grupo,
)

# Parámetros del experimento
P_BASE = 0.12
EFECTO = 0.0          # caso sin diferencia real
EFECTO_MIN_MDE = 0.01  # mínimo efecto detectable para el cálculo de tamaño de muestra
SEMILLA = 42
DIR_IMG = "docs/img"


def _ic_tasa(conversiones: int, n: int, conf: float = 0.95) -> tuple[float, float]:
    """Intervalo de confianza de Wald para una proporción."""
    from scipy.stats import norm

    p = conversiones / n
    z = norm.ppf(1 - (1 - conf) / 2)
    error = z * (p * (1 - p) / n) ** 0.5
    return (p - error, p + error)


def main() -> None:
    """Ejecuta el análisis completo y muestra el resumen de resultados."""
    os.makedirs(DIR_IMG, exist_ok=True)
    os.makedirs("datos", exist_ok=True)

    # 1. Generar y guardar el experimento
    df = generar_experimento(p_base=P_BASE, efecto=EFECTO, semilla=SEMILLA)
    guardar(df, "datos/experimento.csv")

    # 2. Resumen por grupo
    resumen = resumen_grupos(df)
    res = resumen.set_index("grupo")

    n_ctrl = int(res.loc["control", "usuarios"])
    conv_ctrl = int(res.loc["control", "conversiones"])
    tasa_ctrl = float(res.loc["control", "tasa"])

    n_trt = int(res.loc["tratamiento", "usuarios"])
    conv_trt = int(res.loc["tratamiento", "conversiones"])
    tasa_trt = float(res.loc["tratamiento", "tasa"])

    # 3. Prueba estadística
    z, p_valor = prueba_z_proporciones(conv_ctrl, n_ctrl, conv_trt, n_trt)
    ic_inf, ic_sup = intervalo_confianza_diferencia(conv_ctrl, n_ctrl, conv_trt, n_trt)
    diferencia = tasa_trt - tasa_ctrl

    # 4. IC de cada tasa
    ic_ctrl = _ic_tasa(conv_ctrl, n_ctrl)
    ic_trt = _ic_tasa(conv_trt, n_trt)

    # 5. Potencia observada y tamaño de muestra recomendado
    p_b = tasa_trt if tasa_trt != tasa_ctrl else P_BASE + EFECTO_MIN_MDE
    potencia = poder_observado(tasa_ctrl, p_b, n_ctrl)
    n_recomendado = tamano_muestra(P_BASE, EFECTO_MIN_MDE)

    # 6. Gráficos
    grafico_tasas_por_grupo(
        resumen,
        ic_ctrl,
        ic_trt,
        ruta=f"{DIR_IMG}/tasas_por_grupo.png",
    )
    grafico_diferencia_ic(
        diferencia,
        ic_inf,
        ic_sup,
        ruta=f"{DIR_IMG}/diferencia_ic.png",
    )
    ns = list(range(1000, 200001, 2000))
    grafico_curva_potencia(
        P_BASE,
        EFECTO_MIN_MDE,
        ns,
        ruta=f"{DIR_IMG}/curva_potencia.png",
    )
    grafico_distribucion_diferencia(
        df,
        ruta=f"{DIR_IMG}/distribucion_bootstrap.png",
    )

    # 7. Imprimir resumen
    separador = "=" * 60
    print(separador)
    print("RESULTADOS DEL EXPERIMENTO A/B - ANALISIS DE CONVERSION")
    print(separador)
    print()
    print("DATOS POR GRUPO")
    linea_ctrl = (
        f"  Control     : {n_ctrl:>8,} usuarios"
        f" | {conv_ctrl:>6,} conversiones | tasa = {tasa_ctrl:.4f} ({tasa_ctrl * 100:.2f}%)"
    )
    linea_trt = (
        f"  Tratamiento : {n_trt:>8,} usuarios"
        f" | {conv_trt:>6,} conversiones | tasa = {tasa_trt:.4f} ({tasa_trt * 100:.2f}%)"
    )
    print(linea_ctrl)
    print(linea_trt)
    print()
    print("DIFERENCIA DE TASAS (tratamiento - control)")
    print(f"  Diferencia observada : {diferencia:+.5f}  ({diferencia*100:+.3f} pp)")
    print(f"  IC 95%               : [{ic_inf:+.5f},  {ic_sup:+.5f}]")
    print()
    print("PRUEBA Z DE DOS PROPORCIONES (dos colas)")
    print(f"  Estadístico z : {z:.4f}")
    print(f"  p-valor       : {p_valor:.4f}")
    print()
    print("IC 95% DE CADA TASA (Wald)")
    print(f"  Control     : [{ic_ctrl[0]:.4f},  {ic_ctrl[1]:.4f}]")
    print(f"  Tratamiento : [{ic_trt[0]:.4f},  {ic_trt[1]:.4f}]")
    print()
    print("POTENCIA Y DISEÑO")
    print(f"  Potencia observada con el efecto real  : {potencia:.4f} ({potencia*100:.1f}%)")
    print("  Tamaño de muestra recomendado por grupo")
    print(f"  (para detectar MDE = {EFECTO_MIN_MDE*100:.0f} pp con poder 80%): {n_recomendado:,}")
    print()
    print("GRÁFICOS GENERADOS")
    for nombre in [
        "tasas_por_grupo.png",
        "diferencia_ic.png",
        "curva_potencia.png",
        "distribucion_bootstrap.png",
    ]:
        ruta = f"{DIR_IMG}/{nombre}"
        tam = os.path.getsize(ruta) // 1024
        print(f"  {ruta}  ({tam} KB)")
    print()
    print(separador)
    print("RECOMENDACIÓN")
    print(separador)
    alfa = 0.05
    relevancia_practica = abs(diferencia) >= EFECTO_MIN_MDE
    if p_valor < alfa and relevancia_practica:
        mde_pp = EFECTO_MIN_MDE * 100
        print(
            "  Se recomienda lanzar la nueva página: la diferencia es estadísticamente"
            f"\n  significativa (p = {p_valor:.4f} < 0.05) y de magnitud práctica relevante"
            f"\n  (|diferencia| = {abs(diferencia) * 100:.3f} pp >= MDE = {mde_pp:.0f} pp)."
        )
    else:
        print(
            "  No hay evidencia para lanzar la nueva página."
        )
        if p_valor >= alfa:
            print(
                f"  El p-valor ({p_valor:.4f}) no supera"
                f" el umbral de significancia (alfa = {alfa})."
            )
        if not relevancia_practica:
            print(
                f"  La diferencia observada ({abs(diferencia)*100:.3f} pp) está por debajo del"
                f"\n  mínimo efecto detectable definido ({EFECTO_MIN_MDE*100:.0f} pp)."
            )
    print(separador)


if __name__ == "__main__":
    main()
