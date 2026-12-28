/* 概率论与数理统计复习站验收：node tools/check_prob.js [url]
   覆盖：数据层 / 章节精读 / 单选多选填空判分 / 多空与等价写法 / 逐选项解析 /
        计算题自评 / 看答案进错题 / 选项乱序 / 统计 / 考试大题（3 组 61 题）/ AI prompt / localStorage 隔离 / 控制台零错误 */
const puppeteer = require('C:/Users/djej/.workbuddy/binaries/node/workspace/node_modules/puppeteer');
const URL = process.argv[2] || 'http://127.0.0.1:8899/index.html';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ok = [], bad = [];
function check(cond, label, detail) {
  (cond ? ok : bad).push(label + (detail !== undefined ? ' → ' + detail : ''));
}

(async () => {
  const browser = await puppeteer.launch({
    executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
    headless: true, args: ['--no-sandbox']
  });
  const page = await browser.newPage();
  await page.setViewport({ width: 1360, height: 1000 });
  const errs = [];
  page.on('pageerror', e => errs.push('pageerror: ' + e.message));
  page.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text()); });
  await page.goto(URL, { waitUntil: 'networkidle0' });
  await sleep(400);

  // ---------- 1. 数据层 ----------
  const d = await page.evaluate(() => {
    const R = window.REVIEW_DATA || [], Q = window.PPT_QUESTIONS || [], B = window.EXAM_BIG || {}, M = window.BANK_META || {};
    const cnt = t => Q.filter(q => q.type === t).length;
    const allText = Q.map(q => (q.stem || '') + (q.answerText || '') + ((q.options || []).join(' ')) + (q.analysis || '')).join('\n') +
      R.map(c => c.title + c.sections.map(s => s.title + (s.summary || '') + (s.tips || []).join(' ') + (s.points || []).map(p => p.term + p.desc).join(' ')).join(' ')).join('\n');
    const blankWithParen = Q.filter(q => q.type === 'blank' && /（/.test(q.answerText || ''));
    return {
      chapters: R.length,
      chapterIds: R.map(c => c.chapter),
      sections: R.reduce((s, c) => s + (c.sections || []).length, 0),
      points: R.reduce((s, c) => s + c.sections.reduce((t, x) => t + (x.points || []).length, 0), 0),
      glossSections: R.reduce((s, c) => s + c.sections.filter(x => x.title.includes('公式与符号速查')).length, 0),
      total: Q.length,
      single: cnt('single'), multiple: cnt('multiple'), blank: cnt('blank'), essay: cnt('essay'), code: cnt('code'),
      metaTotal: M.total, metaCounts: M.counts, examItems: ((M.exam || {}).items || []).length,
      metaTips: (M.examTips || []).length,
      covered: new Set(Q.map(q => q.chapter)).size,
      uniqueIds: new Set(Q.map(q => q.id)).size,
      badOpts: Q.filter(q => ['single', 'multiple'].includes(q.type) &&
        (!Array.isArray(q.options) || q.options.some(o => !/^[A-H]\.\s*\S/.test(o)))).length,
      badAns: Q.filter(q => q.type === 'single' && !/^[A-H]$/.test(q.answer)).length,
      badMulti: Q.filter(q => q.type === 'multiple' && !(Array.isArray(q.answer) && q.answer.length >= 2)).length,
      noAnalysis: Q.filter(q => !String(q.analysis || '').trim()).length,
      singleNotes: Q.filter(q => q.type === 'single' && /\nA\.\s/.test(q.analysis || '')).length,
      multiNotes: Q.filter(q => q.type === 'multiple' && /\nA\.\s/.test(q.analysis || '')).length,
      noAnswerText: Q.filter(q => ['essay', 'code'].includes(q.type) && !String(q.answerText || '').trim()).length,
      emptyBlank: Q.filter(q => q.type === 'blank' && (!Array.isArray(q.answer) || !q.answer[0])).length,
      multiBlankCombos: Q.filter(q => q.type === 'blank' && splitTopCount(q.answerText) > 1).length,
      badBlankParen: blankWithParen.filter(q => !q.answer.some(a => !/（/.test(a)) && q.answer.length < 2).length,
      bigGroups: (B.groups || []).length,
      bigItems: (B.groups || []).reduce((s, g) => s + (g.items || []).length, 0),
      bigTags: (B.groups || []).map(g => g.tag || ''),
      bigCounts: (B.groups || []).map(g => (g.items || []).length),
      flags: {
        total: allText.includes('全概率公式') && allText.includes('贝叶斯公式') && allText.includes('完备事件组'),
        moments: allText.includes('数学期望') && allText.includes('方差') && allText.includes('协方差') && allText.includes('相关系数'),
        limit: allText.includes('中心极限定理') && allText.includes('切比雪夫') || allText.includes('Chebyshev'),
        stat: allText.includes('三大分布') && allText.includes('χ²') && allText.includes('极大似然') && allText.includes('假设检验'),
        counter: allText.includes('计数器分解'),
        tri: allText.includes('独立') && allText.includes('互斥') && allText.includes('对立'),
        cond: allText.includes('条件概率') && allText.includes('乘法公式')
      },
      body: document.body.innerText
    };
    function splitTopCount(s) {
      let depth = 0, n = 0;
      for (const ch of String(s || '')) {
        if ('(（[{【'.includes(ch)) depth++;
        else if (')）]}】'.includes(ch)) depth = Math.max(0, depth - 1);
        else if (depth === 0 && ',，;；、'.includes(ch)) n++;
      }
      return n + 1;
    }
  });
  check(d.chapters === 8, '8 个章节', d.chapters);
  check(d.chapterIds.join(',') === '1,2,3,4,5,6,7,8', '章号 1–8', d.chapterIds.join(','));
  check(d.total === 181, '题库 181 题', d.total);
  check(d.single === 42 && d.multiple === 4 && d.blank === 74 && d.essay === 61,
    '题型分布 42/4/74/61', [d.single, d.multiple, d.blank, d.essay].join('/'));
  check(d.metaTotal === d.total && d.metaCounts.single === d.single && d.metaCounts.essay === d.essay,
    '元信息题量/分题型一致', d.metaTotal);
  check(d.examItems === 2 && d.metaTips >= 8, '考试题型 2 项、范围提示齐全', d.examItems + '/' + d.metaTips);
  check(d.covered === 8, '题库覆盖 8 章', d.covered);
  check(d.uniqueIds === d.total, '题目 ID 唯一', d.uniqueIds);
  check(d.badOpts === 0, '选择/多选选项带 A. 前缀', d.badOpts);
  check(d.badAns === 0, '单选答案为字母', d.badAns);
  check(d.badMulti === 0, '多选答案为 ≥2 个字母数组', d.badMulti);
  check(d.noAnalysis === 0, '每题都有解析/思路', d.noAnalysis);
  check(d.singleNotes === d.single, '单选均有逐选项解析', d.singleNotes);
  check(d.multiNotes === d.multiple, '多选均有逐选项解析', d.multiNotes);
  check(d.noAnswerText === 0, '简答/计算题均有参考答案', d.noAnswerText);
  check(d.emptyBlank === 0, '填空均有可接受答案', d.emptyBlank);
  check(d.multiBlankCombos >= 20, '多空填空题生成组合答案', d.multiBlankCombos);
  check(d.points >= 200, '知识点数量 ≥200', d.points);
  check(d.glossSections === 8, '8 章都有公式与符号速查', d.glossSections);
  check(d.bigGroups === 3 && d.bigItems === 61, '大题 3 组 61 题', d.bigGroups + '/' + d.bigItems);
  check(d.bigTags.every(t => t === '计算题'), '大题标签均为计算题', d.bigTags.join(','));
  check(d.bigCounts.join(',') === '15,20,26', '大题分组 15/20/26', d.bigCounts.join(','));
  check(d.flags.total && d.flags.moments, '全概率/贝叶斯 + 数字特征内容在');
  check(d.flags.limit, '中心极限定理/切比雪夫内容在');
  check(d.flags.stat, '三大分布/极大似然/假设检验内容在');
  check(d.flags.counter && d.flags.tri && d.flags.cond, '计数器分解/互斥独立/条件概率内容在');
  check(!/信息检索|C语言|C 语言|谭浩强|宏观经济学|马工程|MySQL|社交媒体/.test(d.body), '首页无其他课程残留文案');

  // ---------- 2. 章节精读 ----------
  await page.evaluate(() => window.PPR.openChapter(4));
  await sleep(220);
  const rev = await page.evaluate(() => {
    const el = document.getElementById('review-detail-body');
    return {
      visible: !document.getElementById('review-detail').classList.contains('hidden'),
      title: el.querySelector('.detail-head h2') ? el.querySelector('.detail-head h2').textContent : '',
      sections: el.querySelectorAll('.section-block').length,
      points: el.querySelectorAll('.point-list li').length,
      tips: el.querySelectorAll('.tips-box .tip').length,
      text: el.innerText.slice(0, 2600)
    };
  });
  check(rev.visible, '章节详情页可见');
  check(rev.title.includes('随机变量的数字特征'), '第4章标题正确', rev.title);
  check(rev.sections >= 7, '第4章小节数 ≥7', rev.sections);
  check(rev.points >= 20, '第4章知识点已渲染', rev.points);
  check(rev.tips >= 5, '第4章提示已渲染', rev.tips);
  check(rev.text.includes('期望') && rev.text.includes('方差') && rev.text.includes('协方差'), '第4章含数字特征内容');

  await page.evaluate(() => document.getElementById('btn-review-back').click());
  await sleep(150);
  await page.evaluate(() => window.PPR.openChapter(1));
  await sleep(200);
  const ch1 = await page.evaluate(() => document.getElementById('review-detail-body').innerText);
  check(ch1.includes('全概率公式') && ch1.includes('贝叶斯公式') && ch1.includes('互斥'), '第1章含全概率/贝叶斯/互斥');

  // ---------- 3. 单选 ----------
  await page.evaluate(() => {
    document.getElementById('btn-review-back').click();
    window.PPR.setView('quiz');
  });
  await sleep(150);
  const q1 = await page.evaluate(() => {
    const q = window.PPR.getBank().find(x => x.type === 'single' && x.id === '1-1');
    delete window.PPR.getProgress()[q.id];
    window.PPR.startQuiz([q]);
    return { type: q.type, answer: q.answer };
  });
  await sleep(220);
  const labels = await page.evaluate(() => ({
    type: (document.querySelector('.q-type') || {}).textContent || '',
    opts: document.querySelectorAll('#options .option').length,
    stem: (document.querySelector('.q-stem') || {}).textContent || ''
  }));
  check(q1.type === 'single' && labels.opts === 4, '单选渲染 4 选项', labels.opts);
  check(labels.type.includes('单选'), '题型标签为单选题', labels.type);
  await page.evaluate(() => {
    const q = window.PPR.getSession().list[0];
    document.querySelector('#options .option[data-key="' + q.answer + '"]').click();
    document.getElementById('btn-submit').click();
  });
  await sleep(200);
  const r1 = await page.evaluate(() => ({
    verdict: document.querySelector('#answer-panel .verdict').textContent,
    answerBox: document.querySelector('#answer-panel .answer-box').textContent,
    progress: Object.keys(window.PPR.getProgress()).length,
    lines: (() => {
      const b = [...document.querySelectorAll('#answer-panel .box')].find(x => x.textContent.includes('解析'));
      return b ? b.innerText.split('\n').filter(x => /^[A-H]\.\s/.test(x)) : [];
    })(),
    q: window.PPR.getSession().list[0]
  }));
  check(/✓ 回答正确/.test(r1.verdict), '单选答对判定', r1.verdict);
  check(r1.progress >= 1, '进度已记录', r1.progress);
  check(r1.lines.length >= 4, '单选解析逐项分行', r1.lines.length);
  const rightLine = r1.lines.find(x => x.includes('✓'));
  check(!!rightLine && rightLine.charAt(0) === r1.q.answer, '解析打勾字母与正确答案一致',
    (rightLine || '').slice(0, 12) + ' / ' + r1.q.answer);

  // ---------- 4. 多选 ----------
  await page.evaluate(() => {
    const qs = window.PPR.getBank().filter(x => x.type === 'multiple');
    qs.forEach(q => delete window.PPR.getProgress()[q.id]);
    window.PPR.startQuiz(qs.slice(0, 3));
  });
  await sleep(220);
  const m1 = await page.evaluate(() => {
    const q = window.PPR.getSession().list[0];
    const box = document.getElementById('options');
    q.answer.forEach(k => box.querySelector('.option[data-key="' + k + '"]').click());
    document.getElementById('btn-submit').click();
    return {
      multiClass: box.classList.contains('is-multi'),
      boxes: box.querySelectorAll('.multi-box').length,
      verdict: document.querySelector('#answer-panel .verdict').textContent,
      hint: document.querySelector('.multi-hint') ? document.querySelector('.multi-hint').textContent : ''
    };
  });
  check(m1.multiClass && m1.boxes === 4, '多选渲染复选框（4 个 multi-box）', m1.boxes);
  check(/✓ 回答正确/.test(m1.verdict), '多选全选对判定', m1.verdict);
  check(m1.hint.includes('多选'), '多选有提示文案', m1.hint);

  await page.evaluate(() => window.PPR.go(1));
  await sleep(180);
  const m2 = await page.evaluate(() => {
    const q = window.PPR.getSession().list[window.PPR.getSession().idx];
    const first = q.answer[0];
    document.querySelector('#options .option[data-key="' + first + '"]').click();
    document.getElementById('btn-submit').click();
    return { verdict: document.querySelector('#answer-panel .verdict').textContent };
  });
  check(/✗ 回答不正确/.test(m2.verdict), '多选少选判错', m2.verdict);

  await page.evaluate(() => window.PPR.go(1));
  await sleep(180);
  const m3 = await page.evaluate(() => {
    const q = window.PPR.getSession().list[window.PPR.getSession().idx];
    const wrongKey = ['A', 'B', 'C', 'D'].find(k => q.answer.indexOf(k) === -1);
    document.querySelector('#options .option[data-key="' + wrongKey + '"]').click();
    document.getElementById('btn-submit').click();
    return { verdict: document.querySelector('#answer-panel .verdict').textContent,
             wrong: document.querySelectorAll('#options .option.wrong').length };
  });
  check(/✗ 回答不正确/.test(m3.verdict) && m3.wrong >= 1, '多选错选判错并标红', m3.verdict + ' / ' + m3.wrong);

  // ---------- 5. 填空：等价、多空组合、括号 ----------
  const blankCase = await page.evaluate(() => {
    const q = window.PPR.getBank().find(x => x.id === '1-4');
    delete window.PPR.getProgress()[q.id];
    window.PPR.startQuiz([q]);
    return { id: q.id, accepts: q.answer };
  });
  await sleep(180);
  const b1 = await page.evaluate(() => {
    const input = document.getElementById('blank-input');
    input.value = '0.20';
    input.dispatchEvent(new Event('input', { bubbles: true }));
    document.getElementById('btn-submit').click();
    return { verdict: document.querySelector('#answer-panel .verdict').textContent,
             norm: window.PPR.normBlank('实际 GDP') === window.PPR.normBlank('实际GDP') };
  });
  check(/✓ 回答正确/.test(b1.verdict), '填空等价写法 0.20 判对', b1.verdict);
  check(b1.norm, '填空归一化忽略空格');

  // 多空组合：1-X2 → A包含于B, 0.6 也应判对
  await page.evaluate(() => {
    const q = window.PPR.getBank().find(x => x.id === '1-X2');
    delete window.PPR.getProgress()[q.id];
    window.PPR.startQuiz([q]);
  });
  await sleep(160);
  const b2 = await page.evaluate(() => {
    const q = window.PPR.getSession().list[0];
    const input = document.getElementById('blank-input');
    input.value = 'A包含于B，0.6';
    input.dispatchEvent(new Event('input', { bubbles: true }));
    document.getElementById('btn-submit').click();
    return { verdict: document.querySelector('#answer-panel .verdict').textContent, accepts: q.answer };
  });
  check(/✓ 回答正确/.test(b2.verdict), '多空填空按分空等价写法判对', b2.verdict);

  // 括号内外等价：1-5（A / 事件A）
  await page.evaluate(() => {
    const q = window.PPR.getBank().find(x => x.id === '1-5');
    delete window.PPR.getProgress()[q.id];
    window.PPR.startQuiz([q]);
  });
  await sleep(160);
  const b3 = await page.evaluate(() => {
    const input = document.getElementById('blank-input');
    input.value = '事件A';
    input.dispatchEvent(new Event('input', { bubbles: true }));
    document.getElementById('btn-submit').click();
    return { verdict: document.querySelector('#answer-panel .verdict').textContent,
             accepts: window.PPR.getSession().list[0].answer };
  });
  check(/✓ 回答正确/.test(b3.verdict) && b3.accepts.length >= 2, '填空等价写法（事件A / A）判对', b3.verdict);

  const parenCase = await page.evaluate(() => {
    const q = window.PPR.getBank().find(x => x.id === '1-X2');
    return { id: q.id, answerText: q.answerText, accepts: q.answer,
      hasVariant: q.answer.some(a => !a.includes('（')) && q.answer.some(a => a.includes('0.6')) };
  });
  check(!!parenCase && parenCase.hasVariant, '填空全角括号生成括号内外变体', parenCase.id);

  // ---------- 6. 计算题自评 ----------
  await page.evaluate(() => {
    const q = window.PPR.getBank().find(x => x.type === 'essay' && x.id === '1-7');
    delete window.PPR.getProgress()[q.id];
    window.PPR.startQuiz([q]);
  });
  await sleep(220);
  const e1 = await page.evaluate(() => {
    const ta = document.getElementById('code-input');
    if (ta) { ta.value = '设 B1,B2,B3... 全概率 P(A)=0.017，贝叶斯 5/17'; ta.dispatchEvent(new Event('input', { bubbles: true })); }
    document.getElementById('btn-submit').click();
    return {
      hasTa: !!ta,
      typeLabel: (document.querySelector('.q-type') || {}).textContent || '',
      verdict: document.querySelector('#answer-panel .verdict').textContent,
      selfBtns: document.querySelectorAll('#answer-panel .sg-btn').length,
      ref: document.querySelector('#answer-panel .answer-box').textContent,
      btnText: document.getElementById('btn-submit').textContent,
      hasPeekHidden: document.getElementById('btn-peek').classList.contains('hidden'),
      hint: (document.querySelector('.self-hint') || {}).textContent || ''
    };
  });
  check(e1.hasTa && e1.btnText.includes('对照参考答案'), '计算题有作答框且按钮为对照参考答案', e1.btnText);
  check(e1.typeLabel.includes('简答') && e1.typeLabel.includes('计算'), '题型标签为简答/计算题', e1.typeLabel);
  check(e1.hint.includes('公式') || e1.hint.includes('推导'), '计算题作答提示含公式/推导', e1.hint.slice(0, 24));
  check(/参考答案已展开/.test(e1.verdict), '计算题展开参考答案待自评', e1.verdict);
  check(e1.selfBtns === 2, '计算题自评按钮 2 个', e1.selfBtns);
  check(e1.ref.includes('全概率') && e1.ref.includes('贝叶斯'), '计算题参考答案内容正确');
  check(e1.hasPeekHidden, '自评题隐藏看答案按钮');
  await page.evaluate(() => document.querySelector('#answer-panel .sg-btn.no').click());
  await sleep(150);
  const e2 = await page.evaluate(() => ({
    verdict: document.querySelector('#answer-panel .verdict').textContent,
    saved: Object.values(window.PPR.getProgress()).some(p => p.self && p.ok === 0),
    draftSaved: Object.values(window.PPR.getDrafts()).some(x => x && x.includes('全概率'))
  }));
  check(/自评：没做出来/.test(e2.verdict), '计算题自评不会判定', e2.verdict);
  check(e2.saved, '计算题自评写入进度');
  check(e2.draftSaved, '计算题作答草稿保存');

  // ---------- 7. 不会看答案 + 错题本 ----------
  await page.evaluate(() => {
    const q = window.PPR.getBank().find(x => x.id === '1-2' && x.type === 'single');
    delete window.PPR.getProgress()[q.id];
    window.PPR.startQuiz([q]);
  });
  await sleep(180);
  const pk = await page.evaluate(() => {
    document.getElementById('btn-peek').click();
    return { verdict: document.querySelector('#answer-panel .verdict').textContent,
             wrongChip: document.getElementById('chip-wrong-n').textContent,
             ans: document.querySelector('#answer-panel .answer-box').textContent };
  });
  check(/不会 · 已看答案/.test(pk.verdict), '看答案判定', pk.verdict);
  check(Number(pk.wrongChip) >= 1, '看答案自动进错题本', pk.wrongChip);
  check(/^正确答案/.test(pk.ans.trim()) || /[A-D]\./.test(pk.ans), '看答案显示正确选项', pk.ans.slice(0, 40));

  // ---------- 8. 选项乱序映射 ----------
  const shuf = await page.evaluate(() => {
    const q = window.PPR.getBank().find(x => x.type === 'single' && x.id === '1-1');
    delete window.PPR.getProgress()[q.id];
    window.PPR.setOptShuffle(true);
    const a = window.PPR.presentQuestion(q);
    const correctText = (x) => {
      const opt = x.options.find(o => o.charAt(0) === x.answer);
      return opt ? opt.replace(/^[A-Z]\.\s*/, '') : '';
    };
    const m = window.PPR.getBank().find(x => x.type === 'multiple' && x.id === '4-Z7');
    delete window.PPR.getProgress()[m.id];
    const b = window.PPR.presentQuestion(m);
    const correctSet = (x) => x.answer.map(k => {
      const opt = x.options.find(o => o.charAt(0) === k);
      return opt ? opt.replace(/^[A-Z]\.\s*/, '') : '';
    }).filter(Boolean).sort().join('|');
    // 多选正确答案在 presentQuestion 里已搬过字母，比较选项内容集合
    const correctTexts = (orig, pres) => orig.answer.map(k => {
      const opt = orig.options.find(o => o.charAt(0) === k);
      return opt ? opt.replace(/^[A-Z]\.\s*/, '') : '';
    }).sort().join('|');
    const presCorrect = (pres) => pres.answer.map(k => {
      const opt = pres.options.find(o => o.charAt(0) === k);
      return opt ? opt.replace(/^[A-Z]\.\s*/, '') : '';
    }).sort().join('|');
    return {
      hasOrder: Array.isArray(a._order),
      changed: a._order.join('') !== '0123',
      singleSame: correctText(q) === correctText(a),
      singleAnsLetter: /^[A-D]$/.test(a.answer),
      multiSame: presCorrect(b) === correctTexts(m),
      multiAnsArr: Array.isArray(b.answer) && b.answer.length === m.answer.length,
      multiOrder: Array.isArray(b._order)
    };
  });
  check(shuf.hasOrder && shuf.changed, '选项乱序已生效（顺序与题库不同）', shuf.changed);
  check(shuf.singleSame && shuf.singleAnsLetter, '单选乱序后答案指向同一正确项', shuf.singleAnsLetter);
  check(shuf.multiSame && shuf.multiAnsArr && shuf.multiOrder, '多选乱序后答案集合对应同一组正确项');

  // ---------- 9. 统计 ----------
  await page.evaluate(() => window.PPR.setView('stats'));
  await sleep(180);
  const st = await page.evaluate(() => ({
    cards: document.querySelectorAll('#stats-overview .stat').length,
    chapters: document.querySelectorAll('#stats-chapters .stat-chapter').length
  }));
  check(st.cards === 4, '统计概览 4 项', st.cards);
  check(st.chapters === 8, '统计覆盖 8 章', st.chapters);

  // ---------- 10. 考试大题 ----------
  await page.evaluate(() => window.PPR.setView('essay'));
  await sleep(220);
  const big = await page.evaluate(() => {
    const tags = [...document.querySelectorAll('#big-list .big-tag')].map(x => x.textContent);
    return {
      tabs: document.querySelectorAll('#big-tabs .chip').length,
      cards: document.querySelectorAll('#big-list .big-card').length,
      stats: document.querySelectorAll('#big-stats .stat').length,
      tags: tags,
      calcTags: tags.filter(t => t === '计算题').length,
      noSyllabus: document.getElementById('syllabus').classList.contains('hidden'),
      firstAsk: (document.querySelector('#big-list .big-ask') || {}).textContent || ''
    };
  });
  check(big.tabs === 4, '大题 tab = 全部 + 3 组', big.tabs);
  check(big.cards === 61, '大题卡片 61（15+20+26）', big.cards);
  check(big.tags.length === 61 && big.calcTags === 61, '大题标签均为计算题', big.calcTags);
  check(big.stats === 4, '大题统计 4 项', big.stats);
  check(big.noSyllabus, '无章节速览时隐藏');
  check(big.firstAsk.length > 20, '大题题干已渲染');

  const bigOp = await page.evaluate(() => {
    const card = document.querySelector('#big-list .big-card');
    card.querySelector('.big-reveal').click();
    const ta = card.querySelector('.big-draft');
    ta.value = '我的草稿：先设完备事件组，再写全概率公式…';
    ta.dispatchEvent(new Event('input', { bubbles: true }));
    card.querySelector('.big-done-btn').click();
    return {
      revealed: !card.querySelector('.big-answer').classList.contains('hidden'),
      ansLen: card.querySelector('.big-answer').innerText.length,
      done: card.querySelector('.big-done-btn').textContent,
      doneCount: document.querySelectorAll('#big-stats .stat-n')[3] ? document.querySelectorAll('#big-stats .stat-n')[3].textContent : ''
    };
  });
  check(bigOp.revealed && bigOp.ansLen > 50, '大题可展开参考答案', bigOp.ansLen);
  check(bigOp.done.includes('已掌握'), '大题可标记已掌握', bigOp.done);

  // ---------- 11. AI prompt ----------
  const ai = await page.evaluate(() => {
    const q = window.PPR.getBank().find(x => x.type === 'single');
    const p = window.PPR.buildPrompt(q);
    const t = (p && p.prompt) || String(p || '');
    return { hasCourse: t.includes('概率论与数理统计'), hasQ: t.includes(q.stem.slice(0, 18)),
             noOther: !/信息检索|C 语言|C语言|宏观经济学|MySQL/.test(t), len: t.length };
  });
  check(ai.hasCourse && ai.hasQ && ai.noOther, 'AI prompt 课程/题干正确且无其他课程残留', ai.len);

  // ---------- 12. localStorage 隔离 & 控制台 ----------
  const ls = await page.evaluate(() => ({
    mine: Object.keys(localStorage).filter(k => k.startsWith('prq-')),
    other: Object.keys(localStorage).filter(k => /^(myq-|macq-|cq-|irq-|mayq-)/.test(k))
  }));
  check(ls.mine.length > 0 && ls.other.length === 0, 'localStorage 使用 prq- 独立前缀',
    ls.mine.length + ' | 其他:' + ls.other.join(','));
  check(errs.length === 0, '控制台零错误', errs.slice(0, 3).join(' | '));

  await browser.close();
  console.log('\n========== 概率论与数理统计复习站验收 ==========');
  console.log('通过 ' + ok.length + ' 项');
  ok.forEach(x => console.log('  ✓ ' + x));
  if (bad.length) {
    console.log('\n失败 ' + bad.length + ' 项');
    bad.forEach(x => console.log('  ✗ ' + x));
    process.exit(1);
  } else {
    console.log('\n全部通过 ✓');
  }
})().catch(e => { console.error(e); process.exit(1); });
