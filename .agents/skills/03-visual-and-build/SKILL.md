---
name: 03-visual-and-build
description: 调用原生 Nano Banana 定制高清白底医学配图，并批量生成原生可编辑 PPTX 幻灯片。
---

# Phase 3：定制配图与全套原生 PPTX 生成

## 执行步骤
1. **高清配图定制（Nano Banana）**：
   - 针对大纲中需要机制示意、细胞通路、骨髓微环境或高阶信息图的页面，调用内置 `image-generator`（Nano Banana）生成配图并存入 `work/assets/`。
   - **出图红线**：纯白或极浅科技灰背景、3D/半透明医学科研质感、高清透亮、与临床指标紧密结合；严禁廉价卡通感、低清糊图或无意义装饰图。
2. **原生可编辑 PPTX 构建**：
   - 严格按已确认的样片母版、字体、色板与字号，使用 Python（`python-pptx` + `matplotlib`/`seaborn` 绘制高清矢量感森林图/柱状图）生成原生可编辑 `.pptx`，保存至 `output_decks/<课题名>.pptx`。
   - **正文 vs 备注分离**：幻灯片正文底部不堆放冗长参考文献，所有完整出处、统计口径细节与讲解词统一写入每页的 **Speaker Notes（演讲备注）**。
3. **转图准备自检**：
   - 使用 LibreOffice + `pdftoppm` 将成品 `.pptx` 转为逐页 PNG 存入 `output_decks/previews/`，交由 Phase 4 终审。
