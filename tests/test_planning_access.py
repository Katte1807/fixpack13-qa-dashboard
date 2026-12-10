from pathlib import Path
import sys, json
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from planning_access import read_config,validate_config,config_as_json

BASE = Path(__file__).resolve().parents[1]/'data'/'plan_config.json'

def test_baseline():
    cfg=read_config(BASE)
    assert cfg['target']>0  # El objetivo real procede siempre del Excel
    assert cfg['start_date']=='2026-12-21'
    assert cfg['retest_pct']==20

def test_invalid_edition():
    cfg=read_config(BASE)
    cfg['target']=-1
    with pytest.raises(ValueError):validate_config(cfg)

def test_config_json_roundtrip():
    cfg=read_config(BASE)
    cfg['start_date']='2027-01-04'
    assert json.loads(config_as_json(cfg))==cfg
