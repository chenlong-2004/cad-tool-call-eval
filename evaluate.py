import json, subprocess, sys, html
from pathlib import Path
import xml.etree.ElementTree as ET
from datetime import datetime
root=Path(__file__).resolve().parent
def evaluate():
    run=subprocess.run([sys.executable,'-m','pytest','-q','test_cad.py','--junitxml=results.xml'],cwd=root)
    suite=ET.parse(root/'results.xml').find('testsuite')
    suite.attrib.pop('hostname',None)
    ET.ElementTree(suite).write(root/'results.xml',encoding='utf-8')
    if run.returncode not in (0,1) or int(suite.get('errors')):
        raise SystemExit('执行异常，请检查 pytest 输出')
    records=json.loads((root/'trace.json').read_text(encoding='utf8'))
    rows=[]
    passed=0
    for i,(record,case) in enumerate(zip(records,suite.findall('testcase'),strict=True)):
        c,r=record['case'],record['actual']
        ok=len(case)==0
        passed+=ok
        diff=' → '.join(str(len(step['changed'])) for step in r['trace']) or '0'
        status=r['status'] if r['status']!='ok' else r['plan']['tool']
        rows.append(f"<tr><td>{i+1:02}</td><td>{html.escape(c['label'])}</td><td>{status}</td><td>{diff}</td><td>{'通过' if ok else '异常'}</td></tr>")
    result=f"""<meta charset=utf-8><title>CAD 智能体工具调用回归</title><style>
@page{{size:A4;margin:16mm 17mm}}body{{font:11pt/1.68 'Microsoft YaHei';color:#193146;margin:0}}h1,h2,b{{color:#09596a}}h1{{font-size:22pt;margin:8px 0}}h2{{font-size:14pt;margin:18px 0 5px}}p{{margin:6px 0}}aside{{background:#e8f4f4;padding:14px 18px;margin:16px 0;print-color-adjust:exact}}table{{border-collapse:collapse;width:100%;font-size:10pt}}td,th{{text-align:left;border-bottom:1px solid #c5d6dc;padding:6px}}th{{background:#e6f4f6}}section{{break-before:page}}section td{{padding:3px 4px;font-size:9pt}}small{{color:#50687b}}</style>
<small>陈隆　 /　 软件测试作品　 /　 Pascal 67ab221　 /　 {suite.get('timestamp')[:10]}</small>
<h1>CAD 智能体工具调用回归报告</h1>
<p>从三室两厅一卫户型提取 10 个房间的名称和定位点，构造单层内存场景。直接执行 Pascal 定制分支的铺装和吊顶操作，比较调用前后的房间字段、更新数量与拒绝码。</p>
<aside><b>{passed} / {len(records)} 项符合预期</b>　　失败或跳过 {len(records)-passed} 项　　pytest 耗时 {suite.get('time')} 秒<br>通过数包含复现原生整层操作的对照用例。中文指令由限定语法解析，本轮覆盖工具执行及调用前校验，未接入在线模型、MCP 传输和编辑器持久化。</aside>
<h2>验收范围</h2><table><tr><th>用例</th><th>场景</th><th>检查方法</th></tr>
<tr><td>01–06</td><td>单房间、多房间与重复执行</td><td>比对目标集合、材质或吊顶类型，重复提交应更新 0 间。</td></tr>
<tr><td>07–15</td><td>信息不足、否定和歧义</td><td>检查是否进入澄清分支，避免发出写入操作。</td></tr>
<tr><td>16–25</td><td>参数与边界</td><td>核对房间 ID、材质、铺法、砖长、砖缝与吊顶下沉边界。</td></tr>
<tr><td>26–29</td><td>调用范围对照</td><td>比较直接调用和启用房间校验后的实际变更数。</td></tr></table>
<h2>风险复现与处置</h2>
<p><b>房间列表遗漏。</b> 假设用户只想改客厅，构造仅携带橡木材质的调用。原生工具支持整层铺装，未传 zoneIds 时更新 {rows_count(records,25)} 个房间。在指定房间模式下，调用前要求显式、非空的房间列表，启用后更新 {rows_count(records,27)} 个房间。</p>
<p><b>楼层与房间 ID 混用。</b> 同时传入厨房和楼层 ID，原生工具仅修改厨房。测试适配层要求所有目标都是房间，混入楼层 ID 时整批拒绝，避免用户误以为全部生效。</p>
<h2>适用范围与后续验收</h2>
<p>当前校验在评测程序内生效。真实智能体仍可能传入格式有效却选错房间的 ID。接入实际模型后，应保留用户原话与工具参数，按人工标注的目标房间集重新计分，并验证保存后重新打开的场景。</p>
<p><small>复跑命令　python evaluate.py　　逐条调用记录　trace.json　　自动化结果　results.xml</small></p>
<section><h2>逐项执行记录</h2><p>变更数表示实测改动的房间数量，箭头右侧为重复执行结果。clarify 表示请求澄清，blocked 表示调用前拦截。</p><table><tr><th>编号</th><th>输入或注入条件</th><th>实际操作或状态</th><th>变更数</th><th>断言</th></tr>{''.join(rows)}</table></section>"""
    (root/'report.html').write_text(result,encoding='utf8')
    return run.returncode

def rows_count(records,index):
    return sum(len(step['changed']) for step in records[index]['actual']['trace'])

if __name__=='__main__':
    sys.exit(evaluate())
