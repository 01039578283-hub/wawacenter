import fs from 'node:fs';
const areas=JSON.parse(fs.readFileSync(new URL('./area-reference.json',import.meta.url),'utf8')).areas;
const mapping=new Map(JSON.parse(fs.readFileSync(new URL('./neighborhood-directory-data.json',import.meta.url),'utf8')).mapping.map(a=>[a.area,a]));
const branches=new Map(JSON.parse(fs.readFileSync(new URL('./branch-directory-data.json',import.meta.url),'utf8')).branches.map(b=>[b.route,b]));
const hub='과목별학원/고등영수학원/index.html',local='과목별학원/고등영수학원/가정동/index.html';
export function assertHighSubjectEntry(html,name){
 const fail=why=>{throw Error(`${name}: high subject entry: ${why}`)};
 if(/^과목별학원\/[^/]+\/index\.html$/.test(name)&&html.includes('<h3>새롬중앙로</h3>'))fail('road name used as municipality');
 if(name!==hub&&name!==local)return;
 if(!html.includes('/assets/high-subject-entry.css'))fail('scoped styles missing');
 if(name===hub){
  if((html.match(/data-high-connection=/g)||[]).length!==areas.length)fail('neighborhood inventory differs');
  if(html.indexOf('id="hub-directory"')>html.indexOf('id="hub-learning-guide"'))fail('region selection buried below study guidance');
  for(const a of areas){
   const b=branches.get(mapping.get(a.slug).branch);
   const grades=s=>a.grades[s].filter(g=>g.startsWith('고')).join('·')||'안내 학년 확인 필요';
   const expected=`<small class="hc-branch" data-high-connection="${a.slug}">${b.name} · 영어 ${grades('영어')} · 수학 ${grades('수학')}</small>`;
   if(!html.includes(expected))fail('incorrect branch or grade for '+a.slug);
  }
 }
 if(name===local){
  const a=areas.find(a=>a.slug==='가정동');
  const block=html.match(/<div class="hc-consult" data-gajeong-consultation="reviewed">[\s\S]*?<\/section>/)?.[0];
  if(!block||!block.includes(a.address)||!block.includes('영어와 수학 모두 고1·고2')||!block.includes('고3 수업 가능 여부는 이 자료에서 확인되지 않습니다'))fail('local facts or uncertainty missing');
  if(!block.includes('상담 대표번호')||!block.includes('href="tel:01068398283"'))fail('central contact attribution missing');
  const branch=mapping.get(a.slug).branch;
  if(!block.includes('href="'+encodeURI(branch)+'#fees"'))fail('wrong fee destination');
 }
}
