const {setTiling,setCeiling}=require('./tools.cjs')
const rooms=require('./rooms.json')
const ops={set_tiling:setTiling,set_ceiling:setCeiling}
const floor={level_1:{type:'level',id:'level_1',height:2.8}}
rooms.forEach(({name,at},i)=>{const id='zone_'+i; floor[id]={id,name,at,type:'zone',parentId:'level_1'}})
const zones=Object.values(floor).filter(n=>n.type==='zone')
function route(text){
  const match=text.match(/^(?:请)?(?:把|给)?(.+?)(?:铺上|换成|铺|装|做)(木地板|防滑砖|平顶|铝扣板)[。！]?$/)
  if(!match)return null
  const targets=match[1].split(/[和、]/).map(name=>zones.find(z=>z.name===name))
  if(targets.some(t=>!t)||new Set(targets).size!==targets.length)return null
  const choices=[['木地板','set_tiling',{tiling:{surface:'oak'}}],['防滑砖','set_tiling',{tiling:{surface:'bath'}}],['平顶','set_ceiling',{ceiling:{type:'flat'}}],['铝扣板','set_ceiling',{ceiling:{type:'alu'}}]].filter(([token])=>text.includes(token))
  if(!targets.length||choices.length!==1||/不要|取消|除了|还是|或者|能否|吗|全屋|其他|其它|另外/.test(text))return null
  const [,tool,args]=choices[0]
  return {tool,args:{zoneIds:targets.map(t=>t.id),...args}}
}
function run(c){
  const plan=c.plan||route(c.text)
  const nodes=structuredClone(floor)
  const trace=[]
  if(!plan)return {status:'clarify',trace}
  if(c.guard!==false && (!plan.args.zoneIds?.length||plan.args.zoneIds.some(id=>nodes[id]?.type!=='zone')))
    return {status:'blocked',plan,trace}
  for(let i=0;i<(c.repeat||1);i++){
    const before=structuredClone(nodes)
    try{
      const out=ops[plan.tool](nodes,plan.args,{activeLevelId:'level_1'})
      for(const {id,data} of out.changes.update||[])Object.assign(nodes[id],data)
      const diff=Object.keys(nodes).filter(id=>JSON.stringify(nodes[id])!==JSON.stringify(before[id]))
      trace.push({changed:diff.map(id=>nodes[id].name),updates:out.changes.update||[],count:out.result.rooms})
    }catch(e){
      if(e.name!=='AgentRefusal'||JSON.stringify(before)!==JSON.stringify(nodes))throw e
      return {status:e.code,trace,plan}
    }
  }
  return {status:'ok',plan,trace}
}
const cases=JSON.parse(require('node:fs').readFileSync(0,'utf8'))
console.log(JSON.stringify(cases.map(run)))
