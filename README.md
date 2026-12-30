# Salud animal en Bogotá: de 4 fuentes públicas a un modelo de datos confiable

**Español** | [English](README.en.md)

Proceso en Python (pandas) que une cuatro fuentes públicas en un modelo estrella para Power BI y comprueba automáticamente que no se pierdan ni se dupliquen registros.

## El tablero

Tablero en Power BI conectado al modelo estrella que genera este proceso. Tiene cuatro páginas; las tres primeras se pueden filtrar por año y localidad.

**[Ver el tablero en vivo](https://app.powerbi.com/view?r=eyJrIjoiNDlhZWJiN2EtYjc4My00ZTRiLThkMDItZTQyNzg0OTdmYzFiIiwidCI6IjA3ZGE2N2EwLTFmNDMtNGU4Yy05NzdmLTVmODhiNjQ3MGVlNiIsImMiOjR9&pageName=Cut_Right_Square_8a549b5c)** (se abre en el navegador, sin instalar nada; también puedes hacer clic en la primera imagen)

**Cobertura de vacunación antirrábica (2013 a 2025)**

[![Página de cobertura de vacunación antirrábica, con el año 2024 seleccionado](imagenes/1_cobertura_antirrabica.png)](https://app.powerbi.com/view?r=eyJrIjoiNDlhZWJiN2EtYjc4My00ZTRiLThkMDItZTQyNzg0OTdmYzFiIiwidCI6IjA3ZGE2N2EwLTFmNDMtNGU4Yy05NzdmLTVmODhiNjQ3MGVlNiIsImMiOjR9&pageName=Cut_Right_Square_8a549b5c)

**Casos notificados de zoonosis (2021 a 2025)**

![Página de casos notificados de zoonosis, con el año 2025 seleccionado](imagenes/3_casos_zoonosis.png)

**Cumplimiento de reporte de zoonosis (2019 a 2025)**

![Página de cumplimiento de reporte, con el año 2025 seleccionado](imagenes/2_cumplimiento_reporte.png)

**Registro de animales con microchip (corte julio 2020)**

![Página de registro de animales con microchip](imagenes/4_registro_microchip.png)

## El problema

La información sobre salud animal en Bogotá está repartida en varios archivos públicos que no se conectan entre sí. Cada uno usa su propia codificación, su propio formato de números y su propia forma de escribir las localidades. Por eso es difícil comparar, por ejemplo, la vacunación con los casos de enfermedad de una misma localidad.

## La solución

Un proceso en Python que limpia y une las 4 fuentes en un modelo estrella, listo para analizar en Power BI.

| Fuente | Contenido | Problemas que se resolvieron |
|---|---|---|
| Animales con microchip (corte julio 2020) | 235.557 registros | Codificación cp850, localidades sin determinar, números de microchip repetidos |
| Enfermedades zoonóticas | 407 filas | Filas resumen de "Distrito" mezcladas con localidades; enfermedades escritas de varias formas (29 nombres quedaron en 24) |
| Cobertura antirrábica | 273 filas | Totales de "Distrito" mezclados con localidades, "Candelaria" en vez de "La Candelaria", sector privado sin detalle por localidad antes de 2022 |
| Cumplimiento de reporte | 147 filas | Totales de "Distrito" mezclados con localidades, tildes diferentes |

**Modelo:** 5 tablas de hechos y 7 dimensiones (año, localidad, evento, especie, sexo, tamaño y peligrosidad).

| Tabla de hechos | Una fila por | Período |
|---|---|---|
| `hecho_animal` | Animal registrado | Corte julio 2020 |
| `hecho_zoonosis` | Año, localidad y evento | 2021 a 2025 |
| `hecho_vacunacion` | Año y localidad | 2013 a 2025 |
| `hecho_vacunacion_distrito` | Año (total oficial de la ciudad) | 2013 a 2025 |
| `hecho_cumplimiento` | Año y localidad | 2019 a 2025 |

## ¿Cómo sé que no se perdió ni se duplicó nada?

El último paso compara el resultado con los archivos originales y detiene el proceso si algo no cuadra:

| Prueba | Resultado |
|---|---|
| Animales | 235.557 entran = 228.075 salen + 7.482 sin localidad válida |
| Zoonosis | 407 entran = 323 salen + 84 filas resumen |
| Vacunación | 273 entran = 260 de localidades + 13 del Distrito |
| Cumplimiento | 147 entran = 140 salen + 7 filas resumen |
| Casos de zoonosis | 1.340 en el origen = 1.340 en el modelo |
| Suma de localidades contra el total del Distrito | Coincide, salvo dos diferencias que vienen de la fuente: 2 casos en 2022 y 10 animales estimados en 2018 |
| Llaves vacías | 0 |

## Qué muestran los datos

- Los casos notificados pasaron de **135 en 2021 a 388 en 2023** y bajaron a 257 en 2025.
- Leptospirosis y brucelosis suman el **82 %** de los casos.
- El cumplimiento de reporte subió de **36 % en 2019 a 94 % en 2025**. Parte del aumento de casos puede deberse a que se reporta mejor, no a que haya más enfermedad.
- La cobertura antirrábica del Distrito parece caer de 62 % (2024) a 26 % (2025), pero **no es una caída real de esa magnitud**: el censo de animales usado para el cálculo pasó de 1,47 a 3,47 millones. Los animales vacunados bajaron cerca de 2 %.

## Limitaciones

- Los registros de microchip tienen corte de 2020 y los datos de salud van de 2021 a 2025. No se deben cruzar como si fueran del mismo período.
- Antes de 2022 la fuente solo publica las vacunas del sector privado para toda la ciudad. Por eso, al elegir una localidad en esos años, el total de vacunas y la cobertura quedan vacíos.
- Los casos son los *notificados*, no todos los que existen.
- En la tabla final, 154 registros comparten número de microchip en 77 pares. En 69 pares los datos no coinciden, así que no se eliminaron: quedaron marcados en `chip_repetido`.
- El número de microchip no se publica, porque identifica a cada animal ante el registro oficial.

## Cómo ejecutarlo

1. Instala las dependencias: `pip install -r requirements.txt`
2. Descarga el archivo de microchips y guárdalo en `datos/Raw/` como `reporte_corte_31_07_2020_microchips.csv`. Los demás archivos ya están incluidos.
3. Ejecuta `python run_all.py`

## Actualizar el tablero

La carpeta `power_bi/` contiene el tablero en formato de proyecto (`.pbip`), con las medidas DAX y el modelo como texto. No incluye los datos cargados, así que hay que actualizarlo la primera vez:

1. Abre `power_bi/SaludAnimalBogota.pbip` con Power BI Desktop.
2. En **Transformar datos → Editar parámetros**, cambia `RutaDatos` por la ruta de tu carpeta `datos\DataLimpia\` (debe terminar en `\`).
3. Presiona **Actualizar**.

## Fuentes

- [Animales identificados con microchip por localidad](https://datosabiertos.bogota.gov.co/dataset/data-set-animal-c4p-animales-identificados-con-microchip-por-localidad), Datos Abiertos Bogotá
- [Cobertura de vacunación antirrábica](https://datosabiertos.bogota.gov.co/dataset/cobertura-de-vacunacion-antirrabica-en-bogota-d-c), Datos Abiertos Bogotá
- Enfermedades zoonóticas y cumplimiento de reporte: [SaluData, Observatorio de Salud de Bogotá](https://saludata.saludcapital.gov.co/osb/)
- Coordenadas de las localidades: tabla de referencia del equipo, que cita a la Secretaría Distrital de Planeación

## Autoría

Proyecto universitario de Minería de Datos, Universidad de Cundinamarca (2026), desarrollado en equipo por:

- Andrés Felipe Segura Suárez ([@the-nett](https://github.com/the-nett))
- Julián Santiago Gutiérrez Rodríguez
- Diego Alexander Pinzón Camargo

Todo el equipo participó en las distintas etapas. Después de la entrega, Andrés Felipe Segura preparó esta versión para su portafolio: agregó la validación automática y la ejecución con un solo comando, y conectó el tablero original del equipo al modelo estrella.
