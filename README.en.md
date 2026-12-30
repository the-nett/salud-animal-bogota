# Animal health in Bogotá: from 4 public sources to a reliable data model

[Español](README.md) | **English**

A Python (pandas) pipeline that joins four public datasets into a star schema for Power BI and automatically checks that no records are lost or duplicated.

## The dashboard

Power BI dashboard (in Spanish) connected to the star schema this pipeline produces. It has four pages; the first three can be filtered by year and district.

**[View the live dashboard](https://app.powerbi.com/view?r=eyJrIjoiNDlhZWJiN2EtYjc4My00ZTRiLThkMDItZTQyNzg0OTdmYzFiIiwidCI6IjA3ZGE2N2EwLTFmNDMtNGU4Yy05NzdmLTVmODhiNjQ3MGVlNiIsImMiOjR9&pageName=Cut_Right_Square_8a549b5c)** (opens in the browser, nothing to install; you can also click the first image)

**Rabies vaccination coverage (2013 to 2025)**

[![Rabies vaccination coverage page, with 2024 selected](imagenes/1_cobertura_antirrabica.png)](https://app.powerbi.com/view?r=eyJrIjoiNDlhZWJiN2EtYjc4My00ZTRiLThkMDItZTQyNzg0OTdmYzFiIiwidCI6IjA3ZGE2N2EwLTFmNDMtNGU4Yy05NzdmLTVmODhiNjQ3MGVlNiIsImMiOjR9&pageName=Cut_Right_Square_8a549b5c)

**Reported zoonosis cases (2021 to 2025)**

![Reported zoonosis cases page, with 2025 selected](imagenes/3_casos_zoonosis.png)

**Zoonosis reporting compliance (2019 to 2025)**

![Reporting compliance page, with 2025 selected](imagenes/2_cumplimiento_reporte.png)

**Microchipped animal registry (as of July 2020)**

![Microchipped animal registry page](imagenes/4_registro_microchip.png)

## The problem

Information about animal health in Bogotá is spread across several public files that don't connect to each other. Each one uses its own encoding, its own number format and its own spelling of the city's districts (*localidades*). That makes it hard to compare, for example, vaccination and disease cases within the same district.

## The solution

A Python process that cleans and joins the 4 sources into a star schema, ready to analyze in Power BI.

| Source | Contents | Problems solved |
|---|---|---|
| Microchipped animals (as of July 2020) | 235,557 records | cp850 encoding, undetermined districts, repeated microchip numbers |
| Zoonotic diseases | 407 rows | Citywide "Distrito" summary rows mixed in with districts; diseases spelled several ways (29 names reduced to 24) |
| Rabies vaccination coverage | 273 rows | "Distrito" totals mixed in with districts, "Candelaria" instead of "La Candelaria", no private-sector breakdown by district before 2022 |
| Reporting compliance | 147 rows | "Distrito" totals mixed in with districts, inconsistent accents |

**Model:** 5 fact tables and 7 dimensions (year, district, event, species, sex, size and dangerousness). Table and column names are in Spanish.

| Fact table | One row per | Period |
|---|---|---|
| `hecho_animal` | Registered animal | As of July 2020 |
| `hecho_zoonosis` | Year, district and event | 2021 to 2025 |
| `hecho_vacunacion` | Year and district | 2013 to 2025 |
| `hecho_vacunacion_distrito` | Year (official citywide total) | 2013 to 2025 |
| `hecho_cumplimiento` | Year and district | 2019 to 2025 |

## How do I know nothing was lost or duplicated?

The last step compares the result with the original files and stops the process if anything doesn't add up:

| Check | Result |
|---|---|
| Animals | 235,557 in = 228,075 out + 7,482 without a valid district |
| Zoonosis | 407 in = 323 out + 84 summary rows |
| Vaccination | 273 in = 260 for districts + 13 citywide |
| Compliance | 147 in = 140 out + 7 summary rows |
| Zoonosis cases | 1,340 in the source = 1,340 in the model |
| Sum of districts vs. citywide total | Matches, except for two differences in the source itself: 2 cases in 2022 and 10 estimated animals in 2018 |
| Empty keys | 0 |

## What the data shows

- Reported cases rose from **135 in 2021 to 388 in 2023**, then fell to 257 in 2025.
- Leptospirosis and brucellosis account for **82%** of cases.
- Reporting compliance rose from **36% in 2019 to 94% in 2025**. Part of the increase in cases may reflect better reporting rather than more disease.
- Citywide rabies vaccination coverage appears to fall from 62% (2024) to 26% (2025), but **this is not a real drop of that size**: the animal census used in the calculation went from 1.47 to 3.47 million. The number of vaccinated animals fell by about 2%.

## Limitations

- The microchip records are as of 2020, while the health data covers 2021 to 2025. They should not be combined as if they were from the same period.
- Before 2022 the source only publishes private-sector vaccinations for the whole city. When a district is selected for those years, total vaccinations and coverage are therefore blank.
- Cases are those *reported*, not all that exist.
- In the final table, 154 records share a microchip number, forming 77 pairs. In 69 pairs the data doesn't match, so they were not removed: they are flagged in `chip_repetido`.
- Microchip numbers are not published, because they identify each animal in the official registry.

## How to run it

1. Install the dependencies: `pip install -r requirements.txt`
2. Download the microchip file and save it in `datos/Raw/` as `reporte_corte_31_07_2020_microchips.csv`. The other files are already included.
3. Run `python run_all.py`

## Refreshing the dashboard

The `power_bi/` folder holds the dashboard as a project (`.pbip`), with the DAX measures and the model as text. It does not include the loaded data, so it needs a refresh the first time:

1. Open `power_bi/SaludAnimalBogota.pbip` in Power BI Desktop.
2. Under **Transform data → Edit parameters**, change `RutaDatos` to the path of your `datos\DataLimpia\` folder (it must end in `\`).
3. Click **Refresh**.

## Sources

- [Microchipped animals by district](https://datosabiertos.bogota.gov.co/dataset/data-set-animal-c4p-animales-identificados-con-microchip-por-localidad), Datos Abiertos Bogotá
- [Rabies vaccination coverage](https://datosabiertos.bogota.gov.co/dataset/cobertura-de-vacunacion-antirrabica-en-bogota-d-c), Datos Abiertos Bogotá
- Zoonotic diseases and reporting compliance: [SaluData, Observatorio de Salud de Bogotá](https://saludata.saludcapital.gov.co/osb/)
- District coordinates: reference table compiled by the team, citing the Secretaría Distrital de Planeación

## Authors

University project for a Data Mining course, Universidad de Cundinamarca (2026), developed as a team by:

- Andrés Felipe Segura Suárez ([@the-nett](https://github.com/the-nett))
- Julián Santiago Gutiérrez Rodríguez
- Diego Alexander Pinzón Camargo

The whole team took part in the different stages. After submission, Andrés Felipe Segura prepared this version for their portfolio, adding the automatic validation and single-command execution, and connecting the team's original dashboard to the star schema.
