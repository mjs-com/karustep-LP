// No vendor script is loaded here. Enable transport only after reviewing the issued tags.
export function emit(event, context = {}) {
  const allowed = ['form_type', 'form_id', 'entry_page_key', 'cta_placement', 'article_key', 'error_type'];
  const payload = { event };
  for (const key of allowed) if (typeof context[key] === 'string') payload[key] = context[key];
  window.dataLayer = window.dataLayer || [];
  window.dataLayer.push(payload);
  window.dispatchEvent(new CustomEvent('karustep:measurement', { detail: payload }));
}
export function attribution() {
  const url = new URL(location.href);
  const entries = {
    lp_hero: ['lp', 'hero'], lp_footer: ['lp', 'footer'], lp_sticky: ['lp', 'sticky'],
    lp_contact: ['lp', 'footer'], lp_contact_footer: ['lp', 'footer'], lp_contact_sticky: ['lp', 'sticky'],
    contact_trial: ['contact_page', 'contact_trial'], legacy_contact: ['contact_page', 'unknown'],
    article_end: ['article', 'article_end']
  };
  let campaign = {};
  try { campaign = JSON.parse(sessionStorage.getItem('ks.acquisition') || '{}'); } catch { /* Storage may be unavailable. */ }
  for (const key of ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term', 'gclid', 'gbraid', 'wbraid']) {
    const value = url.searchParams.get(key);
    if (value && value.length <= 200 && /^[a-zA-Z0-9_./~+\-=:%]+$/.test(value)) campaign[key] = value;
  }
  try { sessionStorage.setItem('ks.acquisition', JSON.stringify(campaign)); } catch { /* Receipt remains available in memory. */ }
  const urlEntry = url.searchParams.get('entry') || '';
  const urlArticle = /^[a-z0-9-]{1,80}$/.test(url.searchParams.get('article') || '') ? url.searchParams.get('article') : '';
  let storedEntry = {};
  try { storedEntry = JSON.parse(sessionStorage.getItem('ks.entry') || '{}'); } catch { /* Storage may be unavailable. */ }
  let entry = urlEntry;
  let articleKey = urlArticle;
  if (entries[entry] && entry === 'article_end' && articleKey) {
    // Remember the article landing for the rest of the session; internal pages carry no entry parameters.
    try { sessionStorage.setItem('ks.entry', JSON.stringify({ entry, article_key: articleKey })); } catch { /* Storage may be unavailable. */ }
  } else if (storedEntry.entry === 'article_end' && /^[a-z0-9-]{1,80}$/.test(storedEntry.article_key || '')) {
    entry = 'article_end';
    articleKey = storedEntry.article_key;
  }
  const [entry_page_key, cta_placement] = entries[entry] || ['external', 'unknown'];
  let referrer_host = '';
  try { referrer_host = new URL(document.referrer).hostname; } catch { /* Direct entry. */ }
  return { ...campaign, entry: entries[entry] ? entry : 'unknown', entry_page_key, cta_placement,
    article_key: articleKey || 'none', referrer_host };
}
