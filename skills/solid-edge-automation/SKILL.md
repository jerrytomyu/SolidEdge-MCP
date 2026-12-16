---
name: solid-edge-automation
description: "用户需要通过 SolidEdge-MCP（119 工具）驱动 Solid Edge 2026 自动建模、装配、钣金、曲面、结构框架、工程图、参数化、批量导出时调用本技能。仅设计决策而无实现时用 se-designer。"
metadata:
  category: engineering-cad
  version: 1.1.0
  author: Delancy
---

# Solid Edge Automation（SolidEdge-MCP）

用于需要**可执行的 Solid Edge 自动化**或活动 MCP 会话的任务：零件、装配、钣金、曲面、
焊件框架、工程图、导出。纯设计决策/参数化方法论 → 用 `se-designer`。
Solid Edge **没有模具设计模块，MCP 未暴露 Simulation/Flow API**——此类需求如实告知。

## Operating rules（操作铁律）

- **唯一入口**：`manage_connection(action='connect', start_if_needed=True)` 复用运行中的实例；
  结束 `disconnect`（`quit` 丢未保存工作，须先确认）。
- **文档复用**：先 `diagnose_api` 确认活动文档；`create_document` 只在需要新文档时调用；
  多任务共用同一连接，用完 `close_document(scope='active', save=True)`。
- **单位**：一切坐标/长度=**米**，角度=**度**。用户口径 mm 时显式 `/1000`。
- **索引**：参考平面 **1-based**（1=Top/XY, 2=Right/YZ, 3=Front/XZ, 4+=用户平面）；
  面/边/特征/视图/组件/轮廓 **0-based**。
- **模态框是头号杀手**：文件不存在、覆盖未带 `overwrite=True`、`run_macro` 缺文件 →
  Solid Edge 弹模态框**阻塞服务器全部后续调用**。传路径前查存在性；保存/导出永远
  `overwrite=True`；`convert_by_file_path` 在 SE2026 整体禁用（改 open + export_file）。
- **写前指纹、写后断言（W-A-R）**：修改前 `query_body(property='spatial_context')`
  记录实体数/包围盒；执行后 `recompute(scope='model')`，再读指纹硬断言预期变化。
  **禁止凭返回值报成功**（SE2026 实测：ordered 钣金 flange 记录特征却不出几何）。
- **断言失败即熔断**：输出已执行调用序列+查询结果，提出具体回退方案；
  严禁静默捕获，严禁"3D 改不动就去工程图硬改标注"。
- **反幻觉**：只调用 tools/list 的 119 个工具；描述标注 `(unsupported: ...)` 的方法一律不用；
  不确定就窄读 `references/automation-manual.md`（schema 自动生成）或先小步实测。
  注意 `list_features` 并不存在——特征名用 `diagnose_feature_tool` 读。
- **诚实交付**：区分完成的几何、仅标记、近似、unsupported；未切穿不许叫通孔。

## Recommended workflow

1. **能力预检**：模型能否看图/PDF；Solid Edge 是否在跑。图纸驱动任务先确认图纸来源与目视验证方式。
2. **建尺寸台账**：Exact / Inferred / Designer choice / Unsupported 四类分开。
   bbox 吻合≠正确——凹槽、环带、PCD 孔、倒角、槽底高都要入账。
3. **选执行路径**：
   - 标准链：`manage_sketch(create)` → `draw(...)` → `close(closed=True)`（validation_code=0）→ 实体特征；
   - 通孔/通槽一律 `method='through_all'`；独立切除用 `create_extruded_cutout` 等专用工具；
   - MCP 覆盖不了的（变量圆角、FaceSet、圆形阵列）→ Tier 2 组合技巧或 Tier 3 `run_macro`/UI。
4. **执行并验证**：每个关键特征后 recompute + L3 断言；交付前 L5 目视
   （`camera_control` + `export_file(format='image')`，仅 3D 窗口可用）。
5. **如实报告**：附验证数据（实体数/包围盒/体积/文件字节数）与截图。

## 工具域速览（119）

| 域 | 代表工具 |
|----|---------|
| 连接/应用 | `manage_connection` `app_config` `app_command` `run_macro` `get_active_command` `undo_redo` |
| 文档 | `create_document` `open_document` `save_document` `close_document` `import_file` `export_file` |
| 草图 | `manage_sketch` `draw` `sketch_constraint` `sketch_modify` `sketch_advanced_modify` `sketch_project` `draw_3d_line` |
| 添加特征 | `create_extrude` `create_revolve` `create_sweep` `create_loft` `create_helix` `create_primitive` `add_body` |
| 切除特征 | `create_extruded_cutout` `create_revolved_cutout` `create_normal_cutout` `create_hole` `create_slot` `create_lofted/swept/helix/primitive_cutout` |
| 修饰 | `create_round` `create_chamfer` `create_blend` `create_draft_angle` `create_thread` `create_surface_mark` `create_reinforcement` `create_split` |
| 阵列/镜像 | `create_pattern`（仅 rectangular_ex/user_defined） `create_mirror`（仅 basic） |
| 曲面 | `create_extruded/revolved/lofted/swept_surface` `create_bounded_surface` `thicken` |
| 参考几何 | `create_ref_plane` `create_ref_plane_on_curve` `create_ref_plane_tangent` |
| 钣金 | `create_sheet_metal_base` `create_flange` `create_bend` `create_contour_flange` `create_dimple` `create_louver` `create_stamped` `sheet_metal_misc` |
| 焊件/线束 | `structural_frame`（3D 线路径） `wiring` |
| 装配 | `add_assembly_component` `manage_component` `transform_component` `set_component_orientation` `add_assembly_constraint` `add_assembly_relation` `manage_relation` `query_component` `assembly_feature` `virtual_component` |
| 工程图 | `manage_sheet` `add_drawing_view` `manage_drawing_view` `add_dimension_annotation` `add_2d_dimension` `add_annotation` `add_symbol_annotation` `draw_sheet_geometry` `query_sheet` `create_table` `add_smart_frame` `print_control` |
| 查询/度量 | `query_body` `query_face` `query_edge` `query_bspline` `measure` `diagnose_api` `diagnose_feature_tool` |
| 特征树/参数 | `manage_feature` `manage_feature_tree` `edit_feature_extent` `manage_variable` `manage_property` `manage_material` `set_appearance` `recompute` |
| 视图/相机 | `camera_control` `set_camera` `display_control` |

## SE2026 实测要点（易错处）

- **钣金**：`create_sheet_metal_base` 只有 `type='tab'` 可靠（flange/contour_advanced E_FAIL）；
  边线法兰必须**建基体前** `manage_feature_tree(action='set_mode', mode='synchronous')`，
  再 `create_flange(method='sync')`；展开 `export_file(format='flat_dxf')` 实测 OK。
- **工程图**：零件已存盘且活动 → `manage_sheet(action='create_drawing', views=[...])`
  是唯一 MCP 可靠路线（自动 ModelLink）；直接开 .dft 无 model link；
  `format='image'` 对 Draft 报错（验收用 PDF）；尺寸标注吸附最近图元——先 move 视图再给两点。
- **装配**：干涉检查 `query_component(property='interference')` 实测不可达（out 参数拿不到）
  → bounding_box 粗判 + 截图目视；`assembly_feature` 的 mirror/pattern E_ACCESSDENIED。
- **视图**：命名视图只有 Iso/Top/Front/Right；Bottom/Back/Left 用对面视图 + rotate 180°。
- **草图（对称件/多环）**：`draw` 负坐标会丢负号 → 只画正侧再 `sketch_modify` mirror/rotate 补对称；
  spline 围环末点必须重复首点才闭合；同一草图多条闭合环可一次 `create_extruded_cutout` 全切。
  详见 `references/mcp-field-quirks.md` §2/§3。

## References（窄读，勿整读）

- `references/automation-manual.md` — **119 工具全量 API 手册**（由 tools/list schema 脚本生成，
  含每工具参数表/枚举/默认值/unsupported 标注）。先 `rg -n "关键词"` 定位再读小节。
- `references/mcp-field-quirks.md` — **SE2026 真机怪癖实证**：模态框阻塞、钣金 E_FAIL/sync 路线、
  Draft 无 model link、interference 不可达、尺寸吸附打法、排查套路。调用报 E_FAIL /
  "No model link found" / "Cannot access view object" 时先读它。
- `references/drawing-to-3d-lessons.md` — 图纸→零件：bbox 不可信、DXF 文本尺寸优先、
  多轮廓通孔、体积校准、ground-truth STEP 对比。
- `references/assembly-debugging-lessons.md` — 装配调试：重复实例计数、实际变换摆位、
  截图验证环、过程留痕。
- `examples/01_basic_part.py` `02_assembly.py` `03_drawing.py` `04_sheet_metal.py`
  （共用 `examples/_mcp_client.py`，全部真机跑通）
- `test-prompts.json` — 4 条技能自测用例（含诚实性用例）。

## 与 se-designer 的分工

本 skill 管**怎么写代码**（MCP 调用、铁律、实测坑位）；`se-designer` 管**怎么设计才对**
（方法论、验证层级、GB 规范）。批量 DWG/PDF 转换用工作区 `solid-edge-batch` 技能。
