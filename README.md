# ab-testing-conversion

Análisis estadístico completo de un experimento A/B de conversión web: prueba de hipótesis, intervalos de confianza, potencia estadística y recomendación de negocio.

<div align="center">

![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-2.x-150458?style=flat-square&logo=pandas&logoColor=white)
![statsmodels](https://img.shields.io/badge/statsmodels-0.14-4B8BBE?style=flat-square)
![matplotlib](https://img.shields.io/badge/matplotlib-3.x-11557C?style=flat-square)
![pytest](https://img.shields.io/badge/pytest-46%20tests-0A9EDC?style=flat-square&logo=pytest&logoColor=white)

</div>

---

## Resumen

Este proyecto realiza un análisis end-to-end de un experimento A/B de conversión. Se comparan dos versiones de una página web (control vs. tratamiento) sobre una muestra de 290.000 usuarios repartidos en partes iguales. El análisis incluye prueba z de dos proporciones, intervalos de confianza al 95 %, análisis de potencia estadística y una recomendación de negocio fundamentada.

---

## Pregunta de negocio

¿La nueva versión de la página convierte mejor que la antigua? ¿Justifica la diferencia observada lanzar el cambio a producción?

---

## Metodología

- **Hipótesis nula (H0):** la tasa de conversión del grupo control es igual a la del grupo tratamiento.
- **Hipótesis alternativa (H1):** las tasas de conversión difieren.
- **Nivel de significancia:** alfa = 0,05.
- **Prueba estadística:** z de dos proporciones, a dos colas.
- **Intervalo de confianza:** al 95 % para cada tasa y para la diferencia entre tasas.
- **Análisis de potencia:** curva potencia vs. tamaño de muestra; tamaño mínimo para detectar un MDE de 1 pp con potencia 80 %.

El experimento es simulado de forma reproducible mediante semilla fija (numpy seed = 42). La conversión base del grupo control es aproximadamente del 12 % y el tamaño total es de 290.000 usuarios repartidos 50/50. Esto permite demostrar la metodología completa con datos controlados y resultados verificables.

---

## Resultados

### Métricas por grupo

| Métrica | Control (antigua) | Tratamiento (nueva) |
|---|---|---|
| Usuarios | 145.000 | 145.000 |
| Conversiones | 17.573 | 17.563 |
| Tasa de conversión | 12,12 % | 12,11 % |
| IC 95 % de la tasa | [11,95 %, 12,29 %] | [11,94 %, 12,28 %] |

- **Diferencia (tratamiento - control):** -0,007 pp
- **IC 95 % de la diferencia:** [-0,244 pp, +0,231 pp] — el intervalo cruza el cero.
- **Estadístico z:** 0,057
- **p-valor:** 0,955 (no significativo)
- **Potencia observada** con el efecto real: 5,0 % — aproximadamente igual a alfa, lo cual es el resultado esperado cuando el efecto real es nulo.
- **Tamaño de muestra recomendado** para detectar un MDE de 1 pp con potencia 80 %: 17.164 usuarios por grupo.

### Visualizaciones

**Tasas de conversión por grupo**

![Tasas por grupo](docs/img/tasas_por_grupo.png)

Las tasas de conversión de ambos grupos son prácticamente idénticas (12,12 % vs. 12,11 %) y sus intervalos de confianza al 95 % se solapan por completo. No hay separación visual entre los grupos.

---

**Intervalo de confianza de la diferencia**

![Diferencia e IC](docs/img/diferencia_ic.png)

El IC 95 % de la diferencia (tratamiento - control) va desde -0,244 pp hasta +0,231 pp. El intervalo cruza claramente el cero, lo que significa que la diferencia observada es compatible con un efecto nulo.

---

**Curva de potencia estadística**

![Curva de potencia](docs/img/curva_potencia.png)

La curva muestra la potencia del test en función del tamaño de muestra para un MDE de 1 pp. Para alcanzar la potencia mínima recomendada del 80 %, se necesitarían al menos 17.164 usuarios por grupo. La potencia observada con el efecto real del experimento es del 5 %, lo cual refleja correctamente la ausencia de efecto.

---

**Distribución bootstrap de la diferencia**

![Distribución bootstrap](docs/img/distribucion_bootstrap.png)

La distribución bootstrap de la diferencia de tasas está centrada en torno al cero. La diferencia observada (-0,007 pp) cae en el centro de la distribución, lo que confirma que el resultado es totalmente consistente con la hipótesis nula.

---

## Conclusión y recomendación

**No hay evidencia estadística para lanzar la nueva página.**

El p-valor obtenido (0,955) está muy por encima del nivel de significancia alfa = 0,05, lo que significa que no se puede rechazar la hipótesis nula. La diferencia observada entre las tasas de conversión (-0,007 pp) es prácticamente nula y podría explicarse completamente por variabilidad aleatoria.

Es importante distinguir entre significancia estadística y relevancia práctica. Un resultado puede ser estadísticamente significativo sin tener impacto real en el negocio, y viceversa. En este caso, ni siquiera se alcanza la significancia estadística: el intervalo de confianza de la diferencia cruza el cero, el estadístico z es cercano a cero y la potencia observada (5 %) confirma que el experimento no detectó ningún efecto porque, con alta probabilidad, no existe.

La recomendación es mantener la página actual hasta que se diseñe un cambio con un efecto esperado mayor, o ejecutar el experimento con una muestra correctamente calculada para el MDE de interés.

---

## Cómo reproducirlo

```bash
# Crear entorno virtual e instalar dependencias
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt

# Regenerar datos, cálculos y gráficos
python informe.py

# Ejecutar las pruebas
pytest
```

---

## Estructura del repositorio

```
ab-testing-conversion/
├── analisis/
│   ├── __init__.py
│   ├── datos.py          # Generación del experimento simulado
│   ├── experimento.py    # Prueba z, IC, potencia, tamaño de muestra
│   └── graficos.py       # Visualizaciones del análisis
├── tests/
│   ├── test_datos.py
│   ├── test_experimento.py
│   └── test_graficos.py
├── docs/
│   └── img/              # Gráficos generados por informe.py
├── .github/
│   └── workflows/
│       └── ci.yml        # CI: ruff + pytest
├── informe.py            # Punto de entrada principal
├── pyproject.toml
├── requirements.txt
├── requirements-dev.txt
└── LICENSE
```

---

## Licencia

MIT — ver [LICENSE](LICENSE).

---

## Contacto

[![LinkedIn](https://img.shields.io/badge/LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/juanalvarezgh)
[![Gmail](https://img.shields.io/badge/Gmail-EA4335?style=for-the-badge&logo=gmail&logoColor=white)](mailto:juanalvarezghcode@gmail.com)
[![GitHub](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/JuanAlvarezgh)
