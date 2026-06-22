"""Generador del experimento A/B simulado y utilidades de persistencia."""

import numpy as np
import pandas as pd


def generar_experimento(n=290000, p_base=0.12, efecto=0.0, semilla=42) -> pd.DataFrame:
    """Genera un experimento A/B simulado y reproducible.

    Mitad de los usuarios van a 'control' (pagina antigua, conversion p_base) y
    mitad a 'tratamiento' (pagina nueva, conversion p_base + efecto).
    Columnas: id_usuario, grupo, convirtio (0/1).
    """
    rng = np.random.default_rng(semilla)
    grupos = rng.permutation(["control"] * (n // 2) + ["tratamiento"] * (n - n // 2))
    p = np.where(grupos == "tratamiento", p_base + efecto, p_base)
    convirtio = (rng.random(n) < p).astype(int)
    return pd.DataFrame(
        {"id_usuario": np.arange(1, n + 1), "grupo": grupos, "convirtio": convirtio}
    )


def guardar(df: pd.DataFrame, ruta: str = "datos/experimento.csv") -> None:
    """Persiste el DataFrame como CSV en la ruta indicada."""
    df.to_csv(ruta, index=False)


def cargar(ruta: str = "datos/experimento.csv") -> pd.DataFrame:
    """Carga el CSV del experimento y devuelve un DataFrame."""
    return pd.read_csv(ruta)


def resumen_grupos(df: pd.DataFrame) -> pd.DataFrame:
    """Devuelve por grupo: usuarios, conversiones y tasa."""
    g = df.groupby("grupo")["convirtio"].agg(usuarios="count", conversiones="sum")
    g["tasa"] = g["conversiones"] / g["usuarios"]
    return g.reset_index()
