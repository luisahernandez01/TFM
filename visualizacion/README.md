# Parte C. Visualización y evaluación

Responsable: Paula Badía Adrián.

## Contenido

- `TFM_ParteC_Tableau.twbx`: libro de Tableau (Tableau Desktop Public Edition) con los datos empaquetados. Contiene las 18 hojas de las seis tareas de monitorización (una representación convencional y dos alternativas por tarea), los seis dashboards de comparación y el panel del cuerpo técnico (apartados 5.4 y 5.5 de la memoria).
- `semanal_percibida.csv`: indicadores semanales de carga percibida por jugadora (ACWR acoplado y puntuación z semanal), con las definiciones del apartado 5.4.3.
- `calcular_semanal_percibida.py`: genera `semanal_percibida.csv` a partir de `gold/gold_sesiones.csv`.

## Cómo reproducir

```
python calcular_semanal_percibida.py ../gold/gold_sesiones.csv semanal_percibida.csv
```

Requiere Python 3 y pandas. Las dos tablas de la capa gold (`gold_sesiones` y `gold_carga_rolling`) están en la carpeta `gold/` del repositorio.

## Columnas de `semanal_percibida.csv`

| Columna | Definición |
|---|---|
| jugadora, equipo | Identificador aleatorio original de SoccerMon y equipo |
| temporada | Año de la semana |
| semana | Lunes de la semana (de lunes a domingo) |
| sesiones | Sesiones válidas de la semana (0 si el equipo no entrenó) |
| carga_semana | Suma de la carga percibida (sRPE, UA); 0 sin sesiones; vacía si falta el RPE de alguna sesión |
| carga_cronica | Suma de las cuatro últimas semanas, incluida la actual, dividida entre cuatro |
| acwr | carga_semana / carga_cronica, desde la cuarta semana |
| zona_acwr | Baja (< 0,8), Normal, Elevada (1,3–1,5), Alta (≥ 1,5) o Sin dato |
| n_semanas_previas | Semanas anteriores de la misma temporada con sesiones y dato |
| z_semanal | (carga_semana − media) / desviación típica de esas semanas previas; mínimo de cuatro |

Datos: SoccerMon (Midoglu et al., 2024), licencia CC BY 4.0.
