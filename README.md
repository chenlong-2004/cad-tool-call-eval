# CAD 工具调用自动化评测

基于 Pascal 编辑器的真实 `set_tiling` 和 `set_ceiling` 操作，对房间范围、参数边界、拒绝执行和重复执行做离线回归。测试使用仓库中三室两厅一卫样本的 10 个房间。29 条用例已运行通过，详见 [报告](report.html)和[逐条记录](trace.json)。

这套程序检查固定中文句式转换后的工具参数和执行结果。它尚未接入在线大模型，也没有验证 MCP 传输或编辑器保存后重新打开的状态。

本地离线运行需要 Node.js 20 和 Python 3.10+。先运行 `python -m pip install pytest`，再运行 `python evaluate.py`。打开 `report.html` 查看结果。命令返回 pytest 退出码，`trace.json` 含每次请求、计划、操作结果、更新补丁及改动房间，`results.xml` 供 CI 读取。附带已构建的 `tools.cjs`，无需安装前端依赖即可运行。

工具来源为 Gitee wujiayinb/pascal-editor 的 67ab221f770453a7e4fb5e0fa258f4cfb500b0fb，保留 Pascal MIT 许可。build.cjs 直接打包 packages/core/src/agent-operations 下的 set-tiling 与 set-ceiling，从 samples/现代红色调施工图 中的三室两厅一卫 house-spec 读取房名与定位点。重建需取得该仓库访问权，运行 npm ci 和 node build.cjs 路径到仓库根目录。重建使用当前目录锁定的依赖，未启动整个编辑器。

run.cjs 适配操作层和房间范围校验。单层房间从空饰面开始，每例重置，重复调用在同一例内累积。未修改编辑器仓库或真实设计文件。规则仅支持固定中文句式，clarify 表示应追问或确认。全屋模式不在当前范围。test_cad.py 的 direct 可注入模型工具参数，guard=False 用于原生对照。添加新场景时同步更新 evaluate.py 中的报告分组及对照用例索引。
