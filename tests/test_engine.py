from pathlib import Path
from datetime import date
from qa_engine import load_cases, metrics, plan_schedule, TARGET, CORPORATE_TARGET, MOBILE_TARGET, ADRIANA_VAC_RETURN, CAPACITY

def test_parameters():
    assert TARGET==1828 and CORPORATE_TARGET==1758 and MOBILE_TARGET==70
    assert ADRIANA_VAC_RETURN==date(2027,1,15)
    assert CAPACITY["Adriana"]==7

def test_load():
    cases=load_cases(Path(__file__).resolve().parents[1]/"data"/"Plantilla_QA_Planeacion.xlsx")
    assert len(cases)<=TARGET
    assert len(cases)>=CORPORATE_TARGET
    assert metrics(cases,date(2026,12,9))['objetivo']==TARGET

def test_plan():
    schedule,daily,est=plan_schedule()
    assert est['fecha_inicio']==date(2026,12,21)
    assert int(daily[daily['Fase']=='Ejecución base']['Casos planeados'].sum())==TARGET
    assert int(schedule['Automatizados'].sum())==110
    assert int(schedule[schedule['Tester'].eq('Adriana') & schedule['Fecha'].eq(__import__('pandas').Timestamp('2026-12-23'))]['Casos planeados'].sum())==0
    assert est['fin_total']>=est['fin_base']


def test_julian_last_day():
    from qa_engine import JULIAN_LAST_DAY
    import pandas as pd
    assert JULIAN_LAST_DAY == date(2026,12,30)
    schedule, daily, estimate = plan_schedule()
    julian=schedule[schedule['Tester'].eq('Julian')]
    assert julian.loc[julian['Fecha'].le(pd.Timestamp(JULIAN_LAST_DAY)), 'Capacidad disponible'].max()==15
    assert julian.loc[julian['Fecha'].gt(pd.Timestamp(JULIAN_LAST_DAY)), 'Capacidad disponible'].eq(0).all()
    assert julian.loc[julian['Fecha'].gt(pd.Timestamp(JULIAN_LAST_DAY)), 'Casos planeados'].eq(0).all()
