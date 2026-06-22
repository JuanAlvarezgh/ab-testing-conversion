"""Funciones de visualización para el experimento A/B.

Cada función recibe datos ya calculados y guarda un PNG en docs/img/.
"""

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

matplotlib.use("Agg")


def grafico_tasas_por_grupo(
    resumen: pd.DataFrame,
    ic_control: tuple[float, float],
    ic_tratamiento: tuple[float, float],
    ruta: str,
) -> None:
    """Barras de tasa de conversión por grupo con barras de error del IC 95%.

    Args:
        resumen: DataFrame con columnas grupo, usuarios, conversiones, tasa.
        ic_control: (inferior, superior) del IC 95% de la tasa control.
        ic_tratamiento: (inferior, superior) del IC 95% de la tasa tratamiento.
        ruta: ruta de salida del PNG.
    """
    res = resumen.set_index("grupo")
    grupos = ["control", "tratamiento"]
    tasas = [res.loc[g, "tasa"] for g in grupos]

    errores_inf = [
        tasas[0] - ic_control[0],
        tasas[1] - ic_tratamiento[0],
    ]
    errores_sup = [
        ic_control[1] - tasas[0],
        ic_tratamiento[1] - tasas[1],
    ]

    fig, eje = plt.subplots(figsize=(7, 5))
    barras = eje.bar(
        grupos,
        tasas,
        color=["#4878CF", "#6ACC65"],
        width=0.5,
        yerr=[errores_inf, errores_sup],
        capsize=6,
        ecolor="black",
        error_kw={"linewidth": 1.5},
    )
    eje.set_title("Tasa de conversión por grupo", fontsize=14, pad=12)
    eje.set_xlabel("Grupo", fontsize=12)
    eje.set_ylabel("Tasa de conversión", fontsize=12)
    eje.set_ylim(0, max(tasas) * 1.4)
    for barra, tasa in zip(barras, tasas, strict=False):
        eje.text(
            barra.get_x() + barra.get_width() / 2,
            tasa + 0.002,
            f"{tasa:.4f}",
            ha="center",
            va="bottom",
            fontsize=11,
        )
    eje.text(
        0.98,
        0.97,
        "Barras de error: IC 95%",
        transform=eje.transAxes,
        ha="right",
        va="top",
        fontsize=9,
        color="gray",
    )
    plt.tight_layout()
    plt.savefig(ruta, dpi=120, bbox_inches="tight")
    plt.close(fig)


def grafico_diferencia_ic(
    dif: float,
    ic_inf: float,
    ic_sup: float,
    ruta: str,
) -> None:
    """Punto de la diferencia de tasas con IC 95% horizontal y línea en 0.

    Anota si el IC cruza el cero (sin diferencia significativa) o no.

    Args:
        dif: diferencia observada (tratamiento - control).
        ic_inf: límite inferior del IC 95%.
        ic_sup: límite superior del IC 95%.
        ruta: ruta de salida del PNG.
    """
    fig, eje = plt.subplots(figsize=(8, 4))

    eje.plot(dif, 0, "o", color="#D65F5F", markersize=10, zorder=5, label="Diferencia observada")
    eje.plot([ic_inf, ic_sup], [0, 0], "-", color="#D65F5F", linewidth=2.5, label="IC 95%")
    eje.plot([ic_inf, ic_inf], [-0.15, 0.15], "-", color="#D65F5F", linewidth=2)
    eje.plot([ic_sup, ic_sup], [-0.15, 0.15], "-", color="#D65F5F", linewidth=2)

    eje.axvline(x=0, color="black", linewidth=1.5, linestyle="--", label="Cero (sin diferencia)")

    if ic_inf <= 0 <= ic_sup:
        nota = "El IC cruza el 0: diferencia no significativa"
    else:
        nota = "El IC no cruza el 0: diferencia significativa"
    eje.text(
        0.5,
        0.88,
        nota,
        transform=eje.transAxes,
        ha="center",
        va="top",
        fontsize=10,
        color="gray",
        style="italic",
    )

    eje.annotate(
        f"Diferencia = {dif:+.5f}",
        xy=(dif, 0),
        xytext=(dif, 0.3),
        ha="center",
        fontsize=10,
        arrowprops={"arrowstyle": "->", "color": "#555555"},
    )

    eje.set_title(
        "Diferencia de conversión e intervalo de confianza 95%", fontsize=13, pad=12
    )
    eje.set_xlabel("Diferencia de tasas (tratamiento − control)", fontsize=11)
    eje.set_yticks([])
    eje.set_ylim(-0.6, 0.7)
    eje.legend(fontsize=9, loc="lower right")
    plt.tight_layout()
    plt.savefig(ruta, dpi=120, bbox_inches="tight")
    plt.close(fig)


def grafico_curva_potencia(
    p_base: float,
    efecto_min: float,
    ns: list[int],
    ruta: str,
) -> None:
    """Potencia estadística vs. tamaño de muestra por grupo.

    Calcula la potencia con poder_observado para cada n en ns y dibuja una
    línea horizontal en 0.8 (potencia objetivo habitual).

    Args:
        p_base: tasa de conversión base del grupo control.
        efecto_min: mínimo efecto detectable (diferencia de proporciones).
        ns: lista de tamaños de muestra por grupo a evaluar.
        ruta: ruta de salida del PNG.
    """
    from analisis.experimento import poder_observado

    potencias = [poder_observado(p_base, p_base + efecto_min, n) for n in ns]

    fig, eje = plt.subplots(figsize=(8, 5))
    eje.plot(ns, potencias, color="#4878CF", linewidth=2, marker="o", markersize=4)
    eje.axhline(y=0.8, color="red", linewidth=1.5, linestyle="--", label="Potencia objetivo 80%")
    eje.set_title("Curva de potencia estadística", fontsize=14, pad=12)
    eje.set_xlabel("Tamaño de muestra por grupo", fontsize=12)
    eje.set_ylabel("Potencia estadística", fontsize=12)
    eje.set_ylim(0, 1.05)
    eje.legend(fontsize=10)
    eje.grid(axis="y", linestyle=":", alpha=0.6)
    plt.tight_layout()
    plt.savefig(ruta, dpi=120, bbox_inches="tight")
    plt.close(fig)


def grafico_distribucion_diferencia(
    df: pd.DataFrame,
    ruta: str,
    n_remuestreos: int = 2000,
    semilla: int = 42,
) -> None:
    """Distribución bootstrap de la diferencia de tasas entre grupos.

    Realiza n_remuestreos remuestreos con reemplazo de cada grupo,
    calcula la diferencia de tasas en cada muestra y la grafica como
    histograma. Marca la diferencia observada y la línea en 0.

    Args:
        df: DataFrame con columnas grupo y convirtio.
        ruta: ruta de salida del PNG.
        n_remuestreos: número de remuestreos bootstrap.
        semilla: semilla para reproducibilidad.
    """
    rng = np.random.default_rng(semilla)

    control = df.loc[df["grupo"] == "control", "convirtio"].values
    tratamiento = df.loc[df["grupo"] == "tratamiento", "convirtio"].values
    diferencia_obs = tratamiento.mean() - control.mean()

    difs_bootstrap = np.empty(n_remuestreos)
    for i in range(n_remuestreos):
        muestra_ctrl = rng.choice(control, size=len(control), replace=True)
        muestra_trt = rng.choice(tratamiento, size=len(tratamiento), replace=True)
        difs_bootstrap[i] = muestra_trt.mean() - muestra_ctrl.mean()

    fig, eje = plt.subplots(figsize=(9, 5))
    eje.hist(
        difs_bootstrap,
        bins=60,
        color="#6ACC65",
        edgecolor="white",
        linewidth=0.4,
        label="Diferencias bootstrap",
    )
    eje.axvline(
        x=diferencia_obs,
        color="#D65F5F",
        linewidth=2,
        linestyle="-",
        label=f"Diferencia observada ({diferencia_obs:+.5f})",
    )
    eje.axvline(
        x=0,
        color="black",
        linewidth=1.5,
        linestyle="--",
        label="Cero (sin diferencia)",
    )
    eje.set_title("Distribución bootstrap de la diferencia", fontsize=14, pad=12)
    eje.set_xlabel("Diferencia de tasas (tratamiento − control)", fontsize=12)
    eje.set_ylabel("Frecuencia", fontsize=12)
    eje.legend(fontsize=10)
    plt.tight_layout()
    plt.savefig(ruta, dpi=120, bbox_inches="tight")
    plt.close(fig)
