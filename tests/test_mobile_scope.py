from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from qa_engine import AUTOMATED_TARGET,load_cases,plan_schedule

def test_automation_stays_fixed():
    assert AUTOMATED_TARGET==110

def test_source_is_not_truncated():
    f=Path(__file__).resolve().parents[1]/'data'/'Plantilla_QA_Planeacion.xlsx'
    cases=load_cases(f)
    assert len(cases)>0
    _,daily,summary=plan_schedule(total=len(cases))
    base=daily.loc[daily['Fase']=='Ejecución base']
    assert int(base['Casos planeados'].sum())==len(cases)
    assert int(base['Automatizados'].sum())==min(110,len(cases))
