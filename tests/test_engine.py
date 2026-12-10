from pathlib import Path
from datetime import date
import pandas as pd
from qa_engine import (load_cases, metrics, plan_schedule, ADRIANA_VAC_RETURN,
                       CAPACITY, JULIAN_LAST_DAY, AUTOMATED_TARGET)

EXCEL=Path(__file__).resolve().parents[1]/'data'/'Plantilla_QA_Planeacion.xlsx'

def test_parameters():
    assert ADRIANA_VAC_RETURN==date(2027,1,15)
    assert CAPACITY['Adriana']==7
    assert JULIAN_LAST_DAY==date(2026,12,30)
    assert AUTOMATED_TARGET==110

def test_load_and_count_from_excel():
    cases=load_cases(EXCEL)
    assert len(cases)>0
    assert metrics(cases,date(2026,12,9))['objetivo']==len(cases)

def test_plan_uses_actual_excel_count():
    cases=load_cases(EXCEL)
    schedule,daily,est=plan_schedule(total=len(cases))
    assert est['fecha_inicio']==date(2026,12,21)
    assert int(daily.loc[daily['Fase']=='Ejecución base','Casos planeados'].sum())==len(cases)
    assert int(schedule['Automatizados'].sum())==110
    assert schedule.loc[schedule['Tester'].eq('Adriana') & schedule['Fecha'].eq(pd.Timestamp('2026-12-23')),'Casos planeados'].sum()==0
    assert est['fin_total']>=est['fin_base']

def test_julian_last_day():
    schedule,_,_=plan_schedule(total=max(2200,len(load_cases(EXCEL))))
    julian=schedule[schedule['Tester'].eq('Julian')]
    assert julian.loc[julian['Fecha'].gt(pd.Timestamp(JULIAN_LAST_DAY)),'Capacidad disponible'].eq(0).all()
    assert julian.loc[julian['Fecha'].gt(pd.Timestamp(JULIAN_LAST_DAY)),'Casos planeados'].eq(0).all()

def test_total_changes_with_new_file(tmp_path):
    df=pd.DataFrame({'Numero de caso':range(1,2223),'ESTADO':['']*2222})
    f=tmp_path/'Plantilla_QA_Planeacion.xlsx'
    df.to_excel(f,sheet_name='PLAN GENERAL',index=False)
    cases=load_cases(f)
    assert len(cases)==2222
    assert metrics(cases,date(2026,12,21))['objetivo']==2222
    _,daily,_=plan_schedule(total=len(cases))
    assert int(daily.loc[daily['Fase']=='Ejecución base','Casos planeados'].sum())==2222
