// MIT zanmeidalao/bilibili-ai-summary 845f0f6 / CZX2244/dsh-bilibili 42f564f
const LANG_NAME={zh:'中文',en:'英文',other:'其他'};
function pickSubtitle(subs) {
  if (!subs || !subs.length) return null;
  const rank = (s) => {
    const l = String(s.lan || '').toLowerCase();
    if (l === 'ai-zh' || l.startsWith('zh')) return 0; // 中文
    if (l === 'ai-en' || l.startsWith('en')) return 1; // 英文
    return 2; // 其他
  };
  const sorted = subs.slice().sort((a, b) => rank(a) - rank(b));
  const best = sorted[0];
  const r = rank(best);
  return {
    sub: best,
    lang: r === 0 ? LANG_NAME.zh : r === 1 ? LANG_NAME.en : LANG_NAME.other
  };
}
function parseSubtitleBody(body) {
  const segments = [];
  for (const item of Array.isArray(body?.body) ? body.body : []) {
    const text = String(item?.content ?? "").trim();
    if (!text || item.from == null || item.to == null || String(item.from).trim() === "" || String(item.to).trim() === "") continue;
    const start = Number(item.from);
    const end = Number(item.to);
    if (!Number.isFinite(start) || !Number.isFinite(end) || start < 0 || end < start) continue;
    segments.push({ start, end, text });
  }
  segments.sort((a, b) => a.start - b.start);
  return { segments, text: segments.map((item) => item.text).join("\n") };
}
