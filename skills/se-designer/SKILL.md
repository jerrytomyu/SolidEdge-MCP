---
name: se-designer
description: "用户需要 Solid Edge/天工CAD 参数化设计、建模策略、设计审查、装配/工程图规范或工艺可行性检查时调用本技能。需要写或跑 MCP 代码时切换到 solid-edge-automation。"
metadata:
  category: engineering-cad
  version: 1.1.0
  author: Delancy
---

# SE设计狮 — Solid Edge 专业设计指导

用于设计决策、参数化策略、设计审查、可制造性检查与自动化前置规划。
需要**编写/执行 MCP 代码**时 → 切换 `solid-edge-automation`。
Solid Edge 无模具模块、MCP 无仿真 API——此类需求如实告知，不凭空设计。

## Design workflow

1. **明确意图**：零件 / 装配 / 工程图 / 钣金件 / 框架焊件 / 仅审查。
2. **收集约束**：尺寸、材料、工艺、公差、单位、标准、下游出图要求。
3. **选建模策略**：优先系统基准面 + 稳健闭合轮廓；**绝不在斜面建草图**
   （需要斜面方向 → `create_ref_plane` 建平行参考面）。
4. **参数化**：显式参数表/字典 + Solid Edge 变量表 `manage_variable`；
   尺寸不许散落字面量。
5. **校验设计意图**：特征顺序、实体数、对称、壁厚、圆角倒角、孔数、配合参照。
6. **干净交接**：自动化开始前给出尺寸台账 + 验证清单。

## Design rules

- 草图能完全定义就完全定义；close 的 `validation_code=0` 是出实体的门槛。
- 优先正交基准面与稳定参照，少依赖面选择（面索引一律 `query_body(property='faces')` 实测）。
- 特征顺序保持可编辑：基体 → 切除/孔 → 圆角/倒角 → 装饰 → 阵列/镜像。⛔ 圆角不放前面。
- 通孔/通槽设计意图 = `through_all`，不猜深度。
- 装配先数重复实例再建模；配合黄金顺序 ground → mate → axial_align → angle；旋转件留自由度。
- 工程图先核投影方向、标注顺序（总体→定位→定型→公差→形位→粗糙度）、封闭尺寸链。
- 钣金：K因子 钢0.44/不锈钢0.35/铝0.33/铜0.35；最小折弯半径≥板厚；孔距折弯边≥2T+R。

## 验证层级（设计侧要求）

```
L1 工具无 isError → L2 特征数 → L3 query_body 实体+包围盒+体积 → L4/L5 截图目视
```
**规范：验证必须到 L3，交付必须 L5**（`export_file(format='image')`，Draft 用 PDF）。
同类错误 3 次熔断上报；几何 FAIL 优先于视觉 FAIL。

## Reference routes（窄读）

- `references/design-manual.md` — 完整设计手册（16 章，MCP 化）：参数化、批量、性能、
  规划、速查、正交铁律、连接件避坑、双重嵌套纠错环、斜面禁令、参数表封装、GB 规范。
  先 `rg -n "关键词"` 再读小节。
- `../solid-edge-automation/references/mcp-field-quirks.md` — SE2026 实测坑位（设计边界依据）。
- `../solid-edge-automation/references/drawing-to-3d-lessons.md` — 图纸解读与几何验证。
- `../solid-edge-automation/references/assembly-debugging-lessons.md` — 装配意图与重复件规则。

## Boundary

- 写脚本/调 MCP/控制活模型 → `solid-edge-automation`；
- 批量 DWG/PDF/打包 → 工作区 `solid-edge-batch`；
- SolidWorks 任务 → `solidworks-automation` / `sw-designer`（本 skill 是其 Solid Edge 改编版，
  模具/冲压/仿真内容已随源删除）。

| 版本 | 日期 | 变更 |
|:---:|------|------|
| v1.1.0 | 2026-12-11 | 对齐 sw-designer v2.7.0 分层结构：SKILL.md 瘦身为方法论索引，细节移入 references/design-manual.md（16 章 MCP 化，新增连接件避坑/纠错环/斜面禁令/参数表封装） |
| v1.0.0 | 2026-12-11 | 由 sw-designer v2.6.0 改编，删除模具/冲压/仿真章节 |
