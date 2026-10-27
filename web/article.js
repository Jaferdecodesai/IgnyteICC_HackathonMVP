'use strict';

const articleRoot = document.querySelector('#article');
const escapeHtml = value => String(value ?? '').replace(/[&<>"']/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
const number = value => Number(value || 0).toLocaleString('en-US');

function safeSourceUrl(value) {
  try {
    const url = new URL(value);
    return url.protocol === 'https:' ? url.href : '';
  } catch (_) { return ''; }
}

function articleArtwork(a, media) {
  if (media) return `<figure class="feature-art feature-art-photo"><img src="${escapeHtml(media.src)}" alt="${escapeHtml(media.alt)}"><figcaption class="feature-art-credit">${escapeHtml(media.credit)} · Licence ${escapeHtml(media.rights_id)}</figcaption></figure>`;
  return `<figure class="feature-art anime-art"><img src="fictional-cricketer.png" alt="Original anime-inspired illustration of a fictional adult woman cricketer bowling"><figcaption>Original Boundary fictional character artwork · not an athlete photograph</figcaption></figure>`;
}

function unavailable() {
  articleRoot.innerHTML = '<div class="card empty-state"><div class="empty-symbol" aria-hidden="true">b.</div><h1>Preview unavailable.</h1><p>This draft may be in another browser, withdrawn, or no longer permitted. Demo drafts are stored only in the browser that created them.</p><a class="secondary" href="index.html">Return to Boundary</a></div>';
}

function localSupportingArt(storyId) {
  try {
    const media=JSON.parse(localStorage.getItem('boundary-demo-media-v1')||'{}')[storyId];
    if(media && /^data:image\/(png|jpeg|webp);base64,/.test(media.src) && media.src.length<1500000)return media;
  } catch (_) {}
  return null;
}

function demoArticle(s,a) {
  const date=new Date((s.created_at||Date.now()/1000)*1000).toLocaleDateString('en-GB',{day:'numeric',month:'long',year:'numeric'});
  const paragraphs=s.paragraphs?.length?s.paragraphs:String(s.body||'').split(/\n\s*\n/).filter(Boolean);
  const preview=s.status!=='approved';
  const supporting=localSupportingArt(s.id);
  document.title=`${s.title} — Boundary demo article`;
  document.querySelector('.standalone-top .badge').textContent=preview?'DRAFT PREVIEW':'EDITOR-APPROVED DEMO';
  document.querySelector('.standalone-footer').textContent='Boundary competition prototype · Fictional demonstration data · Not an ICC publication';
  articleRoot.innerHTML=`<article class="fan-feature" lang="${escapeHtml(s.language)}" dir="${s.language==='ar'?'rtl':'ltr'}"><div class="feature-overline"><span>BOUNDARY / WOMEN'S CRICKET</span><span class="badge ${preview?'amber':'green'}">${preview?'UNPUBLISHED DRAFT PREVIEW':'EDITOR-APPROVED DEMO'}</span></div><header class="feature-header"><span class="feature-kicker">THE PERFORMANCE</span><h1>${escapeHtml(s.title)}</h1><p class="feature-dek">${escapeHtml(s.standfirst||`${a.name}'s fictional scorecard invites a closer editorial look.`)}</p><div class="feature-meta"><span>By ${escapeHtml(s.byline||'Boundary demo editor')}</span><span aria-hidden="true">·</span><time datetime="${new Date(s.created_at*1000).toISOString().slice(0,10)}">${date}</time><span aria-hidden="true">·</span><span>Fictional exhibition</span></div></header>${articleArtwork(a,null)}<div class="feature-layout"><div class="feature-copy"><span class="eyebrow">MATCH STORY</span>${paragraphs.map((p,i)=>`<p class="${i?'feature-paragraph':'feature-lead'}">${escapeHtml(p)}</p>`).join('')}${s.section_title?`<h2>${escapeHtml(s.section_title)}</h2>`:''}<p>The fictional scorecard records ${number(a.runs)} runs from ${number(a.balls)} balls and ${number(a.wickets)} wicket${a.wickets===1?'':'s'} for ${escapeHtml(a.team)}. A real edition needs verified match context and editorial review.</p>${s.quote?`<blockquote>${escapeHtml(s.quote)}</blockquote>`:''}${supporting?`<figure class="supporting-art"><img src="${escapeHtml(supporting.src)}" alt="${escapeHtml(supporting.alt)}"><figcaption>${escapeHtml(s.image_caption||'Original editor-uploaded demonstration artwork')}</figcaption></figure>`:''}<div class="feature-disclaimer"><strong>About this edition</strong><p>The athlete, match, audience data and cover character are fictional. ${preview?'This is an unpublished draft preview.':'Approval is only a demo workflow step.'} Nothing has been sent to fans or published by ICC.</p></div><details class="source-disclosure"><summary>Inspect story evidence · ${s.sources?.length||0} source</summary><ul>${(s.sources||[]).map(source=>`<li><strong>${escapeHtml(source.id)}</strong> · ${escapeHtml(source.title)}</li>`).join('')}</ul></details></div><aside class="feature-aside" aria-label="Performance at a glance"><span class="eyebrow">AT A GLANCE</span><div><strong>${number(a.wickets)}</strong><span>wickets</span></div><div><strong>${number(a.runs)}</strong><span>runs</span></div><div><strong>${number(a.balls)}</strong><span>balls faced</span></div><p>Source: ${escapeHtml(a.source?.id)}</p></aside></div><div class="feature-bottom"><div><span class="eyebrow">EDITORIAL STATUS</span><h3>${preview?'Draft for review':'Approved for this demonstration'}</h3><p>Browser preview only; no public distribution, subscription or ICC endorsement.</p></div><a class="secondary" href="index.html">Back to Boundary →</a></div></article>`;
}

function authorizedArticle(s, a, media, date, source) {
  const paragraphs = Array.isArray(s.paragraphs) ? s.paragraphs : [];
  if (!media || !paragraphs.length || !s.standfirst || !s.byline) return unavailable();
  const sourceUrl = safeSourceUrl(source?.url);
  const sourceLink = sourceUrl ? `<a href="${escapeHtml(sourceUrl)}" target="_blank" rel="noopener noreferrer">Open original scorecard</a>` : '';
  document.title = `${s.title} — Boundary`;
  document.querySelector('.standalone-top .badge').textContent = 'BOUNDARY ARTICLE';
  document.querySelector('.standalone-footer').textContent = 'Boundary editorial · Independently produced · Not an ICC publication';
  articleRoot.innerHTML = `<article class="fan-feature" lang="${escapeHtml(s.language)}" dir="${s.language === 'ar' ? 'rtl' : 'ltr'}">
    <div class="feature-overline"><span>BOUNDARY / WOMEN'S CRICKET</span><span class="badge green">EDITOR REVIEWED</span></div>
    <header class="feature-header"><span class="feature-kicker">THE PERFORMANCE</span><h1>${escapeHtml(s.title)}</h1><p class="feature-dek">${escapeHtml(s.standfirst)}</p><div class="feature-meta"><span>By ${escapeHtml(s.byline)}</span><span aria-hidden="true">·</span><time datetime="${new Date(s.created_at * 1000).toISOString().slice(0,10)}">${date}</time><span aria-hidden="true">·</span><span>Boundary editorial</span></div></header>
    ${articleArtwork(a, media)}
    <div class="feature-layout"><div class="feature-copy"><span class="eyebrow">MATCH STORY</span>${paragraphs.map((paragraph, index) => `<p class="${index === 0 ? 'feature-lead' : ''}">${escapeHtml(paragraph)}</p>`).join('')}<div class="feature-disclaimer"><strong>Editorial note</strong><p>Boundary is an independent editorial prototype. This article is not published or endorsed by the ICC. Match facts and image rights are checked against the current release record.</p></div><details class="source-disclosure"><summary>Inspect story evidence · 1 source</summary><ul><li><strong>${escapeHtml(source?.id)}</strong> · ${escapeHtml(source?.title)}${sourceLink ? ` · ${sourceLink}` : ''}</li></ul></details></div><aside class="feature-aside" aria-label="Performance at a glance"><span class="eyebrow">AT A GLANCE</span><div><strong>${number(a.wickets)}</strong><span>wickets</span></div><div><strong>${number(a.runs)}</strong><span>runs</span></div><div><strong>${number(a.balls)}</strong><span>balls faced</span></div><p>Scorecard: ${escapeHtml(a.source?.id)}</p></aside></div>
  </article>`;
}

async function openArticle() {
  const id = new URLSearchParams(location.search).get('story');
  if (!/^[0-9a-f]{32}$/.test(id || '')) return unavailable();
  try {
    const release=await fetch(`/api/public/story/${id}`,{headers:{Accept:'application/json'},cache:'no-store'});
    if(release.ok && (release.headers.get('content-type')||'').includes('application/json')){
      const result=await release.json();
      if(result.kind==='authorized-editorial'){
        const date=new Date(result.story.created_at*1000).toLocaleDateString('en-GB',{day:'numeric',month:'long',year:'numeric'});
        return authorizedArticle(result.story,result.athlete,result.media,date,result.story.sources?.[0]);
      }
    }
  } catch (_) { /* No release service on static hosting. */ }
  try {
    const response=await fetch(`/api/preview/story/${id}`,{headers:{Accept:'application/json'},cache:'no-store'});
    if(response.ok && (response.headers.get('content-type')||'').includes('application/json')) {
      const result=await response.json();
      if(result.kind==='fictional-demo-preview')return demoArticle(result.story,result.athlete);
    }
  } catch (_) { /* Static host or offline file: use this browser's demo store. */ }
  try {
    const result=await window.BoundaryStaticAPI.request(`/api/preview/story/${id}`);
    return demoArticle(result.story,result.athlete);
  } catch (_) {unavailable();}
}

openArticle();
