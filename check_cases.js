// Run with Node 18+ from the repository root. Exercise the worksheet's actual rules.
const assert = require('node:assert/strict');
const html = require('node:fs').readFileSync('decisions.html','utf8');
const rules = html.split('<script id="rules">')[1].split('</script>')[0];
const {cases, evaluateCase, makePlan} = new Function(rules+';return {cases,evaluateCase,makePlan}')();
const extra = [
 [[1000,100,800,75,0,0],[1000,100,1000,100,0,0],[1000,100,900,100,1,1],[100,0,100,30,0,0]],
 [[12000,7000,2500,9500,1],[12000,7000,5001,13000,0],[12000,7000,5000,12000,0],[12000,7000,-1,9500,0]],
 [[1000,60,2000,140,0],[1000,60,2000,120,1],[1000,60,500,40,1],[1000,60,0,0,1]]
];
cases.forEach((c,i)=>{
 const [a,b,d,bad]=extra[i];
 for(const [v,expected] of [[c.base,true],[c.fix,false],[a,true],[b,true],[d,false]])
   assert.equal(evaluateCase(c,v).held,expected,c.name+' '+v);
 assert.throws(()=>evaluateCase(c,bad));
});
console.log(JSON.stringify(cases.map(makePlan)));
