/* Offline front-end regression: node tests/test_vgov4.js (Node not needed to run app). */
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const root=path.join(__dirname,'../app/web');
const ctx=vm.createContext({console,document:{readyState:'loading',addEventListener(){},getElementById(id){return nodes[id]||(nodes[id]={innerHTML:'',addEventListener(_event,fn){this.click=fn},insertAdjacentHTML(){}})}}});
const nodes={};for(const file of ['app.js','vgov3_base.js','vgov3_pdf.js','vgov3.js','vgov32.js'])vm.runInContext(fs.readFileSync(path.join(root,file),'utf8'),ctx,{filename:file});
vm.runInContext(`
 const synthetic=[];for(let y=2021;y<=2024;y++)for(const date of vg2FullDaySeries(y)){
 if(y===2024&&date>'2024-07-08')break;
 const row={date,type:y===2024&&date>'2024-07-01'?'F':'O',weatherType:'O'};
 NFDR_FIELDS.forEach((k,i)=>row[k]=+date.slice(5,7)*5+i+(y-2020)*2);
 WEATHER_FIELDS.forEach(k=>row[k]=k==='Precip'?.1*(y-2020):10);synthetic.push(row);
 }
 results={daily:synthetic,analysisDate:'2024-07-01',fuel:'Z',selected:[{id:'20503'}]};processResults(results);
 const captured={};vg2Plot=(id,traces,layout)=>{captured[id]={traces,layout}};
 vg3PdfButtons=()=>{};vg4DailyPercentiles('ERC');vg2Precipitation();tabPercentiles();
 `,ctx);
const get=code=>vm.runInContext(code,ctx);
assert.equal(get("captured.dailyPercentileChart.traces.length"),10);
assert.equal(get("captured.dailyPercentileChart.traces[0].y[0]"),7);
assert.equal(get("captured.dailyPercentileChart.traces[5].y[0]"),11);
assert.equal(get("captured.dailyPercentileChart.traces[8].y[0]"),13);
assert.equal(get("captured.dailyPercentileChart.traces[9].y[0]"),null);
assert.equal(get("captured.monthlyPrecip.traces[0].x.join(',')"),'2024,2023,2022,2021,Average');
assert.ok(Math.abs(get("captured.monthlyPrecip.traces[0].y.at(-1)")-6.2)<1e-9);
assert.equal(get("captured.annualPrecip.traces.filter(t=>t.fill==='tonexty').length"),3);
assert.equal(get("captured.annualPrecip.traces.filter(t=>t.visible==='legendonly').length"),3);
assert.match(nodes.tabContent.innerHTML,/97\.1th/);assert.match(nodes.tabContent.innerHTML,/99\.9th/);assert.match(nodes.tabContent.innerHTML,/<th[^>]*>ERC<\/th>/);
get("downloadText=(name,txt)=>{globalThis.downloaded={name,txt}};tabExport();$('friskVariable').value='BI';$('exportFrisk').click()");
assert.equal(get("downloaded.name"),'BI_FRISK_Z.csv');
assert.equal(get("downloaded.txt.split('\\r\\n')[0]"),'Day,2021,2022,2023,2024');
assert.equal(get("downloaded.txt.split('\\r\\n').length"),367);
assert.equal(get("downloaded.txt.split('\\r\\n').at(-1).split(',').at(-1)"),'');
console.log('VGOV4 synthetic chart, precipitation, percentile and FRISK checks passed.');
