"""
Comprueba que no se perdió ni se duplicó información entre los archivos originales
y las tablas finales. Si una prueba falla, el proceso termina con error.
"""
import sys
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent
RAW = BASE.parent / "datos" / "Raw"
OUT = BASE.parent / "datos" / "DataLimpia"

mc = pd.read_csv(RAW / "reporte_corte_31_07_2020_microchips.csv", sep=";", encoding="cp850")
enf = pd.read_csv(RAW / "osb_saludambiental_enfermedades_zoonoticas.csv", sep=";", encoding="utf-8-sig")
vac = pd.read_csv(RAW / "osb_saludamb-cobert_antirrab.csv", sep=";", encoding="cp850")
cum = pd.read_csv(RAW / "osb_saludambiental-cumplimientoreportezoonosis.csv", sep=";", encoding="utf-8-sig")

animal = pd.read_csv(OUT / "hecho_animal.csv")
zoo = pd.read_csv(OUT / "hecho_zoonosis.csv")
vacunacion = pd.read_csv(OUT / "hecho_vacunacion.csv")
distrito = pd.read_csv(OUT / "hecho_vacunacion_distrito.csv").set_index("anio")
cumplimiento = pd.read_csv(OUT / "hecho_cumplimiento.csv")
dim_localidad = pd.read_csv(OUT / "dim_localidad.csv")

loc = mc["localidad_territorializacion"].str.strip().str.title()
excluidos = loc.isin({"No Determinada", "Area Metropolitana", "Área Metropolitana"}).sum()


def resumen(df, columna):
    return df[columna].str.strip().str.lower() == "distrito"


d_enf, d_vac, d_cum = resumen(enf, "Localidad"), resumen(vac, "localidad"), resumen(cum, "localidad")
casos = enf.loc[~d_enf, "Casos notificados"].sum()
llaves = [c for c in animal.columns if c.startswith("id_") and c != "id_animal"]

# La suma de las localidades debe dar el total que publica el Distrito
por_anio = vacunacion.groupby("anio")[["vacunas_publico", "vacunas_privado", "animales_estimados"]].sum(min_count=1)
con_privado = por_anio["vacunas_privado"].dropna()
dif_animales = (por_anio["animales_estimados"] - distrito["animales_estimados"]).abs()
# En 2022 el resumen del Distrito trae 2 casos menos que la suma de sus localidades
dif_casos = (zoo.groupby("anio")["casos"].sum()
             - enf[d_enf].groupby("Año")["Casos notificados"].sum()).abs()
rep = cumplimiento.groupby("anio")[["establecimientos_reportaron", "establecimientos_registrados"]].sum()
rep_distrito = cum[d_cum].set_index("Año")[["Numerador", "denominador"]]

pruebas = {
    f"Animales: {len(mc):,} entran = {len(animal):,} salen + {excluidos:,} sin localidad válida":
        len(mc) == len(animal) + excluidos,
    f"Zoonosis: {len(enf):,} entran = {len(zoo):,} salen + {d_enf.sum()} filas resumen":
        len(enf) == len(zoo) + d_enf.sum(),
    f"Vacunación: {len(vac):,} entran = {len(vacunacion):,} de localidades + {len(distrito)} del Distrito":
        len(vac) == len(vacunacion) + len(distrito) and d_vac.sum() == len(distrito),
    f"Cumplimiento: {len(cum):,} entran = {len(cumplimiento):,} salen + {d_cum.sum()} filas resumen":
        len(cum) == len(cumplimiento) + d_cum.sum(),
    f"Total de casos igual al origen: {zoo['casos'].sum():,} = {casos:,}":
        zoo["casos"].sum() == casos,
    f"Casos por año: localidades = Distrito (diferencia máxima {dif_casos.max()}, en {dif_casos.idxmax()})":
        dif_casos.drop(2022).eq(0).all() and dif_casos[2022] <= 2,
    "Vacunas públicas por año: localidades = Distrito":
        (por_anio["vacunas_publico"] == distrito["vacunas_publico"]).all(),
    f"Vacunas privadas por año: localidades = Distrito (desde {con_privado.index.min()})":
        (con_privado == distrito.loc[con_privado.index, "vacunas_privado"]).all(),
    f"Animales estimados por año: localidades = Distrito (diferencia máxima {dif_animales.max():,.0f})":
        (dif_animales <= 10).all(),
    "Cumplimiento por año: localidades = Distrito":
        (rep.to_numpy() == rep_distrito.loc[rep.index].to_numpy()).all(),
    "Llaves de animales sin vacíos": animal[llaves].notna().all().all(),
    "20 localidades, todas con coordenadas":
        len(dim_localidad) == 20 and dim_localidad[["latitud", "longitud"]].notna().all().all(),
    "Sin filas repetidas en las tablas de salud":
        not zoo.duplicated(["anio", "id_localidad", "id_evento"]).any()
        and not vacunacion.duplicated(["anio", "id_localidad"]).any()
        and not cumplimiento.duplicated(["anio", "id_localidad"]).any(),
    "Ninguna tabla contiene el número de microchip":
        not any("microchip" in f.read_text(encoding="utf-8").split("\n", 1)[0] for f in OUT.glob("*.csv")),
}
for nombre, ok in pruebas.items():
    print("OK   " if ok else "FALLA", nombre)
print(f"INFO  {(animal['chip_repetido'] == 'SI').sum()} registros con microchip repetido, marcados para revisión")
sys.exit(0 if all(pruebas.values()) else 1)
