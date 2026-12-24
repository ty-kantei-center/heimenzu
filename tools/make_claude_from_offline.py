# オフライン版（かんたん平面図.html）から、Claudeの中で動く「AI付き」版を作る
import json, sys
OFF, OUT = sys.argv[1], sys.argv[2]
s = open(OFF).read()
def rep(a, b, cnt=1):
    global s
    assert s.count(a) == cnt, (s.count(a), a[:70]); s = s.replace(a, b)
lib = open('/tmp/jspdf/package/dist/jspdf.umd.min.js').read().replace('</script', '<\\/script')
pj = open('/tmp/pdfjs/package/build/pdf.min.js').read().replace('</script', '<\\/script')
pw = open('/tmp/pdfjs/package/build/pdf.worker.min.js').read().replace('</script', '<\\/script')
rep('<script>' + lib + '</script>', '<script defer src="https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js"></script>')
rep('<script>' + pj + '</script>\n<script type="text/plain" id="pdfw">' + pw + '</script>\n', '')
rep('<title>かんたん平面図</title>', '<title>かんたん平面図（AI付き）</title>')

# ---- Claudeの中：上書き保存はできないので、保存は「ダウンロード」（保存先の確認）
rep("const EXT = '.heimen', canFS = 'showOpenFilePicker' in window && 'showSaveFilePicker' in window;", "const EXT = '.heimen', canFS = false;   // Claudeの中ではファイルの上書きができない")
rep("function downloadBlob(blob, name) { const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000); }",
    "async function downloadBlob(blob, name) { let dl = null; try { dl = await claude.use('downloads'); } catch {} if (!dl) throw new Error('この画面ではファイルを保存できません'); await dl.save({filename: name, data: blob}); }")
rep("const name = safeName(doc.name) + EXT; downloadBlob(new Blob([serialize()], {type: 'application/json'}), name); fileName = name;\n      toast('ダウンロードフォルダに保存しました。案件フォルダへ移してください');",
    "const name = safeName(doc.name) + EXT; await downloadBlob(new Blob([serialize()], {type: 'application/json'}), name); fileName = name;\n      toast('保存しました。ダウンロードしたファイルを案件フォルダに入れてください');")
rep("    if (err && err.name === 'AbortError') return false;\n    toast('保存できませんでした",
    "    if (err && (err.name === 'AbortError' || err.code === 'declined')) return false;\n    toast('保存できませんでした")
rep("} else { downloadBlob(blob, fname); msg.textContent = 'ダウンロードフォルダに保存しました。'; }", "} else { await downloadBlob(blob, fname); msg.textContent = '保存しました。'; }")
rep("    if (it.getAsFileSystemHandle) {", "    if (false && it.getAsFileSystemHandle) {")
rep("$('#plist').innerHTML = '<div class=\"store warn\">このブラウザでは「上書き保存」と「最近使ったファイル」が使えません。保存するとダウンロードフォルダに入ります。Microsoft Edge か Google Chrome で開くのがおすすめです。</div>'; return;",
    "$('#plist').innerHTML = '<div class=\"store\">Claudeの中では、保存するたびにファイルのダウンロードになります（上書き保存はできません）。保存したファイルを案件フォルダに入れてください。共有フォルダのオフライン版でも、同じファイルを開けます。</div>'; return;")

# ---- AIに頼む（Claude に図面を描いてもらう・直してもらう）
spec = open('docs/ai_spec.md').read(); rules = open('docs/ai_rules.md').read()
rep('    <button class="hbtn" id="bSave"', '    <button class="hbtn pri" id="bAI" title="AIに図面を描いてもらう・直してもらう" style="background:#7c3aed;border-color:#7c3aed">✨<span class="lbl">AIに頼む</span></button>\n    <button class="hbtn" id="bSave"')
rep('#zoomBox button.on{', '''#aiBox{position:fixed;right:0;top:52px;bottom:30px;width:360px;background:#fff;border-left:1px solid var(--bd);box-shadow:-6px 0 20px rgba(0,0,0,.08);z-index:26;display:none;flex-direction:column}
#aiBox.show{display:flex}
#aiBox .ah{padding:10px 14px;border-bottom:1px solid var(--bd);display:flex;align-items:center;justify-content:space-between}
#aiLog{flex:1;overflow-y:auto;padding:10px 12px;display:flex;flex-direction:column;gap:8px;font-size:13px;line-height:1.6}
.am{padding:8px 10px;border-radius:10px;white-space:pre-wrap;word-break:break-word}
.am.u{background:#ede9fe;align-self:flex-end;max-width:90%}
.am.a{background:#f6f8fa}
.am.e{background:#fff1f2;color:#9f1239}
#aiForm{border-top:1px solid var(--bd);padding:10px 12px;display:flex;flex-direction:column;gap:8px}
#aiText{border:1px solid var(--bd);border-radius:8px;padding:8px 10px;font:inherit;font-size:14px;resize:vertical;min-height:64px}
#aiThumbs{display:flex;gap:6px;flex-wrap:wrap}
#aiThumbs div{position:relative}
#aiThumbs img{width:56px;height:56px;object-fit:cover;border-radius:6px;border:1px solid var(--bd)}
#aiThumbs button{position:absolute;top:-6px;right:-6px;width:20px;height:20px;border-radius:50%;border:0;background:#111;color:#fff;font-size:12px;line-height:20px;padding:0}
.aiq{display:flex;flex-wrap:wrap;gap:4px}
.aiq button{border:1px solid var(--bd);background:#fff;border-radius:14px;padding:3px 9px;font-size:12px}
@media (max-width:760px){#aiBox{left:0;width:auto;top:auto;bottom:84px;max-height:70vh;border-left:0;border-top:1px solid var(--bd);border-radius:14px 14px 0 0}}
#zoomBox button.on{''')
rep('<div id="toast"></div>', '''<div id="aiBox">
  <div class="ah"><b>✨ AIに頼む</b><button class="hbtn" id="aiClose">閉じる</button></div>
  <div id="aiLog"><div class="am a">図面の写真やPDFを付けて「1階を描いて」と頼んだり、「洋室の窓を引違い窓にして」のように直してほしい所を書いたりできます。結果は編集画面にすぐ反映され、「元に戻す」で戻せます。</div></div>
  <div id="aiForm">
    <div class="aiq"><button data-q="添付した図面から、平面図を描いてください。">図面から描く</button><button data-q="添付した図面の1階だけを描いてください。">1階だけ描く</button><button data-q="今の図面の床面積を、添付した図面の面積と比べて確認してください。図面は変えないでください。">面積を確認</button></div>
    <div id="aiThumbs"></div>
    <label id="aiUnderL" style="display:none;font-size:12px;gap:6px;align-items:center"><input type="checkbox" id="aiUnder"> いま敷いている下絵もいっしょに見せる</label>
    <textarea id="aiText" placeholder="例：添付の図面から1階を描いて／浴室のドアを折戸にして"></textarea>
    <div style="display:flex;gap:8px;align-items:center">
      <button class="hbtn" id="aiAttach">📎 写真・PDF</button>
      <span style="flex:1;font-size:11px;color:var(--mu)" id="aiStatus"></span>
      <button class="hbtn pri" id="aiSend" style="background:#7c3aed;border-color:#7c3aed">送る</button>
    </div>
    <input type="file" id="aiFile" accept="image/*,application/pdf,.pdf" multiple style="display:none">
  </div>
</div>
<div id="toast"></div>''')
ai_js = r'''
/* ---------------- AIに頼む（Claudeが図面を描く・直す） ---------------- */
const AI_SPEC = __SPEC__, AI_RULES = __RULES__;
const AI_TYPES = ['room','wall','arc','part','text','roof','water','wline','shape'];
let aiFiles = [], aiHist = [], aiCtl = null, aiBusy = false;
function aiMsg(cls, text) { const d = document.createElement('div'); d.className = 'am ' + cls; d.textContent = text; $('#aiLog').appendChild(d); $('#aiLog').scrollTop = 1e9; return d; }
function aiOpen() {
  $('#aiBox').classList.add('show');
  $('#aiUnderL').style.display = under[floor] ? 'flex' : 'none';
  setTimeout(() => $('#aiText').focus(), 50);
}
$('#bAI').onclick = () => { if ($('#aiBox').classList.contains('show')) $('#aiBox').classList.remove('show'); else aiOpen(); };
$('#aiClose').onclick = () => $('#aiBox').classList.remove('show');
$('#aiAttach').onclick = () => $('#aiFile').click();
document.querySelectorAll('.aiq button').forEach(b => b.onclick = () => { $('#aiText').value = b.dataset.q; $('#aiText').focus(); });
function renderThumbs() {
  $('#aiThumbs').innerHTML = '';
  aiFiles.forEach((f, i) => { const w = document.createElement('div'), im = document.createElement('img'), x = document.createElement('button'); im.src = f.url; im.title = f.name; x.textContent = '×'; x.onclick = () => { URL.revokeObjectURL(f.url); aiFiles.splice(i, 1); renderThumbs(); }; w.append(im, x); $('#aiThumbs').appendChild(w); });
}
async function canvasBlob(c) { return await new Promise(res => c.toBlob(res, 'image/jpeg', .9)); }
$('#aiFile').addEventListener('change', async e => {
  const files = [...e.target.files]; e.target.value = '';
  for (const f of files) {
    try {
      if (/pdf$/i.test(f.type) || /\.pdf$/i.test(f.name)) {
        $('#aiStatus').textContent = 'PDFを読み込んでいます…';
        const lib = await getPdfjs(), pdf = await lib.getDocument({data: new Uint8Array(await f.arrayBuffer())}).promise;
        for (let n = 1; n <= Math.min(pdf.numPages, 6); n++) {
          const page = await pdf.getPage(n), v0 = page.getViewport({scale: 1}), k = 2000 / Math.max(v0.width, v0.height), vp = page.getViewport({scale: k});
          const c = document.createElement('canvas'); c.width = Math.round(vp.width); c.height = Math.round(vp.height);
          const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height); await page.render({canvasContext: g, viewport: vp}).promise;
          const b = await canvasBlob(c); aiFiles.push({blob: b, url: URL.createObjectURL(b), name: `${f.name}（${n}ページ）`});
        }
        if (pdf.numPages > 6) toast('PDFは最初の6ページまで送ります');
      } else aiFiles.push({blob: f, url: URL.createObjectURL(f), name: f.name});
    } catch (err) { toast('読み込めませんでした：' + f.name); }
  }
  $('#aiStatus').textContent = ''; renderThumbs();
});
function aiPlanJSON() {
  const r = v => typeof v === 'number' ? Math.round(v * 10) / 10 : v;
  const fl = {}; ['1', '2'].forEach(f => fl[f] = doc.plan.floors[f].map(it => JSON.parse(JSON.stringify(it, (k, v) => r(v)))));
  return JSON.stringify({house: doc.plan.house || '', grid: gridU(), floors: fl});
}
function aiParse(text) {
  let t = text.trim(); const m = t.match(/```(?:json)?\s*([\s\S]*?)```/); if (m) t = m[1];
  const a = t.indexOf('{'), b = t.lastIndexOf('}'); if (a < 0 || b < a) throw new Error('答えの形が読めませんでした');
  return JSON.parse(t.slice(a, b + 1));
}
function aiClean(arr) {
  if (!Array.isArray(arr)) throw new Error('図面の形が正しくありません');
  const seen = new Set(), out = [];
  for (const it of arr) {
    if (!it || typeof it !== 'object' || !AI_TYPES.includes(it.t)) continue;
    if (it.t === 'part' && !PARTS[it.k]) continue;
    const c = {...it};
    if (!c.id || seen.has(String(c.id))) c.id = uid(); c.id = String(c.id); seen.add(c.id);
    for (const k of ['x','y','w','h','d','x1','y1','x2','y2','r','b','size','lw','n','sw','tr','cw','pd','rad']) if (k in c) { const v = Number(c[k]); if (isFinite(v)) c[k] = v; else delete c[k]; }
    if (c.t === 'part') { const P = PARTS[c.k]; if (!(c.w > 0)) c.w = P.w; if (P.d && !(c.d > 0)) c.d = P.d; c.r = ((Math.round((c.r || 0)) % 360) + 360) % 360; c.f = !!c.f; }
    if (c.t === 'room') { if (!(c.w > 0 && c.h > 0)) continue; c.name = String(c.name || ''); }
    if (c.t === 'text') c.text = String(c.text || ''), c.size = c.size || 250;
    if (c.pts) c.pts = c.pts.filter(p => Array.isArray(p) && p.length >= 2).map(p => [Number(p[0]), Number(p[1])]);
    out.push(c);
  }
  return out;
}
$('#aiSend').onclick = async () => {
  if (aiBusy) { aiCtl && aiCtl.abort(); return; }
  const req = $('#aiText').value.trim();
  if (!req) { toast('頼みたいことを書いてください'); return; }
  let sample = null; try { sample = await claude.use('sample'); } catch {}
  if (!sample) { aiMsg('e', 'この画面ではAIを使えません。claude.ai の中でこのページを開いてください。'); return; }
  const imgs = aiFiles.map(f => f.blob);
  if ($('#aiUnder').checked && under[floor]) { try { imgs.push(await (await fetch(under[floor].src)).blob()); } catch {} }
  let lim = null; try { lim = await sample.limits(); } catch {}
  if (imgs.length && !(lim && lim.images)) { aiMsg('e', 'この画面では画像を送れません。'); return; }
  if (lim && lim.images && imgs.length > lim.images.maxCount) { aiMsg('e', `画像は一度に${lim.images.maxCount}枚までです。減らしてください。`); return; }
  aiMsg('u', req + (imgs.length ? `\n（画像 ${imgs.length}枚）` : ''));
  const hist = aiHist.slice(-6).map((h, i) => `${i + 1}. 依頼：${h.req}\n   結果：${h.msg}`).join('\n');
  const prompt = [
    '# 役割\nあなたは損害保険の調査会社で、保険会社に提出する損害調査報告書用の「平面図」を作るアシスタントです。「かんたん平面図」アプリの図面データ(JSON)を作成・修正します。利用者は作図の専門家ではないので、説明はやさしい日本語にします。',
    '# データ形式\n' + AI_SPEC, '# 作図のルール\n' + AI_RULES,
    '# 今の図面（JSON）\n' + aiPlanJSON(), `# 利用者がいま見ている階\n${floor}階`,
    hist ? '# これまでのやりとり（古い順）\n' + hist : '',
    imgs.length ? `# 添付画像\n${imgs.length}枚の画像があります（図面の写真やPDFのページ、下絵）。複数ページの場合は平面図のページを自分で探してください。` : '',
    '# 今回の依頼\n' + req,
    '# 出力（JSONだけを返す）\n{"message": "やさしい日本語で、何をしたか・推定した箇所・判別できなかった箇所を短い箇条書きで", "floors": {"1": [...]}, "house": "（変えるときだけ）"}\n- floors には変更した階だけを入れ、その階の要素を全部（変えない要素も id ごとそのまま）入れる。\n- 図面を変えない依頼（質問・確認）なら floors は {} にする。\n- 数値は mm。JSON以外の文章は書かない。'
  ].filter(Boolean).join('\n\n');
  aiBusy = true; aiCtl = new AbortController();
  $('#aiSend').textContent = '止める'; $('#aiText').value = '';
  const wait = aiMsg('a', imgs.length ? '図面を読み取っています…（1〜2分かかることがあります）' : '考えています…');
  try {
    const res = await sample(prompt, {images: imgs.length ? imgs : undefined, modelTier: imgs.length ? 'complex' : 'default', cache: false, signal: aiCtl.signal,
      onText: ({text}) => { wait.textContent = `図面を書いています…（${text.length.toLocaleString()}文字）`; }});
    if (res.truncated) throw new Error('答えが長すぎて途中で切れました。「1階だけ」のように分けて頼んでください');
    const out = aiParse(res.text);
    const fl = out.floors && typeof out.floors === 'object' ? out.floors : {};
    const changed = [];
    for (const f of ['1', '2']) if (Array.isArray(fl[f])) { doc.plan.floors[f] = aiClean(fl[f]); changed.push(f + '階'); }
    if (typeof out.house === 'string' && out.house.trim()) doc.plan.house = out.house.trim();
    wait.remove();
    aiMsg('a', (out.message ? String(out.message) : '終わりました。') + (changed.length ? `\n\n（${changed.join('・')}を書き換えました。「元に戻す」で戻せます）` : ''));
    aiHist.push({req, msg: String(out.message || '').slice(0, 400)});
    if (changed.length) {
      selId = null; clearMulti(); commit(); renderPanel();
      if (!changed.includes(floor + '階')) { floor = changed[0][0]; document.querySelectorAll('#floorTabs button').forEach(x => x.classList.toggle('on', x.dataset.f === floor)); }
      fitView(); updateStatus();
    }
    aiFiles.forEach(f => URL.revokeObjectURL(f.url)); aiFiles = []; renderThumbs(); $('#aiUnder').checked = false;
  } catch (e) {
    wait.remove();
    const code = e && e.code;
    aiMsg('e', code === 'cancelled' ? '止めました。' : code === 'not_granted' ? 'AIの利用が許可されませんでした。' : code === 'rate_limited' ? 'いまは混み合っているか、利用の上限に達しています。少し時間をおいてください。' : code === 'image_rejected' ? '画像を読み込めませんでした。別の写真で試してください。' : code === 'refused' ? 'この依頼にはお答えできませんでした。書き方を変えてみてください。' : 'うまくいきませんでした：' + ((e && (e.message || code)) || 'エラー'));
  } finally { aiBusy = false; $('#aiSend').textContent = '送る'; }
};
$('#aiText').addEventListener('keydown', e => { if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); $('#aiSend').click(); } });
'''.replace('__SPEC__', json.dumps(spec, ensure_ascii=False).replace('</', '<\\/')).replace('__RULES__', json.dumps(rules, ensure_ascii=False).replace('</', '<\\/'))
rep("/* ---------------- 起動 ---------------- */", ai_js + "\n/* ---------------- 起動 ---------------- */")
rep('      <li>「図形」から', '      <li>右上の<b>「✨AIに頼む」</b>で、図面の写真やPDFを付けて描いてもらったり、直してほしい所を書いて直してもらったりできます（Claudeの利用分を使います）。</li>\n      <li>「図形」から')
rep("  const L = items(), r = cv.getBoundingClientRect();", "  const L = items(), r0 = cv.getBoundingClientRect(), aiW = ($('#aiBox') && $('#aiBox').classList.contains('show') && innerWidth > 760) ? 360 : 0, r = {width: r0.width - aiW, height: r0.height};")
open(OUT, 'w').write(s)
print('ok', len(s), s.count('\n') + 1)
