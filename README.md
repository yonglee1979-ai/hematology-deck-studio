# Hematology Deck Studio v6.0

面向血液肿瘤与临床医学文献的 **Evidence-as-Code 声明式科研级 PPTX + 汇报伴随包** 工程工作台（5 阶段 Agent Skills + v6.0 编译/统计图/防幻觉核查/像素质检/演讲伴随包全套 CLI）。

## v6.0 核心架构跃升
1. **声明式 Evidence-as-Code 编译器 (`scripts/v6_deck_compiler.py`)**：通过 `deck_spec.json` + `evidence.json` 一键编译全部 7 大科学版式与 4 套医学皮肤，支持 `{{E01.value}}` 证据变量插值与每页 `【数据溯源】` 备注自动装配，从工程源头杜绝数字抄写漂移。
2. **血液学专属科研统计图工厂 (`scripts/v6_med_charts.py`)**：内置 300-DPI 主题同步 **亚组森林图**、**带 Number-at-Risk 风险表的 KM 生存曲线**、**血液学 CR/CRi/PR 堆叠缓解率图** 与 **多臂 3D 高光柱图**，全部支持真排版上下标（`1×10⁻⁵` 零缺字豆腐块）。
3. **确定性数值防幻觉核查器 (`scripts/v6_evidence_verifier.py`)**：自动提取幻灯片内全部百分比、HR、P 值、样本量与科学计数法，与 `evidence.json`/`evidence.md` 交叉比对并标记 `[UNGROUNDED_NUM]`。
4. **3D 资产库复用 + 定时演讲伴随包 (`v6_asset_library.py` / `v6_speaker_kit_gen.py`)**：跨项目检索复用已抠图 3D 玻璃拟态血液学资产；一键按页面复杂度生成 8/15/30 分钟带精准 `MM:SS` 配时的演讲稿与 KOL 答辩预案。
5. **混合 XML + 180-DPI 像素级质检 (`v5_pixel_qa.py`) + 360-DPI PDF 原图无损提取 (`v5_pdf_fig_extract.py`)**：完整保留 v5.0 多主题皮肤、真上下标排版、原图无损提取与像素级留白/裁切/PPTEval 三维评分能力。

## 快速 CLI 工作流
```bash
# 1. 从 deck_spec.json + evidence.json 一键编译多页 PPTX（含自动渲染森林图/KM曲线）
python3 scripts/v6_deck_compiler.py work/deck_spec.json --evidence work/evidence.json --out output_decks/MyDeck.pptx

# 2. 程序化数值防幻觉交叉核查
python3 scripts/v6_evidence_verifier.py output_decks/MyDeck.pptx --evidence work/evidence.json --strict

# 3. 混合 XML + 180-DPI 像素级质检与 PPTEval 三维评分
python3 scripts/v5_pixel_qa.py output_decks/MyDeck.pptx output_decks/previews/

# 4. 一键生成 15 分钟定时演讲稿与 KOL 问答防守预案
python3 scripts/v6_speaker_kit_gen.py output_decks/MyDeck.pptx --evidence work/evidence.json --minutes 15 --out-prefix work/MyDeck

# 5. 注册或检索可复用 3D 玻璃拟态医学资产库
python3 scripts/v6_asset_library.py search aml,flt3,mrd
```
