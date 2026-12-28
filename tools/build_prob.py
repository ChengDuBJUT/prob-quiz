#!/usr/bin/env python3
"""把 tools/source/prob_source.json 转成站点使用的四个数据文件。

源数据来自《概率论与数理统计复习平台》单文件 HTML（王松桂第四版，科学出版社）：
  - CHAPTERS 8 章知识卡（含逐卡标注、关联、导图要点 CARD_MP）
  - QUESTIONS 181 题（单选 42 / 多选 4 / 填空 74 / 简答 61，含 2024–2025 A 卷与工大小卷真题）
  - GLOSSARY 公式字母表、EXAM 考试结构

映射：
  单选/多选/填空 → 即时判分；简答（计算题）→ 对照参考答案自评
  REVIEW_DATA   : 每章卡片 → 小节（正文 + 老师标注 + 导图速记）+ 公式符号速查
  EXAM_BIG      : 简答按来源分 3 组：计算题模板 / 2024–2025 A卷 / 工大小卷真题
"""
import itertools
import json
import os
import re
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
SRC = os.path.join(HERE, "source", "prob_source.json")

LETTERS = "ABCDEFGH"
TYPE_MAP = {"单选": "single", "多选": "multiple", "填空": "blank", "简答": "essay"}

SUB_MAP = {
    "0": "₀", "1": "₁", "2": "₂", "3": "₃", "4": "₄", "5": "₅", "6": "₆", "7": "₇", "8": "₈", "9": "₉",
    "n": "ₙ", "i": "ᵢ", "j": "ⱼ", "k": "ₖ", "x": "ₓ", "a": "ₐ", "e": "ₑ", "o": "ₒ", "p": "ₚ",
    "t": "ₜ", "u": "ᵤ", "v": "ᵥ", "r": "ᵣ", "m": "ₘ", "s": "ₛ", "l": "ₗ", "h": "ₕ", "y": "ᵧ",
    "+": "₊", "-": "₋", "−": "₋", "=": "₌", "(": "₍", ")": "₎",
}
SUP_MAP = {
    "0": "⁰", "1": "¹", "2": "²", "3": "³", "4": "⁴", "5": "⁵", "6": "⁶", "7": "⁷", "8": "⁸", "9": "⁹",
    "n": "ⁿ", "i": "ⁱ", "+": "⁺", "-": "⁻", "−": "⁻", "(": "⁽", ")": "⁾", "a": "ᵃ", "b": "ᵇ",
    "c": "ᶜ", "d": "ᵈ", "e": "ᵉ", "k": "ᵏ", "m": "ᵐ", "o": "ᵒ", "p": "ᵖ", "t": "ᵗ", "x": "ˣ",
    "y": "ʸ", "z": "ᶻ",
}


def convert_scripts(s, table, marker):
    if all(ch in table for ch in s):
        return "".join(table[ch] for ch in s)
    return marker + "(" + s + ")"


def mathify(s):
    s = str(s or "")

    def sub_repl(m):
        return convert_scripts(m.group(1), SUB_MAP, "_")

    def sup_repl(m):
        return convert_scripts(m.group(1), SUP_MAP, "^")

    s = re.sub(r"_\{([^{}]{1,24})\}", sub_repl, s)
    s = re.sub(r"\^\{([^{}]{1,24})\}", sup_repl, s)
    # 单字符下标/上标：X_1、X^2（不碰 Markdown 强调等）
    s = re.sub(r"(?<=[A-Za-z0-9\)])\_([A-Za-z0-9])", lambda m: convert_scripts(m.group(1), SUB_MAP, "_"), s)
    s = re.sub(r"(?<=[A-Za-z0-9\)])\^([A-Za-z0-9])", lambda m: convert_scripts(m.group(1), SUP_MAP, "^"), s)
    return s


def clean(s):
    """源数据混有 <b>、<br>、<div class='fbox'>、_{}/^{} 等轻标记，转成纯文本。"""
    s = str(s or "")
    s = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)
    s = re.sub(r"<div\s+class=['\"]fbox[^'\"]*['\"]>", "\n▸ ", s, flags=re.I)
    s = re.sub(r"</div>", "\n", s, flags=re.I)
    s = re.sub(r"</?(b|strong|i|em|span|p|u)>", "", s, flags=re.I)
    s = re.sub(r"<sub>(.*?)</sub>", lambda m: convert_scripts(re.sub(r"<[^>]+>", "", m.group(1)), SUB_MAP, "_"), s, flags=re.I | re.S)
    s = re.sub(r"<sup>(.*?)</sup>", lambda m: convert_scripts(re.sub(r"<[^>]+>", "", m.group(1)), SUP_MAP, "^"), s, flags=re.I | re.S)
    s = re.sub(r"<[^>]+>", "", s)
    import html
    s = html.unescape(s)
    s = mathify(s)
    s = s.replace("\r\n", "\n").replace("\r", "\n")
    s = re.sub(r"[ \t]+\n", "\n", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()


def jdump(obj, indent=1):
    return json.dumps(obj, ensure_ascii=False, indent=indent)


def write_js(path, header, varname, obj):
    with open(path, "w", encoding="utf-8") as f:
        f.write("/* %s */\n" % header)
        f.write("window.%s = %s;\n" % (varname, jdump(obj)))
    print("  写出", os.path.basename(path), os.path.getsize(path), "bytes")


def blank_variants(text):
    """全角括号内外写法等价；半角括号属于表达式结构一律保留。与 C 语言 / 宏观站一致。"""
    base = str(text or "").strip()
    if not base:
        return []
    parts = re.split(r"[；;]", base)
    per_part = []
    for p in parts:
        choices = [p]
        for m in re.finditer(r"（([^）]*)）", p):
            inner = m.group(1).strip()
            if not inner:
                continue
            without = (p[:m.start()] + p[m.end():]).strip()
            for alt in (without, inner):
                if alt and alt not in choices:
                    choices.append(alt)
        per_part.append(choices)
    variants = {"；".join(combo) for combo in itertools.product(*per_part)}
    return sorted(v for v in variants if v.strip())


def split_top(s):
    """按顶层分隔符切分（括号/方括号内的逗号不算），用于多空填空题。"""
    parts, buf, depth = [], [], 0
    openers, closers = "(（[{【", ")）]}】"
    for ch in str(s or ""):
        if ch in openers:
            depth += 1
        elif ch in closers:
            depth = max(0, depth - 1)
        if depth == 0 and ch in ",，;；、":
            parts.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    if buf:
        parts.append("".join(buf).strip())
    return [p for p in parts if p]


def norm_key(s):
    return re.sub(r"[\s，,、；;｜|/]", "", str(s or "")).lower()


def fill_accepts(answer, accept):
    """填空题可接受答案。

    单空：accept 是等价写法（0.2 / 0.20 / 1/5），全部并入并叠加括号规则。
    多空：accept 里既有整串写法（0.5, 4 / 0.5；4），也有分空写法（A⊂B / 0.6）；
          按空组合，并把整串写法一并收进来（判分时前端会去掉分隔符再比）。
    """
    ans = str(answer or "").strip()
    accepts = [str(x).strip() for x in (accept or [])
               if str(x).strip() and "自评" not in str(x) and "表达式题" not in str(x)]
    parts = split_top(ans)
    if len(parts) <= 1:
        variants = set()
        for a in [ans] + accepts:
            if not a:
                continue
            variants.add(a)
            variants.update(blank_variants(a))
        return sorted(v for v in variants if v.strip())

    part_opts = []
    for p in parts:
        opts = set(blank_variants(p)) | {p}
        part_opts.append(opts)
    full_combos = set()
    full_literals = set()
    single_tokens = []
    matched_parts = set()
    for a in accepts:
        toks = split_top(a)
        if len(toks) == len(parts) and len(parts) > 1:
            full_combos.add(tuple(toks))
            for i, t in enumerate(toks):
                if any(norm_key(t) == norm_key(o) for o in part_opts[i]):
                    matched_parts.add(i)
        elif len(toks) == 1 and not re.search(r"[与和及]", a):
            single_tokens.append(a)
        else:
            full_literals.add(a)
    leftovers = []
    for tok in single_tokens:
        hit = False
        for opts in part_opts:
            if any(norm_key(tok) == norm_key(o) or norm_key(tok) in norm_key(o) for o in opts):
                hit = True
                break
        if not hit:
            leftovers.append(tok)
    if leftovers and len(parts) == 2 and len(matched_parts) == 1:
        idx = 0 if 1 in matched_parts else 1
        part_opts[idx].update(leftovers)
    elif leftovers:
        part_opts[0].update(leftovers)

    variants = set()
    # 组合数量可能很大时截断（当前题库最多 3 空 × 少量变体，远低于上限）
    combos = [()]
    for opts in part_opts:
        combos = [c + (o,) for c in combos for o in sorted(opts)][:400]
    for c in combos:
        variants.add("，".join(c))
    for c in full_combos:
        variants.add("，".join(c))
    variants.update(full_literals)
    variants.add(ans)
    return sorted(v for v in variants if v.strip())


def opt_lines(notes, right_idx):
    lines = []
    for i, note in enumerate(notes or []):
        note = clean(note)
        if not note:
            continue
        note = re.sub(r"^(正确|错误|应选|不选|对|错)[。.：:、]\s*", "", note)
        mark = "✓" if i in right_idx else "✗"
        lines.append(LETTERS[i] + ". " + mark + " " + note)
    return "\n".join(lines)


def build_questions(cdata):
    bank = []
    stats = Counter()
    ch_names = {c["id"]: clean(c.get("name")) for c in cdata["CHAPTERS"]}
    for q in cdata["QUESTIONS"]:
        cid = q.get("ch")
        qt = q.get("type", "单选")
        st = TYPE_MAP.get(qt, "essay")
        lv = q.get("level") or 1
        level = "必考" if q.get("core") else ("重点" if lv >= 2 else "基础")
        item = {
            "id": str(q["id"]),
            "chapter": cid,
            "chapterTitle": ch_names.get(cid, ""),
            "type": st,
            "level": level,
            "stem": clean(q.get("stem")),
        }
        notes = q.get("optNotes") or []
        ans = q.get("answer")
        ref = clean(q.get("ansRef"))

        if st in ("single", "multiple"):
            bodies = [clean(o) for o in (q.get("options") or [])]
            item["options"] = [LETTERS[i] + ". " + o for i, o in enumerate(bodies)]
            idxs = []
            if st == "single":
                if isinstance(ans, list):
                    ans = ans[0] if ans else 0
                if isinstance(ans, int) and 0 <= ans < len(bodies):
                    idxs = [ans]
                item["answer"] = LETTERS[idxs[0]] if idxs else "A"
            else:
                if isinstance(ans, list):
                    idxs = sorted({i for i in ans if isinstance(i, int) and 0 <= i < len(bodies)})
                item["answer"] = [LETTERS[i] for i in idxs]
                item["answerText"] = "、".join(LETTERS[i] + ". " + bodies[i] for i in idxs)
            extra = opt_lines(notes, set(idxs))
            analysis = ref
            if extra:
                analysis = (analysis + "\n" + extra).strip() if analysis else extra
            item["analysis"] = analysis

        elif st == "blank":
            raw_answer = str(q.get("answer") or "").strip()
            accepts = fill_accepts(raw_answer, q.get("accept") or [])
            item["answerText"] = raw_answer
            item["answer"] = accepts or [raw_answer]
            item["analysis"] = ref

        else:  # 简答（含计算题）：对照参考答案自评
            item["answerText"] = ref
            item["analysis"] = clean(q.get("idea"))

        if not str(item.get("analysis") or "").strip():
            item["analysis"] = "（原题未附解析，可结合参考答案与教材对应知识点理解）"
        bank.append(item)
        stats[st] += 1
    return bank, stats


def build_review(cdata, questions):
    # 每章相关的公式字母表分组
    gloss_map = {1: ["概率与事件"], 2: ["分布与密度"], 3: ["分布与密度"], 4: ["数字特征"],
                 5: ["数字特征"], 6: ["三大分布"], 7: ["三大分布", "估计与检验"], 8: ["估计与检验"]}
    gloss_by_group = {g["g"]: g["items"] for g in cdata["GLOSSARY"]}
    card_mp = cdata.get("CARD_MP") or {}
    review = []
    for c in cdata["CHAPTERS"]:
        cid = c["id"]
        qn = sum(1 for q in questions if q["chapter"] == cid)
        sections = []
        for i, card in enumerate(c["cards"], 1):
            points = []
            note = card.get("note") or {}
            if note.get("text"):
                points.append({"term": clean(note.get("b") or "提示"), "desc": clean(note.get("text"))})
            for mp in (card_mp.get("%d-%d" % (cid, i)) or []):
                points.append({"term": clean(mp), "desc": ""})
            sec = {
                "id": "%d.%d" % (cid, i),
                "title": clean(card.get("t")),
                "summary": clean(card.get("body")),
                "points": points,
            }
            tags = [clean(t) for t in (card.get("tags") or []) if clean(t)]
            if tags:
                sec["tips"] = ["标签：" + "、".join(tags)]
            sections.append(sec)
        # 公式与符号速查
        gpoints = []
        for gname in gloss_map.get(cid, []):
            for it in gloss_by_group.get(gname, []):
                desc = clean(it.get("n"))
                d = clean(it.get("d"))
                gpoints.append({"term": clean(it.get("s")), "desc": (desc + "：" + d).strip("：")})
        if gpoints:
            sections.append({
                "id": "%d.G" % cid,
                "title": "公式与符号速查",
                "summary": "右侧边栏「公式字母表」按章归位：考前把这几个符号的含义、公式默写一遍。",
                "points": gpoints,
            })
        review.append({
            "chapter": cid,
            "title": clean(c.get("name")),
            "short": clean(c.get("short") or c.get("name")),
            "goals": [clean(c.get("exam"))] if c.get("exam") else [],
            "ideology": "",
            "sections": sections,
            "stars": c.get("stars", 3),
            "flow": "",
            "questionCount": qn,
        })
    return review


def short_title(stem, limit=26):
    s = re.sub(r"\s+", " ", clean(stem))
    return s if len(s) <= limit else s[:limit] + "…"


def split_points(text):
    t = clean(text)
    if not t:
        return []
    parts = [p.strip(" -·\n") for p in re.split(r"\n+", t) if p.strip(" -·\n")]
    if len(parts) <= 1:
        parts = [p.strip() for p in re.split(r"(?=【)", t) if p.strip()]
    if len(parts) <= 1:
        parts = [p.strip() for p in re.split(r"(?=[①②③④⑤⑥⑦])", t) if p.strip()]
    return parts


def build_big(cdata):
    groups = []
    specs = [
        ("big-T", "计算题 · 章节模板", "模板", "计算题",
         "每章配一道 14 分计算题模板（对应计算题第 1–5 题），先写公式与推导，再对照分步参考答案。",
         lambda q: "-Z" not in q["id"] and "-X" not in q["id"]),
        ("big-Z", "2024–2025 A 卷真题", "A卷真题", "计算题",
         "2024–2025 学年 A 卷解答题原题（含评分点提示），最贴近本次期末题型。",
         lambda q: "-Z" in q["id"]),
        ("big-X", "工大小卷真题", "工大小卷", "计算题",
         "工大小卷（校园墙 5 份 + 扫描 12 套）中重复出现的解答题，按题号收录。",
         lambda q: "-X" in q["id"]),
    ]
    for gid, title, short, tag, desc, pred in specs:
        items = []
        qs = [q for q in cdata["QUESTIONS"] if q.get("type") == "简答" and pred(q)]
        for q in qs:
            items.append({
                "id": gid.replace("big-", "big-") + "-" + q["id"],
                "title": short_title(q.get("stem")),
                "ask": clean(q.get("stem")),
                "points": split_points(q.get("idea")),
                "answer": clean(q.get("ansRef")),
                "note": "来源：%s；分值：%s 分" % (clean(q.get("src")), q.get("pts", 14)),
            })
        groups.append({
            "id": gid, "kind": "qa", "tag": tag, "title": title, "short": short, "desc": desc,
            "placeholder": "先写公式、代入与计算过程，再对照参考答案…",
            "items": items,
        })
    return {
        "updated": "2026-12-28",
        "title": "考试大题",
        "intro": "对应期末 5 道计算题（每题 14 分，共 70 分）：先自己在纸上写出公式、代入与推导，再展开分步参考答案对照；写不出的步骤就是复习重点。另有填空/选择 15 空（30 分）分散在「刷题练习」的即时判分题里。",
        "groups": groups,
    }


def main():
    cdata = json.load(open(SRC, encoding="utf-8"))
    questions, stats = build_questions(cdata)
    review = build_review(cdata, questions)
    big = build_big(cdata)

    exam = cdata.get("EXAM") or {}
    parts = exam.get("parts") or []
    tips = [clean(exam.get("total"))] if exam.get("total") else []
    for p in parts:
        tips.append("%s：%s（%s）" % (clean(p.get("name")), clean(p.get("desc")), clean(p.get("pts"))))
    tips.extend(clean(t) for t in (exam.get("tips") or []) if clean(t))

    meta = {
        "title": "概率论与数理统计 · 复习站",
        "subtitle": "王松桂《概率论与数理统计》（第四版）· 期末复习",
        "examTips": tips,
        "exam": {
            "title": "考试题型与分值",
            "items": [
                {"type": "填空 / 选择", "count": 15, "score": 30, "share": 30},
                {"type": "计算题", "count": 5, "score": 70, "share": 70},
            ],
            "note": "填空/选择 15 空×2 分＝30 分；计算题 5 题×14 分＝70 分（① 第1章全概率+贝叶斯 ② 第2、4章密度/分布函数/数字特征 ③ 第3、4章联合密度/边缘/独立性/和的密度 ④ 第7章矩估计+极大似然 ⑤ 第8章假设检验）。",
        },
        "source": "《概率论与数理统计复习平台》单文件 HTML（8 章知识卡 + 181 题 + 公式字母表）与《工大小卷真题整理.pdf》",
        "counts": dict(stats),
        "total": len(questions),
    }

    header = "自动生成，请勿手改。来源 tools/source/prob_source.json → python tools/build_prob.py"
    write_js(os.path.join(DATA, "questions.js"), header, "PPT_QUESTIONS", questions)
    write_js(os.path.join(DATA, "review.js"), header, "REVIEW_DATA", review)
    write_js(os.path.join(DATA, "bank_meta.js"), header, "BANK_META", meta)
    write_js(os.path.join(DATA, "labs.js"), header, "EXAM_BIG", big)

    print("题库合计 %d 题：%s" % (len(questions), dict(stats)))
    print("章节 %d 章 / 小节 %d 个 / 知识点 %d 个" % (
        len(review), sum(len(c["sections"]) for c in review),
        sum(len(s.get("points", [])) for c in review for s in c["sections"])))
    print("考试大题 %d 组 / %d 题" % (len(big["groups"]), sum(len(g["items"]) for g in big["groups"])))


if __name__ == "__main__":
    main()
