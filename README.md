# FixPack 13 — Seguimiento QA v1.7

## Alcance y fecha de referencia

- **Corporate:** 1.758 casos
- **Mobile:** 70 casos ya diseñados (asumidos como alcance, sin inventar estados)
- **Meta total:** 1.828 casos. De ellos 110 automatizados; 1.718 manuales.
- **Inicio provisional editable:** 21/12/2026. Ambiente UAT todavía no confirmado.
- **Capacidad:** Nicolás, Zaira, Julián, Tatiana, Paola y Edgar: 15 casos manuales por día hábil. Adriana: 7.
- **Nicolás:** 110 automatizados el primer día hábil; después 15 manuales por día.
- **Vacaciones Adriana:** 23/12/2026 al 14/01/2027; regreso y disponibilidad 15/01/2027.
- **Ausencias Paola:** 03/12 y 07/12 de 2026 (solo impactan si el plan cae en esas fechas).
- **Días no laborables configurados:** sábados, domingos, 08/12/2026, 25/12/2026, 01/01/2027. Verificar otros festivos antes de comprometer fechas.
- **Holgura:** 20% de retests manuales + tres días hábiles de reserva.

Inicio 21/12/2026 → **19 días hábiles de ejecución (cierre 18/01/2027)** y **26 días con holgura (cierre 27/01/2027)**. Son proyecciones teóricas, no fecha de compromiso.

## Cómo instalar y ejecutar

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

El dashboard lee `data/Plantilla_QA_Planeacion.xlsx` → hoja `PLAN GENERAL` del repositorio, sin cargar archivos desde la UI. Para actualizar datos, reemplaza este archivo en GitHub conservando su nombre y la estructura.

**Nota de transición:** el Excel incluido en este paquete es la copia del proyecto anterior, no el Excel nuevo mostrado en la captura. El motor ahora selecciona los primeros 1.758 registros Corporate válidos y hasta 70 filas adicionales cuyo `Modulo` o `TIPO DE PRUEBA` identifique Mobile. La meta total de 1.828 no depende de que la copia antigua incluya las 70 filas. Para ver los 70 casos Mobile reales, reemplaza el archivo local por el nuevo y ejecuta `git add data/Plantilla_QA_Planeacion.xlsx`.

## GitHub → Streamlit Cloud

```powershell
git add app.py qa_engine.py tests README.md
git commit -m "FixPack13 v1.7: 1828 casos e inicio 21 diciembre"
git push
```

Si también reemplazaste el Excel, incluye `data/Plantilla_QA_Planeacion.xlsx` en el `git add`.

URL existente: https://fixpack13-bdb.streamlit.app

## Reglas de estados

Los estados `Exitoso` y `Fallido` cuentan como ejecutados; `Bloqueado` se gestiona por separado. Los resultados sin fecha se reflejan en KPI globales, pero no se distribuyen artificialmente en el avance diario. Los bugs se deduplican por ID.
