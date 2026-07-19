
# Análisis socioeconómico de hogares ecuatorianos — ENEMDU 2025–2026

Análisis de los determinantes del ingreso laboral y el bienestar
de los hogares ecuatorianos usando microdatos de la ENEMDU (INEC).

![Perfil top 20%](outputs/graficos/sintesis_perfil_top20.png)

## Hallazgos principales

| Indicador | Valor |
|-----------|-------|
| Ingreso promedio ponderado | $503 |
| Brecha salarial de género | 12.23% |
| Brecha territorial urbano-rural | 35.48% |
| Tasa de desempleo | 3.6% |
| Empleo adecuado/pleno | 39.52% |

## Tecnologías

Python · pandas · seaborn · matplotlib · SQL (SQLite) · scipy

## Estructura

```
├── src/etl.py          Pipeline ETL con factor de expansión
├── notebooks/          Análisis completo — capítulos 1 a 5
├── outputs/graficos/   Visualizaciones exportadas
├── data/               Ver data/README.md para descargar datos
└── requirements.txt
```

## Cómo reproducir

```bash
git clone https://github.com/[usuario]/[repo].git
cd [repo]
pip install -r requirements.txt
# Descarga datos del INEC según data/README.md
python src/etl.py
jupyter notebook notebooks/primer_proyecto.ipynb
```

## Metodología

Usa el **factor de expansión (fexp)** para representar
a la población nacional mediante el estimador Horvitz-Thompson:
`SUM(Ingresos * fexp) / SUM(fexp)`.

**Fuente:** ENEMDU 2025–2026 · INEC Ecuador
**Períodos:** enero 2025 – marzo 2026 
