"""
hechos_salud.py
Genera las tablas de hechos de salud. Cada una conserva el detalle propio de su fuente:
  - hecho_zoonosis:            casos por año, localidad y evento (2021-2025)
  - hecho_vacunacion:          vacunas y animales estimados por año y localidad (2013-2025)
  - hecho_vacunacion_distrito: los mismos datos para toda Bogotá, según la fila "Distrito"
  - hecho_cumplimiento:        establecimientos que reportaron por año y localidad (2019-2025)
y la dimensión dim_anio, que las conecta en el tiempo.

¿Por qué una tabla aparte para el Distrito? Antes de 2022 la fuente solo publica las vacunas
del sector privado para toda la ciudad, no por localidad. Guardarlas en la misma tabla
que las localidades haría que se contaran dos veces.

Dependencias: correr primero dim_localidad y dim_evento
"""

import unicodedata
import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent
RAW  = BASE.parent / "datos" / "Raw"
OUT  = BASE.parent / "datos" / "DataLimpia"

dim_localidad = pd.read_csv(OUT / "dim_localidad.csv")
dim_evento    = pd.read_csv(OUT / "dim_evento.csv")


def clave(s):
    """Nombre sin tildes ni mayúsculas, para que "San Cristobal" == "San Cristóbal"."""
    nfkd = unicodedata.normalize("NFKD", str(s))
    s = "".join(c for c in nfkd if not unicodedata.combining(c)).lower().strip()
    # Algunos archivos llaman "Candelaria" a lo que el resto llama "La Candelaria"
    return "la candelaria" if s == "candelaria" else s


ID_LOCALIDAD = dict(zip(dim_localidad["localidad"].map(clave), dim_localidad["id_localidad"]))


def con_localidad(df):
    """Reemplaza el nombre de la localidad por su llave. Se detiene si alguna no existe."""
    df = df.copy()
    df["id_localidad"] = df["localidad"].map(clave).map(ID_LOCALIDAD)
    if df["id_localidad"].isna().any():
        raise SystemExit(f"Localidades sin llave: {df.loc[df['id_localidad'].isna(), 'localidad'].unique()}")
    df["id_localidad"] = df["id_localidad"].astype(int)
    return df


def guardar(df, nombre):
    df.to_csv(OUT / f"{nombre}.csv", index=False, encoding="utf-8")
    print(f"{nombre}.csv: {len(df):,} filas")


# Casos de zoonosis
enf = pd.read_csv(RAW / "osb_saludambiental_enfermedades_zoonoticas.csv", sep=";", encoding="utf-8-sig")
enf = enf.rename(columns={"Año": "anio", "Localidad": "localidad", "Casos notificados": "casos",
                          "Evento": "evento", "Especie": "especie_afectada"})
enf = con_localidad(enf[enf["localidad"].map(clave) != "distrito"])
enf = enf.merge(dim_evento[["id_evento", "evento", "especie_afectada"]],
                on=["evento", "especie_afectada"], how="left", validate="m:1")
if enf["id_evento"].isna().any():
    raise SystemExit("Hay casos sin evento en dim_evento")
guardar(enf[["anio", "id_localidad", "id_evento", "casos"]], "hecho_zoonosis")

# Vacunación antirrábica
vac = pd.read_csv(RAW / "osb_saludamb-cobert_antirrab.csv", sep=";", encoding="cp850")
vac.columns = ["anio", "cod_localidad", "localidad", "vacunas_publico", "vacunas_privado",
               "animales_estimados", "cobertura"]
# Int64 (con mayúscula) permite vacíos: un dato que la fuente no publica no es un cero
medidas = ["vacunas_publico", "vacunas_privado", "animales_estimados"]
vac[medidas] = vac[medidas].astype("Int64")
es_distrito = vac["localidad"].map(clave) == "distrito"
guardar(con_localidad(vac[~es_distrito])[["anio", "id_localidad"] + medidas], "hecho_vacunacion")
guardar(vac.loc[es_distrito, ["anio"] + medidas], "hecho_vacunacion_distrito")

# Cumplimiento de reporte
cum = pd.read_csv(RAW / "osb_saludambiental-cumplimientoreportezoonosis.csv", sep=";", encoding="utf-8-sig")
cum = cum.rename(columns={"Año": "anio", "Numerador": "establecimientos_reportaron",
                          "denominador": "establecimientos_registrados"})
cum = con_localidad(cum[cum["localidad"].map(clave) != "distrito"])
guardar(cum[["anio", "id_localidad", "establecimientos_reportaron", "establecimientos_registrados"]],
        "hecho_cumplimiento")

# Dimensión de año
anios = sorted(set(enf["anio"]) | set(vac["anio"]) | set(cum["anio"]))
guardar(pd.DataFrame({"anio": anios}), "dim_anio")
