from pathlib import Path
import sys
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from qa_engine import load_cases, metrics, bugs_from_cases
from datetime import date

def test_read_minimal_structure(tmp_path):
    test = pd.DataFrame({
        'Número de caso': [1,2,3,4],
        'Nombre del Caso': ['A','B','C','D'],
        'Módulo':['Login']*4,
        'RESPONSABLE QA':['Nicolas']*4,
        'ESTADO':['EXITOSO','FALLIDO','BLOQUEADO',''],
        'BUGS':['','BUG-7','BUG-7','']
    })
    f=tmp_path/'cases.xlsx'
    with pd.ExcelWriter(f) as w: test.to_excel(w,sheet_name='PLAN GENERAL',index=False)
    cases=load_cases(f)
    m=metrics(cases,date(2026,12,9))
    assert (m['ejecutados'],m['exitosos'],m['fallidos'],m['bloqueados'],m['bugs_unicos'])==(2,1,1,1,1)
    assert len(cases)==4


def test_original_excel_loads():
    f=Path(__file__).resolve().parents[1]/'data'/'Plantilla_QA_Planeacion.xlsx'
    cases=load_cases(f)
    assert len(cases) == len(set(cases['ID de caso']))
    assert len(cases) > 0
    assert set(cases['Estado QA'].unique()).issubset({'Pendiente','Exitoso','Fallido','Bloqueado'})
