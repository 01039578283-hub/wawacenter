/** Reproduce only the reviewed public snapshot. No authoring files are served. */
import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {assertTrustedHtml} from './site-trust-check.mjs';
import {assertAreaFacts} from './area-facts-check.mjs';
import {assertImageFlow} from './image-flow-check.mjs';
import {assertLocalCopy} from './local-copy-check.mjs';
import {assertBranchDirectory} from './branch-directory-check.mjs';
import {assertGradeDirectory} from './grade-directory-check.mjs';
import {assertSubjectDirectory} from './subject-directory-check.mjs';
import {assertLearningGuide} from './learning-guide-check.mjs';
import {assertBookLibrary} from './book-library-check.mjs';
import {assertContextualLinks} from './contextual-links-check.mjs';
import {assertSiteShell} from './site-shell-check.mjs';
import {assertTeacherDirectory} from './teacher-directory-check.mjs';
import {assertBranchMap} from './branch-map-check.mjs';
import {assertEducationInfo} from './education-info-check.mjs';
import {assertHomeCoaching} from './home-coaching-check.mjs';
import {assertCurriculum} from './curriculum-check.mjs';
import {assertHomeAccess} from './home-access-check.mjs';
import {assertCrawlReadability} from './crawl-readability-check.mjs';
import {assertBranchRepresentative} from './branch-representative-check.mjs';
import {assertSearchContent} from './search-content-check.mjs';
import {assertKakaoDirections,assertKakaoMapFrame} from './kakao-directions-check.mjs';
import {assertEvidenceContent} from './evidence-content-check.mjs';
import {assertHighSubjectEntry} from './high-subject-entry-check.mjs';
const root=path.dirname(fileURLToPath(import.meta.url));
const output=path.join(root,'.public-release');
const manifest=JSON.parse(fs.readFileSync(path.join(root,'release-public-manifest.json'),'utf8'));
const files=Object.entries(manifest.files);
const selected=new Set(files.map(([name])=>name));
const digest=bytes=>createHash('sha256').update(bytes).digest('hex');
function reviewedBytes(bytes,hash,name) {
  if(digest(bytes)===hash)return true;
  // Git converts working-tree CRLF to LF on Linux. Accept only that reversible
  // text-file representation change; binary assets still require exact bytes.
  if(!/\.(?:html?|css|js|mjs|json|xml|txt|svg|webmanifest)$/i.test(name))return false;
  const lf=bytes.toString('utf8').replaceAll('\r\n','\n');
  if(manifest.textSha256?.[name] && digest(Buffer.from(lf))===manifest.textSha256[name])return true;
  return digest(Buffer.from(lf))===hash||digest(Buffer.from(lf.replaceAll('\n','\r\n')))===hash;
}
if(fs.existsSync(output)) {
  function inspect(dir) {
    for(const entry of fs.readdirSync(dir,{withFileTypes:true})) {
      if(entry.isSymbolicLink()) throw Error('Output symlink is not allowed');
      const full=path.join(dir,entry.name);
      if(entry.isDirectory())inspect(full);
      else if(!selected.has(path.relative(output,full).replaceAll('\\','/')))throw Error('Unexpected existing output '+full);
    }
  }
  inspect(output);
}
let cursor=0;
await Promise.all(Array.from({length:12},async()=>{
  while(cursor<files.length){
    const [name,hash]=files[cursor++];
    const input=path.resolve(root,name),dest=path.resolve(output,name);
    if(!input.startsWith(root+path.sep)||!dest.startsWith(output+path.sep)||name.split('/').some(p=>p.startsWith('.')))throw Error('Unsafe public path '+name);
    if(fs.lstatSync(input).isSymbolicLink())throw Error('Source symlink '+name);
    const bytes=await fs.promises.readFile(input);
    if(!reviewedBytes(bytes,hash,name))throw Error('Reviewed file changed; refresh release manifest: '+name);
    if(name.endsWith('.html')) {
      const html=bytes.toString('utf8');
      assertTrustedHtml(html,name);
      assertAreaFacts(html,name);
      assertImageFlow(html,name);
      assertLocalCopy(html,name);
      assertBranchDirectory(html,name);
      assertGradeDirectory(html,name);
      assertSubjectDirectory(html,name);
      assertLearningGuide(html,name);
      assertBookLibrary(html,name);
      assertContextualLinks(html,name);
      assertSiteShell(html,name);
      assertTeacherDirectory(html,name);
      assertBranchMap(html,name);
      assertEducationInfo(html,name);
      assertHomeCoaching(html,name);
      assertCurriculum(html,name);
      assertHomeAccess(html,name);
      assertCrawlReadability(html,name);
      assertBranchRepresentative(html,name);
      assertSearchContent(html,name);
      assertKakaoDirections(html,name);
      assertEvidenceContent(html,name);
      assertHighSubjectEntry(html,name);
    }
    if(name.startsWith('assets/kakao-maps/')&&name.endsWith('.htm'))assertKakaoMapFrame(bytes.toString('utf8'),name);
    await fs.promises.mkdir(path.dirname(dest),{recursive:true});
    await fs.promises.writeFile(dest,bytes);
  }
}));
console.log(JSON.stringify({publicFiles:files.length,sitemapPages:manifest.sitemapPages,output:'.public-release',privateSourcesIncluded:false}));
