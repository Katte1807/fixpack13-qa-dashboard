"""Motor de métricas y planeación FixPack 13. Sin dependencias de Streamlit."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from collections import defaultdict
import math
import re
import unicodedata
import pandas as pd

# El objetivo se determina en tiempo de ejecución con PLAN GENERAL.
AUTOMATED_TARGET=110
START=date(2026,12,18)  # fecha de referencia: entrega estimada del ambiente UAT
CAPACITY={'Nicolas':15,'Zaira':15,'Julian':15,'Tatiana':15,'Paola':15,'Edgar':15,'Adriana':7}
HOLIDAYS={date(2026,12,8),date(2026,12,25),date(2027,1,1)}
PAOLA_ABSENCES={date(2026,12,3),date(2026,12,7)}
JULIAN_LAST_DAY=date(2026,12,30)  # último día con capacidad, inclusivo
ADRIANA_VAC_START=date(2026,12,23)
ADRIANA_VAC_RETURN=date(2027,1,15)
ADRIANA_FULL_DAYS={date(2026,12,18), date(2026,12,21), date(2026,12,22)}
CHRISTMAS_EVE=date(2026,12,24)
YEAR_END_CLOSURE=date(2026,12,31)
HALF_DAY_CASES=7


def norm(value):
    if pd.isna(value):return ''
    s=str(value).strip()
    return ''.join(c for c in unicodedata.normalize('NFKD',s.casefold()) if not unicodedata.combining(c))


def nonempty(value):
    if pd.isna(value):return ''
    return str(value).strip()


def canonical_person(s):
    key=norm(s)
    return {norm(n):n for n in CAPACITY}.get(key, nonempty(s))


def load_cases(source:Path):
    """Carga TODOS los casos con Numero de caso en PLAN GENERAL.

    La meta del dashboard procede del Excel, sin cortes predefinidos por canal.
    Un caso se cuenta una sola vez por su fila e identificador.
    """
    data = pd.read_excel(source, sheet_name='PLAN GENERAL', dtype=str)
    data.columns = [str(c).strip() for c in data.columns]
    aliases = {
        'Numero de caso': ['numero de caso', 'numero del caso', 'número de caso', 'id caso'],
        'Nombre del Caso': ['nombre del caso', 'nombre de caso', 'caso de prueba'],
        'Modulo': ['modulo', 'módulo'],
        'SubModulo / servicio': ['submodulo / servicio', 'submódulo / servicio', 'submodulo/servicio', 'submodulo', 'servicio'],
        'GHERKIN': ['gherkin'],
        'TIPO DE PRUEBA': ['tipo de prueba'],
        'RESPONSABLE QA': ['responsable qa', 'tester', 'analista qa'],
        'ESTADO': ['estado', 'estado qa', 'resultado'],
        'BUGS': ['bugs', 'bug id', 'defecto'],
        'RESPONSABLE BANCO': ['responsable banco', 'responsable del banco'],
        'RESPONSABLE DF': ['responsable df'],
        'FECHA EJECUCIÓN': ['fecha ejecución', 'fecha de ejecucion', 'fecha de ejecución', 'fecha ejecucion'],
        'OBSERVACIONES ERROR': ['observaciones error', 'observaciones', 'observación del error', 'observaciones del error'],
        'SEVERIDAD': ['severidad'],
        'ESTADO BUG': ['estado bug', 'estado del bug'],
    }
    canonical = {}
    for standard, names in aliases.items():
        candidates = {norm(n) for n in names + [standard]}
        matching = [c for c in data.columns if norm(c) in candidates]
        if matching: canonical[matching[0]] = standard
    data = data.rename(columns=canonical)
    required = ['Numero de caso', 'Nombre del Caso', 'Modulo', 'SubModulo / servicio',
                'GHERKIN', 'TIPO DE PRUEBA', 'RESPONSABLE QA', 'ESTADO', 'BUGS',
                'RESPONSABLE BANCO', 'RESPONSABLE DF']
    # Son obligatorios el número y el estado. Las demás columnas se conservan
    # como opcionales para que el tablero no falle durante la consolidación.
    if 'Numero de caso' not in data:
        raise ValueError('No se encontró la columna Numero de caso en PLAN GENERAL.')
    for col in required + ['FECHA EJECUCIÓN','OBSERVACIONES ERROR','SEVERIDAD','ESTADO BUG']:
        if col not in data.columns: data[col] = pd.NA
    data = data[data['Numero de caso'].notna() & data['Numero de caso'].astype(str).str.strip().ne('')].copy()
    # Sin truncamiento: conservar TODOS los registros válidos del Excel.
    data = data.reset_index(drop=True)
    # Un número de caso identifica un escenario. Evitar doble contabilización.
    data['_caso_key'] = data['Numero de caso'].astype(str).str.strip().str.replace(r'\.0$', '', regex=True)
    data = data.drop_duplicates(subset=['_caso_key'], keep='last').drop(columns=['_caso_key']).reset_index(drop=True)
    for col in required + ['OBSERVACIONES ERROR','SEVERIDAD','ESTADO BUG']:
        data[col] = data[col].map(nonempty)
    data['FECHA EJECUCIÓN'] = pd.to_datetime(data['FECHA EJECUCIÓN'],errors='coerce',dayfirst=True).dt.normalize()
    data['RESPONSABLE QA'] = data['RESPONSABLE QA'].map(canonical_person)
    aliases_states = {'exitoso':'Exitoso','exito':'Exitoso','aprobado':'Exitoso',
                      'fallido':'Fallido','rechazado':'Fallido','bloqueado':'Bloqueado'}
    data['Estado QA'] = data['ESTADO'].map(norm).map(aliases_states).fillna('Pendiente')
    data['Canal'] = data['TIPO DE PRUEBA'].map(norm).apply(lambda x:'Mobile' if x=='mobile' else 'Corporate')
    data.loc[data['Modulo'].map(norm).str.contains(r'movil|mobile', regex=True,na=False),'Canal']='Mobile'
    data['Tipo QA'] = data['TIPO DE PRUEBA'].map(norm).map({
        'funcional':'Funcional','upf':'UPF','batch':'BATCH','bathc':'BATCH',
        'automatizacion':'Automatizado','automatizado':'Automatizado', 'mobile':'Mobile (por clasificar)'
    }).fillna('Sin clasificar')
    data['ID de caso'] = data['Numero de caso'].astype(str).str.replace(r'\.0$','',regex=True)
    return data


def bugs_from_cases(cases):
    records=[]
    for _,row in cases.iterrows():
        raw=row['BUGS']
        if not raw:continue
        ids=[s.strip().upper() for s in re.split(r'[,;\n]+',raw) if s.strip()]
        for bug in set(ids):
            records.append({'Bug ID':bug,'Caso':row['ID de caso'],'Modulo':row['Modulo'],
                'Estado QA':row['Estado QA'],'Severidad':row['SEVERIDAD'],
                'Estado bug':row['ESTADO BUG'],'Banco':row['RESPONSABLE BANCO'],
                'DF':row['RESPONSABLE DF'],'Observación':row['OBSERVACIONES ERROR']})
    raw=pd.DataFrame(records)
    if raw.empty:return raw,pd.DataFrame(columns=['Bug ID','Casos afectados','Bloqueados','Fallidos','Módulos afectados'])
    gb=raw.groupby('Bug ID')
    agg=gb.agg(**{'Casos afectados':('Caso','nunique'),
                   'Bloqueados':('Estado QA',lambda x:int((x=='Bloqueado').sum())),
                   'Fallidos':('Estado QA',lambda x:int((x=='Fallido').sum())),
                   'Módulos afectados':('Modulo',lambda x:', '.join(sorted(set(x))))}).reset_index()
    return raw,agg.sort_values(['Bloqueados','Casos afectados'],ascending=False)


def metrics(cases,cut:date,objective:int|None=None):
    if objective is None: objective=len(cases)
    state=cases['Estado QA'];dt=cases['FECHA EJECUCIÓN']
    effective=dt.isna() | dt.le(pd.Timestamp(cut))
    success=int((state.eq('Exitoso') & effective).sum())
    failed=int((state.eq('Fallido') & effective).sum())
    blocked=int((state.eq('Bloqueado') & effective).sum())
    executed=success+failed
    raw_bugs,bug_summary=bugs_from_cases(cases[effective])
    issue=cases[effective & state.isin(['Fallido','Bloqueado'])]
    return {'objetivo':objective,'inventario_actual':len(cases),'ejecutados':executed,'exitosos':success,
      'fallidos':failed,'bloqueados':blocked,'pendientes_objetivo':max(0,objective-executed-blocked),
      'avance_pct':100*executed/objective if objective else 0,
      'efectividad_pct':100*success/executed if executed else None,
      'bugs_unicos':len(bug_summary),'incidencias_sin_bug':int(issue['BUGS'].eq('').sum()),
      'resultados_sin_fecha':int((state.isin(['Exitoso','Fallido']) & dt.isna()).sum()),
      'resultado_futuro':int((state.isin(['Exitoso','Fallido']) & dt.gt(pd.Timestamp(cut))).sum()),
      'sin_responsable':int(cases['RESPONSABLE QA'].eq('').sum()),
      'automatizados_en_fuente':int(cases['Tipo QA'].eq('Automatizado').sum()),
      'duplicados':int(cases['ID de caso'].duplicated().sum())}


def is_workday(day:date):
    """Jornada hábil: no fines de semana, festivos configurados ni cierre del 31/12."""
    return day.weekday()<5 and day not in HOLIDAYS and day!=YEAR_END_CLOSURE


def capacity_for_person(person:str, day:date)->int:
    """Capacidad por persona y fecha; la ausencia prevalece sobre la media jornada."""
    if not is_workday(day):
        return 0
    if person=='Paola' and day in PAOLA_ABSENCES:
        return 0
    if person=='Julian' and day>JULIAN_LAST_DAY:
        return 0
    if person=='Adriana':
        if ADRIANA_VAC_START<=day<ADRIANA_VAC_RETURN:
            return 0
        capacity=15 if day in ADRIANA_FULL_DAYS else 7
    else:
        capacity=CAPACITY[person]
    # 24 de diciembre: todo integrante presente ejecuta como máximo 7 casos.
    if day==CHRISTMAS_EVE:
        capacity=min(capacity,HALF_DAY_CASES)
    return capacity


def plan_schedule(start=START,total=None,automation=AUTOMATED_TARGET,retest_pct=.2,reserve_days=3):
    if total is None: raise ValueError("Debes indicar el total leído desde PLAN GENERAL")
    """Planeación equilibrada; los analistas se apoyan al terminar su cola.
    Automatización Nicolás en el primer día hábil; 15 manuales desde el segundo.
    """
    left_manual=max(0,int(total)-min(int(total),int(automation)))
    auto=min(int(total),int(automation))
    left_retest=math.ceil(left_manual*retest_pct)
    phase='Ejecución base';buffer=int(reserve_days);d=start;workday=0;rows=[]
    for _ in range(1800):
        if not is_workday(d):d+=timedelta(days=1);continue
        workday+=1
        for person,cap_base in CAPACITY.items():
            cap=capacity_for_person(person,d)
            automated=auto if workday==1 and person=='Nicolas' else 0
            if automated:cap=0
            manual=retest=0
            if phase=='Ejecución base':
                manual=min(cap,left_manual);left_manual-=manual
            elif phase=='Retests':
                retest=min(cap,left_retest);left_retest-=retest
            rows.append({'Fecha':pd.Timestamp(d),'Día hábil':workday,'Fase':phase,'Tester':person,
                         'Casos planeados':manual+automated,'Manuales':manual,'Automatizados':automated,
                         'Retests':retest,'Capacidad disponible':cap})
        if phase=='Ejecución base' and left_manual==0:phase='Retests' if left_retest else 'Reserva por defectos'
        elif phase=='Retests' and left_retest==0:phase='Reserva por defectos'
        elif phase=='Reserva por defectos':
            buffer-=1
            if buffer<=0:break
        d+=timedelta(days=1)
    schedule=pd.DataFrame(rows)
    daily=schedule.groupby(['Fecha','Día hábil','Fase'],as_index=False)[['Casos planeados','Manuales','Automatizados','Retests']].sum()
    daily['Esperado acumulado']=daily['Casos planeados'].cumsum()
    base=daily[daily['Fase']=='Ejecución base']
    return schedule,daily,{'fecha_inicio':start,'fin_base':base['Fecha'].max().date(),'fin_total':daily['Fecha'].max().date(),
        'dias_base':len(base),'dias_retest':int((daily['Fase']=='Retests').sum()),
        'dias_reserva':int((daily['Fase']=='Reserva por defectos').sum()),
        'dias_totales':len(daily),'retests_estimados':math.ceil((total-automation)*retest_pct)}


def daily_tracking(cases,daily,cut):
    valid=cases['FECHA EJECUCIÓN'].notna() & cases['FECHA EJECUCIÓN'].le(pd.Timestamp(cut)) & cases['Estado QA'].isin(['Exitoso','Fallido'])
    observed=cases[valid].groupby('FECHA EJECUCIÓN')['Estado QA'].value_counts().unstack(fill_value=0)
    for col in ['Exitoso','Fallido']:
        if col not in observed:observed[col]=0
    base=daily[daily['Fase']=='Ejecución base'].set_index('Fecha')[['Casos planeados']]
    dates=base.index.union(observed.index).sort_values()
    output=pd.DataFrame(index=dates).join(base).join(observed[['Exitoso','Fallido']]).fillna(0)
    output=output.loc[output.index<=pd.Timestamp(cut)]
    output['Ejecutados']=output['Exitoso']+output['Fallido']
    output['Plan acumulado']=output['Casos planeados'].cumsum()
    output['Real acumulado']=output['Ejecutados'].cumsum()
    output['Brecha acumulada']=output['Real acumulado']-output['Plan acumulado']
    output['Cumplimiento diario %']=(100*output['Ejecutados']/output['Casos planeados'].replace(0,float('nan'))).fillna(0)
    return output.reset_index().rename(columns={'index':'Fecha','Casos planeados':'Planeado','Exitoso':'Exitosos','Fallido':'Fallidos'})
