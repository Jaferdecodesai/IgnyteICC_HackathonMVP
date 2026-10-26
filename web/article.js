'use strict';

const articleRoot = document.querySelector('#article');
const escapeHtml = value => String(value ?? '').replace(/[&<>"']/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
const number = value => Number(value || 0).toLocaleString('en-US');

async function approvedImage(athleteId) {
  try {
    const response = await fetch('approved-media.json', {cache:'no-store'});
    if (!response.ok) return null;
    const media = (await response.json())?.[athleteId];
    if (!media || typeof media !== 'object') return null;
    if (!/^approved-media\/(?!.*\.\.)[A-Za-z0-9_/-]+\.(?:jpg|jpeg|png|webp)$/.test(media.src || '')) return null;
    if (!['alt','credit','rights_id','expires_on'].every(key => typeof media[key] === 'string' && media[key].trim())) return null;
    const expiry = Date.parse(`${media.expires_on}T23:59:59Z`);
    if (!/^\d{4}-\d{2}-\d{2}$/.test(media.expires_on) || !Number.isFinite(expiry) || expiry < Date.now()) return null;
    return media;
  } catch (_) {return null;}
}

function articleArtwork(a, media) {
  if (media) return `<figure class="feature-art feature-art-photo"><img src="${escapeHtml(media.src)}" alt="${escapeHtml(media.alt)}"><figcaption class="feature-art-credit">${escapeHtml(media.credit)} · Licence ${escapeHtml(media.rights_id)}</figcaption></figure>`;
  return `<div class="feature-art" role="img" aria-label="Original Boundary cricket-field illustration; not an athlete photograph"><div class="feature-art-grid" aria-hidden="true"><span class="feature-art-ring one"></span><span class="feature-art-ring two"></span><span class="feature-art-pitch"></span><span class="feature-art-ball"></span></div><div class="feature-art-copy"><span class="eyebrow">BEYOND THE SCORE / WOMEN'S CRICKET</span><strong>${a.wickets ? `${number(a.wickets)} wickets` : `${number(a.runs)} runs`}</strong><span>${escapeHtml(a.name)} · ${escapeHtml(a.team)}</span></div><span class="feature-art-credit">Original Boundary illustration · no athlete likeness</span></div>`;
}

function unavailable() {
  articleRoot.innerHTML = '<div class="card empty-state"><div class="empty-symbol" aria-hidden="true">b.</div><h1>Article unavailable.</h1><p>This preview may not be approved, permission may have changed, or this host may not run the Boundary article service.</p><a class="secondary" href="/">Return to Boundary</a></div>';
}

async function openArticle() {
  const id = new URLSearchParams(location.search).get('story');
  if (!/^[0-9a-f]{32}$/.test(id || '')) return unavailable();
  try {
    const response = await fetch(`/api/public/story/${id}`, {headers:{Accept:'application/json'},cache:'no-store'});
    if (!response.ok) return unavailable();
    const {story:s,athlete:a} = await response.json();
    if (!s || !a) return unavailable();
    const date = new Date(s.created_at * 1000).toLocaleDateString('en-GB', {day:'numeric',month:'long',year:'numeric'});
    const source = s.sources?.[0];
    const media = await approvedImage(a.id);
    document.title = `${s.title} — Boundary article preview`;
    articleRoot.innerHTML = `<article class="fan-feature" lang="${escapeHtml(s.language)}" dir="${s.language === 'ar' ? 'rtl' : 'ltr'}">
      <div class="feature-overline"><span>BOUNDARY / WOMEN'S CRICKET</span><span class="badge amber">EDITORIAL DEMONSTRATION</span></div>
      <header class="feature-header"><span class="feature-kicker">THE PERFORMANCE</span><h1>${escapeHtml(s.title)}</h1><p class="feature-dek">${escapeHtml(a.name)} · ${escapeHtml(a.team)} · ${escapeHtml(a.role)}</p><div class="feature-meta"><span>Boundary editorial demo</span><span aria-hidden="true">·</span><time datetime="${new Date(s.created_at * 1000).toISOString().slice(0,10)}">${date}</time><span aria-hidden="true">·</span><span>Fictional exhibition scorecard</span></div></header>
      ${articleArtwork(a, media)}
      <div class="feature-layout"><div class="feature-copy"><span class="eyebrow">MATCH STORY</span><p class="feature-lead">${escapeHtml(s.body)}</p><h2>The numbers behind the story</h2><p>The demonstration scorecard records ${number(a.runs)} runs from ${number(a.balls)} balls and ${number(a.wickets)} wicket${a.wickets === 1 ? '' : 's'} for ${escapeHtml(a.team)}.</p><div class="feature-disclaimer"><strong>About this edition</strong><p>This athlete and match are fictional. This page is a server-hosted preview, not an ICC article or a story sent to fans.</p></div><details class="source-disclosure"><summary>Inspect story evidence · ${s.sources?.length || 0} source</summary><ul><li><strong>${escapeHtml(source?.id)}</strong> · ${escapeHtml(source?.title)}</li></ul></details></div><aside class="feature-aside" aria-label="Performance at a glance"><span class="eyebrow">AT A GLANCE</span><div><strong>${number(a.wickets)}</strong><span>wickets</span></div><div><strong>${number(a.runs)}</strong><span>runs</span></div><div><strong>${number(a.balls)}</strong><span>balls faced</span></div><p>Source: ${escapeHtml(a.source?.id)}</p></aside></div>
    </article>`;
  } catch (_) {unavailable();}
}

openArticle();
