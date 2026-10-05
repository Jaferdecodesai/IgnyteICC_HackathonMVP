'use strict';
(function (global) {
  const STORAGE_KEY = 'boundary-demo-v1';
  const FIXTURES = [
    {id:'amina',name:'Amina Rahman',team:'Harbour XI',role:'All-rounder',runs:68,balls:42,wickets:2,impressions:2400,consent:true,color:'#DDE6D3'},
    {id:'leela',name:'Leela Shah',team:'Desert XI',role:'Bowler',runs:12,balls:10,wickets:4,impressions:1800,consent:true,color:'#F1E4CC'},
    {id:'maya',name:'Maya Fernando',team:'Coastal XI',role:'Batter',runs:82,balls:53,wickets:0,impressions:31000,consent:true,color:'#E4DCEB'},
    {id:'sara',name:'Sara Noor',team:'Valley XI',role:'All-rounder',runs:45,balls:31,wickets:1,impressions:800,consent:true,color:'#D9E8E8'},
    {id:'noura',name:'Noura Khalil',team:'Oasis XI',role:'Bowler',runs:8,balls:9,wickets:3,impressions:900,consent:false,color:'#EEDBD3'},
    {id:'ella',name:'Ella Morgan',team:'Forest XI',role:'Batter',runs:61,balls:46,wickets:0,impressions:18000,consent:true,color:'#E5E5D8'}
  ];
  let memory = null;
  const copy = value => JSON.parse(JSON.stringify(value));
  const uid = () => global.crypto?.randomUUID?.().replaceAll('-','') || `${Date.now().toString(16)}${Math.random().toString(16).slice(2)}`;
  const now = () => Date.now() / 1000;
  const fail = message => { throw new Error(message); };

  function seeded() {
    return {
      athletes: FIXTURES.map(row => ({...copy(row),source:{id:`scorecard-${row.id}`,title:'Fictional exhibition scorecard · 04 Oct 2026'}})),
      stories: [], events: []
    };
  }
  function load() {
    if (memory) return memory;
    try { memory = JSON.parse(global.localStorage?.getItem(STORAGE_KEY)) || seeded(); }
    catch (_) { memory = seeded(); }
    return memory;
  }
  function save(value) {
    memory = value;
    try { global.localStorage?.setItem(STORAGE_KEY, JSON.stringify(value)); } catch (_) {}
    return value;
  }
  function rank(weight = 70, athletes = load().athletes) {
    weight = Number(weight);
    if (!Number.isFinite(weight) || weight < 0 || weight > 100) fail('Coverage weight must be between 0 and 100.');
    const rows = copy(athletes);
    rows.forEach(a => { a.merit = Math.round((a.runs + 20 * a.wickets) * 100) / 100; });
    const totalMerit = rows.reduce((sum,a) => sum + a.merit,0) || 1;
    const totalImpressions = rows.reduce((sum,a) => sum + a.impressions,0) || 1;
    const maxMerit = Math.max(...rows.map(a=>a.merit),1);
    rows.forEach(a => {
      a.share = Math.round(a.impressions / totalImpressions * 10000) / 100;
      a.merit_share = Math.round(a.merit / totalMerit * 10000) / 100;
      a.gap = Math.round((a.merit_share - a.share) * 100) / 100;
      const undercoverage = Math.max(0, 1 - a.share / Math.max(a.merit_share,.01));
      a.priority = Math.round(((1-weight/100)*a.merit/maxMerit*100 + weight*undercoverage) * 10) / 10;
      a.eligible = a.consent;
    });
    rows.sort((a,b) => Number(b.consent)-Number(a.consent) || b.priority-a.priority);
    const imported = rows.some(a => String(a.source?.id).startsWith('import-'));
    return {athletes:rows,coverage:{weight,impressions:totalImpressions,eligible:rows.filter(a=>a.consent).length,formula:'Performance proxy = runs + 20 × wickets. Coverage gap = performance share − impression share. Editorial priority blends normalized performance with relative undercoverage. Consent is a hard gate.',dataset:imported?'Locally imported demonstration data; uploader-provided and unverified.':'Synthetic six-player exhibition; illustrative, not validated fairness measurement.'}};
  }
  function state() {
    const data = load();
    return {...rank(70,data.athletes),stories:copy(data.stories),events:copy(data.events),metrics:{published:data.stories.filter(s=>s.status==='approved').length,fan_actions:data.events.filter(e=>e.type==='fan_action').length},mode:'browser-demo',notice:'Demonstration data only. Stored in this browser; no live model, account or public publishing.'};
  }
  function event(data,type,details={}) { data.events.push({id:uid(),type,timestamp:now(),...details}); }
  function generate(athleteId, language) {
    if (!['en','ar','hi'].includes(language)) fail('Choose English, Arabic or Hindi.');
    const data=load(), a=data.athletes.find(row=>row.id===athleteId);
    if (!a) fail('Athlete not found.');
    if (!a.consent) fail('Story creation is blocked: athlete permission is withdrawn.');
    const imported=String(a.source.id).startsWith('import-');
    const context={
      en: imported?'These locally imported demonstration figures have not been independently verified.':'This is a fictional exhibition scorecard.',
      ar: imported?'هذه بيانات تجريبية مستوردة محلياً ولم يتم التحقق منها بشكل مستقل.':'هذه بيانات مباراة تجريبية خيالية.',
      hi: imported?'ये स्थानीय रूप से आयात किए गए प्रदर्शन आंकड़े हैं, जिनका स्वतंत्र सत्यापन नहीं हुआ है।':'यह एक काल्पनिक प्रदर्शनी मैच का स्कोरकार्ड है।'
    }[language];
    const copyByLanguage={
      en:[`${a.name}: a performance worth discovering`,`${a.name} contributed ${a.runs} runs from ${a.balls} balls and took ${a.wickets} wickets for ${a.team}. ${context} Explore the numbers, learn the game, and follow the next story.`],
      ar:[`${a.name}: أداء يستحق الاهتمام`,`سجلت ${a.name} عدد ${a.runs} من الركضات من ${a.balls} كرة، وأخذت ${a.wickets} ويكيت لصالح فريق ${a.team}. ${context} اكتشفوا تفاصيل الأداء وتعرّفوا على اللعبة وتابعوا القصة التالية.`],
      hi:[`${a.name}: एक प्रदर्शन जिसे जानना चाहिए`,`${a.name} ने ${a.team} के लिए ${a.balls} गेंदों पर ${a.runs} रन बनाए और ${a.wickets} विकेट लिए। ${context} प्रदर्शन को जानें, खेल को समझें और अगली कहानी देखें।`]
    }[language];
    const story={id:uid(),athlete_id:a.id,athlete_name:a.name,language,title:copyByLanguage[0],body:copyByLanguage[1],sources:[copy(a.source)],facts:`${a.runs} runs from ${a.balls} balls; ${a.wickets} wickets.`,status:'draft',mode:'browser-demo template',created_at:now(),trace:[{step:'Consent',status:'passed',detail:'Permission checked against current athlete record.'},{step:'Retrieve',status:'passed',detail:a.source.id},{step:'Compose',status:'passed',detail:`Versioned language template ${language}-v1; numeric facts inserted directly.`},{step:'Review',status:'pending',detail:'Editorial approval required; no external publishing tool.'}]};
    data.stories.push(story);event(data,'draft_created',{story_id:story.id,athlete_id:a.id,language});save(data);return copy(story);
  }
  function approve(storyId) {
    const data=load(), story=data.stories.find(row=>row.id===storyId);
    if (!story) fail('Story not found.');
    const a=data.athletes.find(row=>row.id===story.athlete_id);
    if (!a?.consent || story.status==='withdrawn') fail('Approval blocked: permission was withdrawn. Create a fresh draft after permission is restored.');
    if (story.status!=='approved') {story.status='approved';story.trace[story.trace.length-1]={step:'Review',status:'passed',detail:'Approved by browser-demo demo editor. Available in this browser preview only.'};event(data,'approved',{story_id:story.id});save(data);}
    return copy(story);
  }
  function consent(athleteId, value) {
    if (typeof value!=='boolean') fail('Permission must be true or false.');
    const data=load(), a=data.athletes.find(row=>row.id===athleteId);
    if (!a) fail('Athlete not found.');
    a.consent=value;
    if (!value) data.stories.filter(s=>s.athlete_id===athleteId).forEach(s=>{s.status='withdrawn';});
    event(data,'consent_changed',{athlete_id:athleteId,consent:value});save(data);return state();
  }
  function fanAction(storyId, action) {
    if (!['follow','learn','watch'].includes(action)) fail('Unsupported fan action.');
    const data=load(), story=data.stories.find(row=>row.id===storyId);
    if (!story || story.status!=='approved') fail('Only approved stories accept fan actions.');
    event(data,'fan_action',{story_id:storyId,action});save(data);return {metrics:state().metrics,notice:'Recorded in this browser; no real subscription or ticket transaction.'};
  }
  function importDataset(athletes) {
    if (!Array.isArray(athletes) || athletes.length<2 || athletes.length>100) fail('Import 2–100 athlete records as a JSON array.');
    const ids=new Set();
    const clean=athletes.map(input=>{
      if (!input || typeof input!=='object' || Array.isArray(input)) fail('Each athlete must be an object.');
      const row={};
      ['id','name','team','role'].forEach(key=>{if(typeof input[key]!=='string'||input[key].trim().length<1||input[key].trim().length>80)fail(`Invalid ${key}`);row[key]=input[key].trim();});
      if (!/^[A-Za-z0-9_-]+$/.test(row.id)||ids.has(row.id)) fail('Athlete IDs must be unique letters/numbers/underscores/hyphens.');ids.add(row.id);
      ['runs','balls','wickets','impressions'].forEach(key=>{const max=key==='impressions'?100000000:1000;if(!Number.isInteger(input[key])||input[key]<0||input[key]>max)fail(`Invalid nonnegative integer: ${key}`);row[key]=input[key];});
      if(row.wickets>10)fail('Wickets must be 0–10.');if(typeof input.consent!=='boolean')fail('Consent must be explicit true or false.');
      return {...row,consent:input.consent,color:'#DDE6D3',source:{id:`import-${row.id}`,title:'Locally imported scorecard · uploader-provided, unverified'}};
    });
    const data={athletes:clean,stories:[],events:[]};event(data,'dataset_imported',{count:clean.length});save(data);return state();
  }
  async function request(path, data) {
    const url=new URL(path,'https://boundary.example');
    if (!data && url.pathname==='/api/state') return state();
    if (!data && url.pathname==='/api/rank') return rank(url.searchParams.get('weight') ?? 70);
    if (data && url.pathname==='/api/story') return generate(data.athlete_id,data.language||'en');
    if (data && url.pathname==='/api/approve') return approve(data.story_id);
    if (data && url.pathname==='/api/consent') return consent(data.athlete_id,data.consent);
    if (data && url.pathname==='/api/event') return fanAction(data.story_id,data.action);
    if (data && url.pathname==='/api/reset') {save(seeded());return state();}
    if (data && url.pathname==='/api/import') return importDataset(data.athletes);
    fail('Not found');
  }
  global.BoundaryStaticAPI={request};
})(typeof window==='undefined'?globalThis:window);
