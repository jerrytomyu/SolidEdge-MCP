# Solid Edge Skills（由 SolidWorks skills 改编）

来源：工作区 `skills/solidworks-automation`（**v5.5.0**）与 `skills/sw-designer`（**v2.7.0**）。
按用户要求：**只改代码相关内容并对应 SolidEdge-MCP 真实工具；删除模具设计内容；不动源文件。**

v1.1.0（2026-12-11）对齐源技能最新版的**分层结构**（SKILL.md 精简索引 + references 窄读手册）：
新增 `references/` 体系——API 手册由 tools/list schema **脚本自动生成**（杜绝凭空写），
实测坑位/图纸转3D/装配调试三份 lessons 完成 MCP 化改编（模具/冲压/仿真内容按用户要求删除）。

| 新 skill | 源 skill | 主要变更 |
|----------|----------|---------|
| `solid-edge-automation/` | solidworks-automation v5.5.0 | SKILL.md 瘦身为铁律+工作流+域速览；`references/automation-manual.md`（119 工具全量参数表，脚本生成）、`mcp-field-quirks.md`（Solid Edge 2025 实测 + Solid Edge 2026 复核）、`drawing-to-3d-lessons.md`、`assembly-debugging-lessons.md`、`examples/README.md`（verified 状态）；删除模具/Simulation/Flow |
| `se-designer/` | sw-designer v2.7.0 | SKILL.md 瘦身为方法论索引；`references/design-manual.md` 16 章 MCP 化（含 v2.7.0 新增的连接件避坑、双重嵌套纠错环、斜面禁令、参数表封装章节）；删除冲压模具、模具国标、Simulation/Flow 速查 |

## 改编依据的事实（tools/list 实测导出 + SE2026 真机，2026-12-11）

- MCP server 共 **119 个工具**；无 `list_features`（特征名用 `diagnose_feature_tool` 读）
- 单位一律**米**、角度**度**；参考平面 **1-based**，面/边/特征/视图/组件 **0-based**
- 大量方法标注 unsupported（by_keypoint、可变圆角、圆形阵列、lip、FaceSet、simplify 全部、
  convert_by_file_path@SE2026 等）→ SKILL.md 与手册均有清单
- 模态框风险：文件不存在 / 覆盖未带 overwrite=true / run_macro 缺文件 → 阻塞服务器
- SE2026 实测：钣金 `tab`+synchronous 路线、`create_drawing` 出图路线、Draft 无 image 导出、
  interference 不可达——全部写入 `mcp-field-quirks.md`
- 幻觉 API 扫描：references/SKILL 中所有工具名与 119 工具清单精确比对，零残留

## 再生成 API 手册

`automation-manual.md` 由 `cow\tmp\gen_se_manual.py` + `tmp\se_tools_full.json` 生成；
MCP 工具升级后重跑脚本即可同步。
