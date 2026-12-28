#!/usr/bin/env python3
"""把信息检索模板本地化成「概率论与数理统计」站：改文案、题型标签、占位符、localStorage 前缀。"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def edit(path, pairs):
    p = os.path.join(ROOT, path)
    s = io.open(p, encoding="utf-8").read()
    for old, new in pairs:
        if old in s:
            s = s.replace(old, new)
        elif new in s:
            continue
        else:
            raise SystemExit("NOT FOUND in %s: %r" % (path, old[:90]))
    io.open(p, "w", encoding="utf-8").write(s)
    print("  patched", path)


APP = [
    ("/* 信息检索 · 复习站 —— 交互逻辑", "/* 概率论与数理统计 · 复习站 —— 交互逻辑"),
    ("var TYPE_LABEL = { single: '单选题', multiple: '多选题', blank: '填空题', essay: '简答题', code: '综合应用题' };",
     "var TYPE_LABEL = { single: '单选题', multiple: '多选题', blank: '填空题', essay: '简答 / 计算题', code: '综合应用题' };"),
    ("'<h2>第 ' + chNo + ' 章 · ' + esc(c.title) + '</h2>'",
     "'<h2>' + esc(c.displayTitle || ('第 ' + chNo + ' 章 · ' + c.title)) + '</h2>'"),
    ("'<span class=\"point-desc\">：' + esc(p.desc) + '</span>' +",
     "(p.desc ? '<span class=\"point-desc\">：' + esc(p.desc) + '</span>' : '') +"),
    ("'我在复习信息检索（《信息检索设计与应用》）课程，这道题我已经做过了。请像助教一样帮我把这道题讲透，别再替我重答一遍。'",
     "'我在复习概率论与数理统计（王松桂第四版）课程，这道题我已经做过了。请像助教一样帮我把这道题讲透，别再替我重答一遍。'"),
    ("'我在复习信息检索（《信息检索设计与应用》）课程，这道题还没动笔。请像助教一样点一下我思路，先别把答案直接给我。'",
     "'我在复习概率论与数理统计（王松桂第四版）课程，这道题还没动笔。请像助教一样点一下我思路，先别把答案直接给我。'"),
    ("(q.type === 'code' ? '综合应用题：在这里写检索式 / 分析要点，写完点「对照参考答案」自评' : '简答题：先自己列要点，再对照参考答案自评')",
     "'简答 / 计算题：先写公式、代入与推导过程（或要点），再点「对照参考答案」自评'"),
    ("'placeholder=\"' + (q.type === 'code' ? '在这里写检索式或答题要点…' : '① … ② … ③ …') + '\">' +",
     "'placeholder=\"' + (q.type === 'code' ? '在这里写推导与要点…' : '① 设 …… ② 由公式 …… ③ 得 ……') + '\">' +"),
    ("'<span class=\"big-tag\">' + (g.kind === 'qa' ? '简答题' : '综合应用题') + '</span>' +",
     "'<span class=\"big-tag\">' + (g.tag || (g.kind === 'qa' ? '简答题' : '综合应用题')) + '</span>' +"),
    ("(g.kind === 'qa' ? '先写自己的要点，再对照参考答案…' : '先写检索式或答题要点，再对照参考答案…')",
     "(g.placeholder || '先写公式推导与计算过程，再对照参考答案…')"),
    ("(q.page ? ' · 课件 P' + esc(q.page) : ' · 课件第 ' + q.chapter + ' 章') + '</p>';",
     "(q.page ? ' · 课件 P' + esc(q.page) : ' · 章节精读') + '</p>';"),
]

BANK_META_OLD = """      note.innerHTML = '题库共 <b>' + BANK.length + '</b> 道：单选 ' + c.single + ' · 多选 ' + c.multiple +
        ' · 填空 ' + c.blank + ' · 简答 ' + c.essay + ' · 综合应用 ' + c.code +
        '（6 章：文献类型与著录 / 检索式与策略 / CNKI·WOS·专利 / EndNote / 选题与综述）；' +
        '单选、多选、填空即时判分，简答与综合应用对照参考答案自评。' +
        '<br><b>考试题型：</b>选择题 15×2=30 分 / 简答题 4×10=40 分 / 综合应用题 1×30=30 分——综合应用常分四问、四问侧重不同。';"""
BANK_META_NEW = """      note.innerHTML = '题库共 <b>' + BANK.length + '</b> 道：单选 ' + c.single + ' · 多选 ' + c.multiple +
        ' · 填空 ' + c.blank + ' · 简答 / 计算题 ' + c.essay +
        '（8 章：随机事件与概率 / 随机变量及其分布 / 多维随机变量 / 数字特征 / 极限定理 / 数理统计 / 参数估计 / 假设检验）；' +
        '单选、多选、填空即时判分，计算题对照参考答案自评。' +
        '<br><b>考试题型：</b>填空 / 选择 15 空×2 分＝30 分；计算题 5 题×14 分＝70 分（卷面 100 分）。';"""

TIP_OLD = """      tip.textContent = '「题量」只决定一次做多少题，题库是当前筛选下的全部题目（共 ' + BANK.length +
        ' 道）。选 20/30/50/100 就是分组练，一组做完点「再来一组」接着刷没做过的。单选 / 多选 / 填空即时判分；' +
        '简答 / 综合应用写完点「对照参考答案」，自己点「会做 / 不会」——点「不会」自动进错题本。';"""
TIP_NEW = """      tip.textContent = '「题量」只决定一次做多少题，题库是当前筛选下的全部题目（共 ' + BANK.length +
        ' 道）。选 20/30/50/100 就是分组练，一组做完点「再来一组」接着刷没做过的。单选 / 多选 / 填空即时判分；' +
        '计算题先写公式与推导，写完点「对照参考答案」，自己点「会做 / 不会」——点「不会」自动进错题本。';"""

APP += [(BANK_META_OLD, BANK_META_NEW), (TIP_OLD, TIP_NEW)]

HTML = [
    ("<title>信息检索 · 复习站</title>", "<title>概率论与数理统计 · 复习站</title>"),
    ("localStorage.getItem('irq-theme')", "localStorage.getItem('prq-theme')"),
    ("styles.css?v=20261218a", "styles.css?v=20261228a"),
    ("<h1>信息检索 · 复习站</h1>", "<h1>概率论与数理统计 · 复习站</h1>"),
    ("《信息检索设计与应用》期末串讲 · 第 1–3、5 章 · 章节精读 + 题库（单选 / 多选 / 填空 / 简答 / 综合应用）",
     "王松桂《概率论与数理统计》（第四版）· 期末复习 · 章节精读 + 题库（单选 / 多选 / 填空 / 计算题）"),
    ("按章浏览串讲 PPT 的结构化知识点：本章关键词、各小节要点、速查表与格式模板，先读懂章节再刷题。",
     "按章浏览 8 章知识卡：串讲考试定位、每张卡的重点批注与导图速记，章末附公式与符号速查——先读懂章节再刷题。"),
    ("考试题型：选择题 15×2=30 分 / 简答题 4×10=40 分 / 综合应用题 1×30=30 分（卷面 80% + 平时 20%）。单选 / 多选 / 填空即时判分；简答先自己列要点，综合应用先写检索式或方案，再对照参考答案自评「会做 / 不会」。错题、收藏、草稿和进度只存本机浏览器，不上传。",
     "考试题型：填空 / 选择 15 空×2 分＝30 分 / 计算题 5 题×14 分＝70 分（卷面 100 分）。单选 / 多选 / 填空即时判分；计算题先自己写公式、代入与推导，再对照参考答案自评「会做 / 不会」。错题、收藏、草稿和进度只存本机浏览器，不上传。"),
    ("""            <option value="essay">简答题</option>
            <option value="code">综合应用题</option>""",
     """            <option value="essay">计算题</option>"""),
    ("""                <option value="essay">简答</option>
                <option value="code">综合应用</option>""",
     """                <option value="essay">计算题</option>"""),
    ("「题量」只决定一次做多少题，题库是当前筛选下的全部题目。单选 / 多选 / 填空即时判分；简答 / 综合应用写完点「对照参考答案」自评。",
     "「题量」只决定一次做多少题，题库是当前筛选下的全部题目。单选 / 多选 / 填空即时判分；计算题写完点「对照参考答案」自评。"),
    ("对应期末的简答题（4×10）与综合应用题（1×30，常分四问）：先自己写要点或检索式，再展开参考答案对照——写不出来的地方就是复习重点。",
     "对应期末 5 道计算题（每题 14 分，共 70 分）：先自己写出公式、代入与推导，再展开分步参考答案对照——写不出来的步骤就是复习重点。"),
    ("数据源：《信息检索设计与应用》期末串讲 PPT（第 1–3、5 章）与课堂文字说明",
     "数据源：《概率论与数理统计复习平台》（王松桂第四版，8 章知识卡 + 181 题）与《工大小卷真题整理.pdf》"),
    ("<script src=\"data/bank_meta.js?v=20261218a\"></script>", "<script src=\"data/bank_meta.js?v=20261228a\"></script>"),
    ("<script src=\"data/review.js?v=20261218a\"></script>", "<script src=\"data/review.js?v=20261228a\"></script>"),
    ("<script src=\"data/questions.js?v=20261218a\"></script>", "<script src=\"data/questions.js?v=20261228a\"></script>"),
    ("<script src=\"data/labs.js?v=20261218a\"></script>", "<script src=\"data/labs.js?v=20261228a\"></script>"),
    ("<script src=\"app.js?v=20261218a\"></script>", "<script src=\"app.js?v=20261228a\"></script>"),
]

CSS = [
    (".section-summary { color: var(--muted); font-size: 14px; margin: 0 0 14px; }",
     ".section-summary { color: var(--muted); font-size: 14px; margin: 0 0 14px; white-space: pre-line; }"),
    (".q-stem { font-size: 16px; line-height: 1.8; margin: 0 0 18px; }",
     ".q-stem { font-size: 16px; line-height: 1.8; margin: 0 0 18px; white-space: pre-line; }"),
]


def main():
    edit("app.js", APP)
    p = os.path.join(ROOT, "app.js")
    s = io.open(p, encoding="utf-8").read()
    s = s.replace("irq-", "prq-").replace("info-quiz", "prob-quiz")
    io.open(p, "w", encoding="utf-8").write(s)
    print("  prefix irq- -> prq-, info-quiz -> prob-quiz")
    edit("styles.css", CSS)
    edit("index.html", HTML)


if __name__ == "__main__":
    main()
