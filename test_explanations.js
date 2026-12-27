/* Optional deterministic explanation tests, run with node test_explanations.js. */
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('examples/Exoplanet-Finder-Evidence-Guide.html','utf8');
const snapshot=JSON.parse(html.match(/<script id="replay" type="application\/json">(.*?)<\/script>/s)[1]);
const code=html.split('// BEGIN EVIDENCE EXPLANATIONS (deterministic, no provider)')[1].split('// END EVIDENCE EXPLANATIONS')[0];
const context=vm.createContext({describe:{missing_local_fits:"No score was produced."}});
vm.runInContext(code,context);
let count=0;
function check(name,fn){fn();count++;console.log("PASS",name);}
function known(r){return context.knownExplanation(r).join(" ");}
function candidate(c,r){return context.candidateExplanation(c,r).join(" ");}
check("Known planet catalog separate from CNN",()=>{let msg=known(snapshot['Kepler-10 b'].vet);assert.match(msg,/confirmed planet; the CNN did not supply that confirmation/);assert.match(msg,/0\.615/);});
check("Known eclipse high CNN and independent archive flag",()=>{let msg=known(snapshot['K01177.01'].vet);assert.match(msg,/0\.635/);assert.match(msg,/stellar eclipse/);});
check("Missing cached data not a conclusion",()=>{let msg=known(snapshot['K00831.01'].vet);assert.match(msg,/No model conclusion/);assert.match(msg,/not evidence for or against/);});
const eclipse=snapshot.__precision__['4757331'],planet=snapshot.__precision__['7120108'];
const ec=eclipse.candidates.find(c=>c.vetting?.decision==="likely_false_positive" && c.vetting?.warnings?.includes("Large odd/even depth difference"));
const pc=planet.candidates.find(c=>c.vetting?.decision==="needs_review"&&c.vetting?.features);
check("Real eclipse, negative verdict and diagnostic warning",()=>{assert.ok(ec);const msg=candidate(ec,eclipse);assert.match(msg,/likely false positive/);assert.match(msg,/alternating-depth difference/);assert.match(msg,/does not locate the dimming source/);});
check("Real planet-like but uncertain sample",()=>{assert.ok(pc);const msg=candidate(pc,planet);assert.match(msg,/needs further investigation/);assert.match(msg,/not a calibrated probability/);});
check("CNN-only mode avoids claiming physical checks ran",()=>{const r=snapshot.__blind__['11904151'];assert.match(candidate(r.candidates[0],r),/physical|precision checks were not run/);});
check("Missing evidence and unscored candidate remain inconclusive",()=>{const c={period_days:1,duration_hours:2,depth_ppm:null,bls_depth_snr:2,cnn_score:null,screen_status:"below_screen",vetting:{decision:"needs_review",score:null,warnings:[]}};const msg=candidate(c,{missing_quarters:[{quarter:15}]});assert.match(msg,/did not produce a usable score/);assert.match(msg,/not measured/);assert.match(msg,/Missing quarters: Q15/);});
check("Field guide and four modes embedded",()=>{assert.match(html,/id="guide-panel"/);assert.match(html,/Field guide/);assert.match(html,/mode-guide/);assert.match(html,/Target-pixel difference imaging is planned/);});
check("No active conversational router source",()=>{assert.equal(fs.existsSync('agent_route.py'),false);assert.doesNotMatch(html,/api\.openai\.com|localhost:11434/);});
console.log(count+" explanation checks passed");
