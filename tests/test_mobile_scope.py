from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from qa_engine import TARGET,CORPORATE_TARGET,MOBILE_TARGET,AUTOMATED_TARGET,load_cases,plan_schedule

def test_scope():
    assert (CORPORATE_TARGET,MOBILE_TARGET,TARGET,AUTOMATED_TARGET)==(1758,70,1828,110)

def test_mobile_scope_not_invented():
    root=Path(__file__).resolve().parents[1]
    cases=load_cases(root/'data'/'Plantilla_QA_Planeacion.xlsx')
    assert len(cases)==1758

def test_planning_includes_mobile():
    _,daily,estimate=plan_schedule()
    assert int(daily['Casos planeados'].sum())==TARGET
    assert int(daily['Automatizados'].sum())==110
