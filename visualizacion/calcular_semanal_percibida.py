"""Calcula los indicadores semanales de carga percibida de la Parte C.

Entrada: gold_sesiones.csv (una fila por jugadora y sesion valida, de la Parte A).
Salida:  semanal_percibida.csv (una fila por jugadora y semana), que lee Tableau.

Definiciones acordadas por el grupo (apartado 5.4.3 de la memoria):
- Semana de lunes a domingo; carga_semana = suma de la carga percibida (sRPE).
- Semanas sin entrenamiento = 0; una sesion sin RPE deja la semana sin dato.
- carga_cronica = suma de las 4 ultimas semanas, incluida la actual, / 4 (ACWR acoplado).
- acwr = carga_semana / carga_cronica, desde la cuarta semana de cada jugadora
  (el calendario semanal es continuo entre temporadas; la temporada es el anio de la semana).
- z_semanal = (carga_semana - media) / desviacion tipica de las semanas anteriores
  de la misma temporada con sesiones y dato, con un minimo de 4.

Uso: python calcular_semanal_percibida.py gold_sesiones.csv semanal_percibida.csv
"""
import sys
import numpy as np
import pandas as pd


def zona(a):
    if pd.isna(a):
        return "Sin dato"
    if a < 0.8:
        return "Baja"
    if a < 1.3:
        return "Normal"
    if a < 1.5:
        return "Elevada"
    return "Alta"


def calcular(ses):
    ses = ses.copy()
    ses["fecha"] = pd.to_datetime(ses["fecha"])
    ses["semana"] = ses["fecha"] - pd.to_timedelta(ses["fecha"].dt.weekday, unit="D")
    sem = (ses.groupby(["jugadora", "equipo", "semana"])
              .agg(sesiones=("carga_subj", "size"),
                   faltan=("carga_subj", lambda s: s.isna().sum()),
                   carga_semana=("carga_subj", "sum"))
              .reset_index())
    sem.loc[sem["faltan"] > 0, "carga_semana"] = np.nan
    filas = []
    for (j, eq), g in sem.groupby(["jugadora", "equipo"]):
        cal = pd.date_range(g["semana"].min(), g["semana"].max(), freq="7D")
        g = g.set_index("semana").reindex(cal)
        g.index.name = "semana"
        g["jugadora"], g["equipo"] = j, eq
        g["temporada"] = g.index.year
        g["sesiones"] = g["sesiones"].fillna(0).astype(int)
        g.loc[g["sesiones"] == 0, "carga_semana"] = 0.0
        g["carga_cronica"] = g["carga_semana"].rolling(4, min_periods=4).sum() / 4
        g["acwr"] = (g["carga_semana"] / g["carga_cronica"]).replace([np.inf, -np.inf], np.nan)
        valida = (g["sesiones"] > 0) & g["carga_semana"].notna()
        hist, n_prev, zs, temp = [], [], [], None
        for c, v, t in zip(g["carga_semana"], valida, g["temporada"]):
            if t != temp:
                hist, temp = [], t
            n_prev.append(len(hist))
            sd = np.std(hist, ddof=1) if len(hist) >= 4 else np.nan
            zs.append((c - np.mean(hist)) / sd if v and len(hist) >= 4 and sd > 0 else np.nan)
            if v:
                hist.append(c)
        g["n_semanas_previas"], g["z_semanal"] = n_prev, zs
        filas.append(g.reset_index())
    out = pd.concat(filas, ignore_index=True)
    out["zona_acwr"] = out["acwr"].map(zona)
    out["semana"] = out["semana"].dt.strftime("%Y-%m-%d")
    cols = ["jugadora", "equipo", "temporada", "semana", "sesiones", "carga_semana",
            "carga_cronica", "acwr", "zona_acwr", "n_semanas_previas", "z_semanal"]
    return out[cols].round({"acwr": 3, "z_semanal": 3})


if __name__ == "__main__":
    entrada = sys.argv[1] if len(sys.argv) > 1 else "gold_sesiones.csv"
    salida = sys.argv[2] if len(sys.argv) > 2 else "semanal_percibida.csv"
    calcular(pd.read_csv(entrada)).to_csv(salida, index=False)
