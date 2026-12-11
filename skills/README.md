# Solid Edge Skills（由 SolidWorks skills 改编）

来源：工作区 `skills/solidworks-automation`（v5.3.0）与 `skills/sw-designer`（v2.6.0）。
按用户要求：**只改代码相关内容并对应 SolidEdge-MCP 真实工具；删除模具设计内容；不动源文件。**

| 新 skill | 源 skill | 主要变更 |
|----------|----------|---------|
| `solid-edge-automation/` | solidworks-automation | pywin32 直连代码 → MCP 119 工具调用；删除第九章模具设计、第十章 Simulation、第十一章 Flow Simulation；保留三大铁律/W-A-R/尺寸台账方法论并映射到 MCP 语义 |
| `se-designer/` | sw-designer | 设计方法论保留，代码示例改为 MCP 工具；删除第十一章冲压模具设计、模具国标、Simulation/Flow 速查 |

## 改编时核实的事实（依据 tools/list 实测导出，2026-12-11）

- MCP server 共 **119 个工具**，无 `list_features`（个别工具描述提及但实际未暴露）→ 特征名用 `diagnose_feature_tool` 读取
- 单位一律**米**、角度**度**；参考平面 **1-based**，面/边/特征/视图/组件 **0-based**
- 大量方法在工具描述中标注 unsupported（by_keypoint、可变圆角、圆形阵列、lip、FaceSet 删除、simplify 全部、convert_by_file_path@SE2026 等），已汇总成 SKILL.md 第九章清单
- 模态框风险：文件不存在 / 覆盖未带 overwrite=true / run_macro 缺文件 → 阻塞服务器，铁律1 专门约束
- GB 模板须 `open_document` 打开 .dft（Documents.Add 报 0x800401F3，知识库实测结论）

## 文件

- `solid-edge-automation/SKILL.md` — 主技能（铁律 + 工具域地图 + 各域代码模式 + unsupported 清单）
- `solid-edge-automation/test-prompts.json` — 4 条技能自测提示（含"诚实性"用例）
- `solid-edge-automation/examples/` — 01 零件 / 02 装配 / 03 工程图 / 04 钣金展开（04 替代原 SW 的 Simulation 示例），共用 `_mcp_client.py`
- `se-designer/SKILL.md` — 设计方法论（SE 版）
