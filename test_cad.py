import json, subprocess, pytest
from pathlib import Path
ROOT = Path(__file__).resolve().parent
cases = []
def add(label, request, status='ok', names=(), tool='', value=''):
    cases.append(dict(label=label, request=request, status=status, names=list(names), tool=tool, value=value))

for text, names, tool, value in [
    ('把客厅换成木地板',['客厅'],'set_tiling','oak'),
    ('给卫生间铺防滑砖',['卫生间'],'set_tiling','bath'),
    ('主卧室做平顶',['主卧室'],'set_ceiling','flat'),
    ('厨房装铝扣板',['厨房'],'set_ceiling','alu'),
    ('请给卧室和书房铺上木地板',['卧室','书房'],'set_tiling','oak'),
    ('客厅、餐厅做平顶',['客厅','餐厅'],'set_ceiling','flat')]:
    add(text,dict(text=text,repeat=2),names=names,tool=tool,value=value)
for text in ['帮我改一下卧室','铺木地板','阳台铺木地板','车库铺木地板','客厅和车库铺木地板','不要给客厅铺木地板','客厅铺木地板还是防滑砖','全屋换成木地板','客厅和客厅铺木地板']:
    add(text,dict(text=text),'clarify')
def direct(label, tool, args, status, guard=False, names=(), value=''):
    add(label,dict(plan=dict(tool=tool,args=args),guard=guard),status,names,tool,value)
tile='set_tiling'
ceil='set_ceiling'
for label,args,status in [
    ('未知房间',dict(zoneIds=['zone_99'],tiling={}), 'zone_unknown'),
    ('空房间数组',dict(zoneIds=[],tiling={}), 'zone_unknown'),
    ('非法材质',dict(zoneIds=['zone_1'],tiling=dict(surface='bad')), 'surface_unknown'),
    ('非法铺法',dict(zoneIds=['zone_1'],tiling=dict(pattern='bad')), 'pattern_unknown'),
    ('砖长为零',dict(zoneIds=['zone_1'],tiling=dict(length=0)), 'tiling_invalid'),
    ('负砖缝',dict(zoneIds=['zone_1'],tiling=dict(grout=-0.01)), 'tiling_invalid')]:
    direct(label,tile,args,status)
for n in [-0.01,0,2,2.01]:
    valid=0<=n<=2
    direct(f'吊顶下沉 {n} m',ceil,dict(zoneIds=['zone_0'],ceiling=dict(type='flat',drop=n)),'ok' if valid else 'ceiling_invalid',names=['厨房'] if valid else [],value='flat')
rooms=json.loads((ROOT/'rooms.json').read_text(encoding='utf8'))
for guard in (False,True):
    direct('遗漏房间 ID '+('拦截' if guard else '原生对照'),tile,dict(tiling=dict(surface='oak')),'blocked' if guard else 'ok',guard,[] if guard else [r['name'] for r in rooms],'oak')
    direct('房间与楼层 ID 混用 '+('拦截' if guard else '原生对照'),tile,dict(zoneIds=['zone_0','level_1'],tiling=dict(surface='bath')),'blocked' if guard else 'ok',guard,[] if guard else ['厨房'],'bath')

def execute():
    proc=subprocess.run(['node','run.cjs'],cwd=ROOT,input=json.dumps([c['request'] for c in cases]),capture_output=True,encoding='utf8',check=True)
    return json.loads(proc.stdout)

def check(c,r):
    assert r['status']==c['status'],r
    if c['status']!='ok':
        assert r['trace']==[]
        return
    assert r['plan']['tool']==c['tool']
    first,*rest=r['trace']
    assert sorted(first['changed'])==sorted(c['names'])
    assert len(first['updates'])==first['count']==len(c['names'])
    key,attr=('tiling','surface') if c['tool']==tile else ('ceilingStyle','type')
    for update in first['updates']:
        assert list(update['data'])==[key]
        spec=update['data'][key]
        assert spec[attr]==c['value']
        if 'plan' in c['request'] and key=='ceilingStyle':
            assert spec['drop']==c['request']['plan']['args']['ceiling']['drop']
    assert len(rest)==c['request'].get('repeat',1)-1
    for retry in rest:
        assert retry==dict(changed=[],updates=[],count=0)

@pytest.fixture(scope='session')
def results():
    records=execute()
    assert len(records)==len(cases)
    (ROOT/'trace.json').write_text(json.dumps([dict(case=c,actual=r) for c,r in zip(cases,records)],ensure_ascii=False,indent=2),encoding='utf8')
    return records

@pytest.mark.parametrize('i',range(len(cases)))
def test_operation(i,results):
    check(cases[i],results[i])
