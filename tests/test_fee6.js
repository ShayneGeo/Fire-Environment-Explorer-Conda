/* Offline numerical regression tests for FEE 6. Run with Node.js. */
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const ctx=vm.createContext({console,document:{readyState:'loading',addEventListener(){},getElementById(){return null}}});
for(const f of ['app.js','vgov3_base.js','vgov3_pdf.js','vgov3.js','vgov32.js','fee6.js'])vm.runInContext(fs.readFileSync(path.join(__dirname,'../app/web',f),'utf8'),ctx,{filename:f});
const run=s=>vm.runInContext(s,ctx),test=(s,expected)=>assert.deepEqual(JSON.parse(JSON.stringify(run(s))),expected);
test("feeReferenceRange({date:'2020-09-01'},[{periodStart:'2005-01-01'},{periodStart:'2007-08-01'}]).start",2007);
test("feeReferenceRange({date:'2020-09-01',referenceStart:2006,referenceEnd:2026},[]).end",2020);
// A saved single-year range can always be expanded when other years exist.
test("feeReferenceRange({date:'2020-09-01',referenceStart:2019,referenceEnd:2019},[])",{min:2005,max:2020,start:2019,end:2019});
test("feeReferenceRange({date:'2020-09-01',referenceStart:2025,referenceEnd:2026},[])",{min:2005,max:2020,start:2020,end:2020});
test("feeReferenceRange({date:'2010-09-01'},[{periodStart:'2015-01-01'}])",{min:2015,max:2010,start:2015,end:2010});
test("feeReferenceRange({date:'2020-09-01'},[{periodStart:'2020-01-01'}])",{min:2020,max:2020,start:2020,end:2020});
run(`results={analysisDate:'2020-09-01',referenceStart:2007,referenceEnd:2020,daily:[{date:'2006-01-01',type:'O',ERC:999},{date:'2007-01-01',type:'O',ERC:20},{date:'2020-09-01',type:'O',ERC:40},{date:'2020-09-02',type:'O',ERC:999},{date:'2020-08-01',type:'F',ERC:999},{date:'2021-01-01',type:'O',ERC:999}],selected:[],fuel:'Z'};processResults(results)`);
test('results.distributions.ERC',[20,40]);test('results.yearCount',2);
test("feeThresholds('15000, 5000, 5000')",[5000,15000]);test("feeThresholds('abc')",null);
run(`const winds=[{time:'2020-08-01T18:00:00Z',speed:10},{time:'2020-08-01T19:00:00Z',speed:10},{time:'2020-08-02T01:00:00Z',speed:10},{time:'2020-08-03T01:00:00Z',speed:10},{time:'',speed:10}]`);
test("feeFilterWind(winds,{start:13,end:19,offset:-6},'2020-08-02').values.map(x=>x.time)",['2020-08-01T19:00:00Z','2020-08-02T01:00:00Z']);
test("feeFilterWind(winds,{start:22,end:3,offset:0},'2020-08-02').values.length",1);
test("feeWindTime('2020-08-01 19:00:00')===feeWindTime('2020-08-01T19:00:00Z')",true);
run(`const pairs=[{date:'2020-08-01',days:1,growth:5000},{date:'2020-08-02',days:1,growth:15000},{date:'2020-08-03',days:2,growth:20000},{date:'2020-08-04',days:1,growth:-2},{date:'2020-08-05',days:1,growth:18000}];const wx=pairs.map((p,i)=>({date:p.date,type:i===4?'F':'O',BI:20+i*10}));const summary=feeGrowthSummary(pairs,wx,[5000,15000],'2020-08-05')`);
test('summary.counts',[3,2]);test("summary.stats.find(x=>x.key==='BI').thresholds.map(x=>[x.n,x.median])",[[2,25],[1,30]]);
console.log('FEE 6 reference years, UTC wind filters, daily growth threshold tests passed.');

test("feeWindHour(Date.parse('2020-01-01T19:00:00Z'),{basis:'America/Denver'})",12);
test("feeWindHour(Date.parse('2020-07-01T19:00:00Z'),{basis:'America/Denver'})",13);
test("feeWindHour(Date.parse('2020-07-01T19:00:00Z'),{basis:'America/Phoenix'})",12);
test("feeWindHour(Date.parse('2020-07-01T00:00:00Z'),{basis:'UTC'})",0);
test("feeWindHour(Date.parse('2020-07-01T19:00:00Z'),{basis:'local'})",new Date('2020-07-01T19:00:00Z').getHours());
console.log('Named and computer-local time zone/DST tests passed.');
