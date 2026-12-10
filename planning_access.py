"""Configuración pública de planeación, sin autenticación ni credenciales."""
from __future__ import annotations
from pathlib import Path
import json
from datetime import date

FIELDS = {'target','retest_pct','reserve_days','start_date','uat_confirmed'}

def validate_config(cfg: dict) -> dict:
    if not isinstance(cfg,dict) or set(cfg)!=FIELDS:
        raise ValueError('La configuración debe incluir exactamente: '+', '.join(sorted(FIELDS)))
    if isinstance(cfg['target'],bool) or not isinstance(cfg['target'],int) or not 1<=cfg['target']<=100000:
        raise ValueError('La meta debe ser un entero entre 1 y 100.000')
    if isinstance(cfg['retest_pct'],bool) or not isinstance(cfg['retest_pct'],int) or not 0<=cfg['retest_pct']<=40:
        raise ValueError('El porcentaje de retest debe estar entre 0 y 40')
    if isinstance(cfg['reserve_days'],bool) or not isinstance(cfg['reserve_days'],int) or not 0<=cfg['reserve_days']<=30:
        raise ValueError('Los días de reserva deben estar entre 0 y 30')
    try:date.fromisoformat(cfg['start_date'])
    except (ValueError,TypeError):raise ValueError('Fecha de inicio inválida: usa YYYY-MM-DD')
    if not isinstance(cfg['uat_confirmed'],bool):
        raise ValueError('uat_confirmed debe ser true o false')
    return dict(cfg)

def read_config(path: str|Path) -> dict:
    return validate_config(json.loads(Path(path).read_text(encoding='utf-8')))

def config_as_json(cfg:dict) -> str:
    return json.dumps(validate_config(cfg),indent=2,ensure_ascii=False)+'\n'
