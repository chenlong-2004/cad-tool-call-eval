const fs=require('node:fs'), path=require('node:path')
const root=path.resolve(process.argv[2]||'../pascal')
const src=path.join(root,'packages/core/src/agent-operations')
require("esbuild").buildSync({
 stdin:{contents:'export {setTiling} from "./set-tiling";export {setCeiling} from "./set-ceiling"',resolveDir:src},
 nodePaths:[path.resolve('node_modules')],platform:'node',format:'cjs',bundle:true,outfile:'tools.cjs'
})
const spec=JSON.parse(fs.readFileSync(path.join(root,'samples/现代红色调施工图/现代红色调-平面布置图（三室两厅一卫）.house-spec.json'),'utf8'))
fs.writeFileSync('rooms.json',JSON.stringify(spec.rooms.map(({name,at})=>({name,at})),null,2))
