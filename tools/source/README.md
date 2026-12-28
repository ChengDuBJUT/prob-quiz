# 数据源说明

本目录的 JSON 从《概率论与数理统计复习平台》单文件 HTML 提取而来（原文件位于微信接收目录 `.../2026-12/概率论与数理统计复习平台/概率论与数理统计复习平台/概率论与数理统计复习平台.html`）。

提取方式：切出 `<script>` 中「数据定义段」（到 `/* 工具函数 */` 之前），在 Node `vm` 里执行后取 `CHAPTERS` / `QUESTIONS` / `GLOSSARY` / `EXAM` / `CARD_MP` 与附录元信息，写成 `prob_source.json`。附录原图的 base64 数据未收入。

同目录的 `工大小卷真题整理.pdf` 是源平台的配套真题文字版，题目已以 `X` 编号收在 `QUESTIONS` 中，无需单独解析。

维护时直接改 `prob_source.json`，再执行 `python tools/build_prob.py`。
