---
name: solid-edge-automation
description: Solid Edge（天工CAD）自动化建模skill。通过 SolidEdge-MCP 服务器（119个工具）驱动 Solid Edge COM API，实现零件建模、装配、钣金、曲面、焊件结构框架、工程图出图、参数化变量、材料外观、批量导出（STEP/STL/IGES/PDF/DXF）等。方法论承袭 solidworks-automation（三大铁律 + W-A-R 验证），代码层全部对应 MCP 真实工具。
category: engineering-cad
version: 1.0.0
author: Delancy
---

# 模型能力预检（Model Capability Preflight）

使用本 skill 前，先确认当前 AI 模型/运行时能否直接查看图片/PDF：

- 多模态模型或有截图工具（`vision` / `export_file(format='image')`）：建模前先目视读图提取尺寸。
- 纯文本模型：明确告知用户「本模型无法直接查看图纸，请先提供渲染视图+尺寸表」。**严禁**凭文件名或图注推断未看到的几何。
- 验收必须包含 `export_file(format='image')` 导出的 Iso/Front/Top/Right 截图，与源图纸逐项比对。缺特征（孔、槽、倒角、圆角、重复件）判 **FAIL/PARTIAL**，不得只报"文件已保存"。

# 复杂图纸接单规则

从 PDF/图片自动化建模前，先建一个尺寸台账（dimension ledger）：

- **Exact**：图纸上直接读到的尺寸；
- **Inferred**：由可见尺寸/对称性/中心线推导；
- **Designer choice**：缺失值保守选取，输出中标注；
- **Unsupported**：MCP 工具描述中明确标注 unsupported 的操作（见文末清单），如实声明"仅标记/未执行"，绝不谎称已完成。

# <system_directives>

**你是一个严格的 Solid Edge 自动化执行引擎。以下三大铁律为最高优先级约束，与 MCP 工具的真实能力严格对应，禁止凭空编写 API。**

## ⛔ 铁律 1：单例连接与文档生命周期（绝对禁止违规）

| 优先级 | 方法 | 适用 |
|--------|------|------|
| 1st | `manage_connection(action='connect', start_if_needed=True)` | **唯一入口**，复用运行中的 Solid Edge 实例 |
| 结束 | `manage_connection(action='disconnect')` / `quit` | quit 会丢弃未保存工作，须先确认 |

- **文档复用**：操作前确认活动文档（`diagnose_api` 可查当前文档类型）；`create_document` 仅在需要新文档时调用，新文档自动成为活动文档。
- **多任务**：在同一连接里依次执行，用完 `close_document(scope='active', save=True)`。
- **模态对话框是头号杀手**：Solid Edge 对"文件不存在/文件已存在/覆盖确认"会弹模态框，**阻塞服务器后续所有调用**。因此：
  - `save_document`/`export_file` 覆盖已有文件必须显式 `overwrite=true`；
  - `convert_by_file_path` 在 Solid Edge 2026 上写不出文件（工具描述明确 refused），**改用 open_document + export_file**；
  - `run_macro` 传入不存在的文件会弹路径标题的模态框——先确认文件存在。

```python
# ❌ 禁止：不带 overwrite 就保存到已存在的路径
save_document(method='save', file_path=r'D:\out\part.par')   # 已存在 → 模态框阻塞
# ✅ 正确
save_document(method='save', file_path=r'D:\out\part.par', overwrite=True)
```

## ⛔ 铁律 2：W-A-R 闭环断言（Write-Assert-Read）

**任何修改操作后必须用只读查询工具做硬断言，禁止"调用返回就报成功"。**

| 层级 | 验证方式 | MCP 工具 | 可靠性 |
|------|---------|----------|--------|
| L1 | 工具返回无 error | 返回值检查 | ⭐ 低 |
| L2 | 拓扑变化 | `query_body(property='faces'/'edges', …)` 前后对比 total | ⭐⭐ 中 |
| L3 | 实体几何 | `query_body(property='spatial_context')`（实体数/包围盒/中心） | ⭐⭐⭐ 高 |
| L4 | 物理测量 | `query_body(property='user_physical_properties')` + `measure(type='distance'/'angle')` | ⭐⭐⭐⭐ 最高 |
| L5 | 视觉审查 | `export_file(format='image')` / `camera_control` + 截图目视 | ⭐⭐⭐⭐⭐ |

```python
# Write 前：记录指纹
before = query_body(property='spatial_context')      # body count, bounding box

# 执行修改
create_extrude(method='finite', distance=0.05)
recompute(scope='model')

# Assert：硬断言
after = query_body(property='spatial_context')
assert after 的包围盒尺寸符合预期, "W-A-R 断言失败"
```

- 断言失败 → 抛错终止，输出已执行的调用序列与查询结果；**严禁静默捕获、严禁掩饰失败、严禁"3D 改不动就去工程图上硬改标注"**。

## ⛔ 铁律 3：反幻觉（Zero Tolerance）

- **只允许调用 tools/list 返回的 119 个工具**；不确定就先 `memory_search`/读本文档，或直接调用观察返回，禁止凭记忆编造工具名/参数名。
- 工具 description 中标注 **(unsupported: ...)** 的方法一律不用，按提示改用替代方法（见"已知 unsupported 清单"）。
- 草图过约束/欠约束：用 `manage_sketch(action='get_geometry')` 读元素列表核对，再 `sketch_constraint` 补约束；严禁伪造"已约束"。

</system_directives>

---

# 〇、核心约定（与 SolidWorks skill 的最大差异）

1. **单位：米（M）**。所有坐标、长度、半径参数一律传米；角度一律**度**（不是弧度）。mm 建模时 `值/1000`。
2. **索引规则**：
   - 参考平面 **1-based**：`1=Top/XY, 2=Right/YZ, 3=Front/XZ, 4+=用户平面`；
   - 面/边/特征/视图/组件/剖面 **0-based**：`face_index, edge_index, view_index, component_index`。
3. **建模标准链**：`manage_sketch(create, plane)` → `draw(shape=...)` → `manage_sketch(action='close', closed=True)`（`validation_code=0` 才算干净闭合）→ 实体特征工具。
4. **切回实体**：`create_extrude(operation='Cut')` 需要已有基体特征；独立切除优先用 `create_extruded_cutout`。
5. Solid Edge **没有模具设计模块、MCP 未暴露 Simulation/Flow API**——相关需求如实告知用户，不要凭空写。

# 一、工具总览（119 个，按域分类）

| 域 | 代表工具 |
|----|---------|
| 连接/应用 | `manage_connection` `app_config` `app_command` `arrange_windows` `run_macro` `get_active_command` `undo_redo` |
| 文档 | `create_document` `open_document` `save_document` `close_document` `import_file` `export_file` `activate_document` `convert_by_file_path`(2026禁用) |
| 草图 | `manage_sketch` `draw` `sketch_constraint` `sketch_modify` `sketch_advanced_modify` `sketch_project` `draw_3d_line` |
| 实体特征 | `create_extrude` `create_revolve` `create_sweep` `create_loft` `create_helix` `create_primitive` `add_body` `create_hole` `create_slot` |
| 切特征 | `create_extruded_cutout` `create_revolved_cutout` `create_normal_cutout` `create_lofted_cutout` `create_swept_cutout` `create_helix_cutout` `create_primitive_cutout` |
| 修饰特征 | `create_round` `create_chamfer` `create_blend` `create_draft_angle` `create_thread` `create_surface_mark` `create_reinforcement` `create_web_network` `create_split` `face_operation` `delete_topology` |
| 阵列/镜像 | `create_pattern` `create_mirror` |
| 曲面 | `create_extruded_surface` `create_revolved_surface` `create_lofted_surface` `create_swept_surface` `create_bounded_surface` `thicken` |
| 参考几何 | `create_ref_plane` `create_ref_plane_on_curve` `create_ref_plane_tangent` |
| 钣金 | `create_sheet_metal_base` `create_flange` `create_contour_flange` `create_lofted_flange` `create_bend` `create_dimple` `create_louver` `create_drawn_cutout` `create_stamped` `sheet_metal_misc` |
| 焊件 | `structural_frame`（3D草线路径 + `draw_3d_line`） |
| 装配 | `add_assembly_component` `manage_component` `transform_component` `set_component_orientation` `rotate_component` `add_assembly_constraint` `add_assembly_relation` `manage_relation` `query_component` `set_component_appearance` `virtual_component` `assembly_feature` `wiring` |
| 工程图 | `manage_sheet` `add_drawing_view` `manage_drawing_view` `add_dimension_annotation` `add_2d_dimension` `add_annotation` `add_symbol_annotation` `draw_sheet_geometry` `query_sheet` `create_table` `add_smart_frame` `manage_annotation_data` `print_control` `draft_config` |
| 查询/度量 | `query_body` `query_face` `query_edge` `query_bspline` `measure` `diagnose_api` `diagnose_feature_tool` |
| 特征树/参数 | `manage_feature` `manage_feature_tree` `edit_feature_extent` `manage_variable` `manage_property` `manage_material` `set_appearance` `manage_layer` `select_set` `recompute` |
| 视图/相机 | `camera_control` `set_camera` `display_control` |
| 简化 | `simplify`（全部方法 unsupported，在 UI 中做） |

# 二、零件建模

## 2.1 草图

```python
# 在 Top/XY 平面建草图
manage_sketch(action='create', plane='Top')          # 或 plane_index 方式: create_on_plane
draw(shape='rectangle', x1=-0.05, y1=-0.03, x2=0.05, y2=0.03)
draw(shape='circle', center_x=0.0, center_y=0.0, radius=0.01)
draw(shape='arc', center_x=0, center_y=0, radius=0.02, start_angle=0, end_angle=90)
draw(shape='spline', points=[[0,0],[0.01,0.02],[0.03,0.01]])
# 几何约束（元素 1-based，按 get_geometry 顺序）
sketch_constraint(type='geometric', constraint_type='Horizontal',
                  elements=[["line",1],["line",2]])
# 闭合校验：validation_code=0 才能出实体
manage_sketch(action='close', closed=True)
```

草图修改：`sketch_modify(action='fillet'/'chamfer'/'offset'/'rotate'/'scale'/'mirror')`；清理杂点用 `sketch_advanced_modify(action='clean', small_tolerance=0.0001)`。
引用模型几何进草图：`sketch_project(source='edge', face_index=0, edge_index=0)` 或 `source='ref_plane', plane_index=1`。

## 2.2 基础特征

```python
# 拉伸凸台 50mm
create_extrude(method='finite', distance=0.05)
# 对称拉伸 / 薄壁
create_extrude(method='symmetric', distance=0.02)
create_extrude(method='thin_wall', wall_thickness=0.002)
# 旋转：轴必须先 set_axis（闭合草图之前！）
manage_sketch(action='set_axis', x1=0, y1=0, x2=0, y2=0.1)
manage_sketch(action='close', closed=True)
create_revolve(method='full', angle=360)
# 扫描/放样：多个闭合轮廓累积，路径轮廓用 path_profile_index(0-based)
create_sweep(method='solid', path_profile_index=1)
create_loft(method='solid', profile_indices=[0,1])
# 螺旋（弹簧/螺纹线）
create_helix(method='finite', pitch=0.002, height=0.05)
# 原语（无需草图）
create_primitive(shape='cylinder', x1=0, y1=0, z1=0, radius=0.025, depth=0.1)
```

## 2.3 切除与工程特征

```python
create_extruded_cutout(method='through_all')          # 通槽/开口首选贯穿
create_extruded_cutout(method='finite', distance=0.02)
create_hole(method='through_all', x=0.03, y=0.02, diameter=0.008, plane_index=1)
create_round(method='all_edges', radius=0.003)        # 或 on_face / blend
create_chamfer(method='equal', distance=0.002)
create_draft_angle(face_index=2, angle=2, plane_index=1)
create_thread(method='physical', face_index=3)        # diameter/depth 传0自动取面
# 特征名先用 diagnose_feature_tool(feature_index=i) 逐个读取（无 list_features 工具）
create_pattern(method='rectangular_ex', feature_name='ExtrudedProtrusion 1',
                x_count=3, y_count=2, x_spacing=0.02, y_spacing=0.015, plane_index=1)
create_mirror(method='basic', feature_name='ExtrudedProtrusion 1', mirror_plane_index=3)
manage_feature_tree(action='rename', feature_name='ExtrudedProtrusion 1', new_name='底座')
```

## 2.4 参考平面 / 变量 / 材料

```python
create_ref_plane(method='offset', parent_plane_index=1, distance=0.045)
manage_variable(action='set_formula', name='Width', formula='Height * 2')  # 裸数字按文档单位，写 "25 mm" 更保险
manage_material(action='set_by_name', material_name='Steel')
manage_material(action='set_density', density=7850)
set_appearance(target='body_color', red=200, green=60, blue=60)
```

# 三、装配体

```python
create_document(type='assembly')
add_assembly_component(method='basic', file_path=r'D:\parts\shaft.par', x=0, y=0, z=0)
add_assembly_component(method='with_transform', file_path=r'D:\parts\bearing.par',
                       origin_x=0.05, origin_y=0, origin_z=0, angle_x=0, angle_y=0, angle_z=0)
# 配合（组件 0-based，面 0-based）
add_assembly_constraint(type='axial_align', component1_index=0, component2_index=1,
                        face1_index=1, face2_index=0)
add_assembly_constraint(type='mate', component1_index=0, component2_index=2,
                        face1_index=0, face2_index=0)
add_assembly_constraint(type='angle', ..., angle=30)
# 校验（⚠ interference 实测不可达: out 参数 pywin32 拿不到, 见第九章清单）
query_component(property='count')
query_component(property='bom')
query_component(property='bounding_box', component_index=0)   # 重叠粗判
manage_relation(action='list')
```

**配合黄金顺序**（承袭 SW 方法论）：先 `ground` 基准件（`manage_component(action='ground', ground=True)`）→ mate/planar 锚定 → axial_align 对轴 → angle/offset 收尾。移动零件用 `transform_component(method='move', dx=…, dy=…, dz=…)` 或 `set_component_orientation`。

**结构框架（焊件替代）**：

```python
draw_3d_line(x1=0, y1=0, z1=0, x2=0.5, y2=0, z2=0, new_sketch=True)   # 索引0
draw_3d_line(x1=0.5, y1=0, z1=0, x2=0.5, y2=0.4, z2=0)                # 索引1
structural_frame(method='basic', part_filename=r'D:\profiles\rect40x40.par',
                 path_indices=[0, 1])
```

# 四、钣金

⚡ 2026-12-11 真机实测（SE2026/天工）：`create_sheet_metal_base` 的 `flange`/`contour_advanced` 报 E_FAIL，**只有 `tab` 可靠**；边线法兰必须走 **synchronous 文档 + `method='sync'`**（ordered 路线记录特征但不出几何；事后切模式无效）。

```python
create_document(type='sheet_metal')
manage_feature_tree(action='set_mode', mode='synchronous')   # ⛔ 建基体之前切！
manage_sketch(action='create', plane='Top')
draw(shape='rectangle', x1=0, y1=0, x2=0.1, y2=0.06)
manage_sketch(action='close', closed=True)                   # 矩形上 -103 良性,以实体为准
create_sheet_metal_base(type='tab', thickness=0.002, width=0.02)  # width=投影距离,必传>0
recompute(scope='model')
# 大面(100×60)在 face_index 4/5(0-based, query_body faces 核对)
create_flange(method='sync', face_index=4, edge_index=0,
              flange_length=0.02, inside_radius=0.001)
create_bend(method='basic', bend_angle=90)   # 需开放直线草图横跨面
sheet_metal_misc(action='hem', face_index=4, edge_index=2, hem_width=0.005)
sheet_metal_misc(action='convert', thickness=0.002)   # 实体件转钣金
create_stamped(type='bead', depth=0.004)     # 开放线草图 → 加强筋
export_file(format='flat_dxf', file_path=r'D:\out\flat.dxf', overwrite=True)  # 实测OK
```

# 五、曲面

```python
create_extruded_surface(method='finite', distance=0.05)
create_lofted_surface(method='basic', want_end_caps=True)
thicken(method='basic', surface_index=0, thickness=0.002, direction='Both')  # 曲面→实体
```

# 六、工程图（Draft）

⚡ 2026-12-11 真机实测核心路线：**零件保存为文件并设为活动文档** → `manage_sheet(action='create_drawing')` 一步建 model link + 四视图。直接 `open_document` 打开 .dft（含 GB 模板）的文档**没有 model link**，`add_drawing_view` 会报 "No model link found"——MCP 路线下 GB 图框+模型视图组合需走原生 COM（ModelLinks.Add，见知识库）。

```python
# 前提: 零件已存盘且为活动文档
open_document(method='foreground', file_path=r'D:\parts\p.par')
manage_sheet(action='create_drawing',
             views=['Front', 'Top', 'Right', 'Isometric'])   # 自动 ModelLink+摆视图
# 视图管理（0-based view_index, 坐标=图纸空间米）
manage_drawing_view(action='move', view_index=0, x=0.15, y=0.2)
manage_drawing_view(action='set_scale', view_index=3, scale=0.5)
manage_drawing_view(action='show_hidden_edges', view_index=0, show=True)
add_drawing_view(type='projected', parent_view_index=0, fold_direction='Right')
add_drawing_view(type='section', parent_view_index=0, section_type=0)
add_drawing_view(type='detail', parent_view_index=0, center_x=0.1, center_y=0.1, radius=0.01)
# 尺寸: 先 move 视图到已知坐标, 再在其轮廓线附近给两点 → 自动吸附
add_dimension_annotation(type='dimension', x1=0.15, y1=0.15, x2=0.15, y2=0.25)
add_dimension_annotation(type='diameter_dimension', center_x=0.2, center_y=0.1, point_x=0.21, point_y=0.1)
query_sheet(type='dimensions')          # 读回 count 做 W-A-R
add_annotation(type='balloon', x=0.3, y=0.25, text='1')
add_symbol_annotation(type='surface_finish', x=0.18, y=0.22, symbol_type='machined')
add_symbol_annotation(type='geometric_tolerance', x=0.2, y=0.2, tolerance_text='⌀0.05 A B')
create_table(type='parts_list', x=0.3, y=0.1, auto_balloon=True)   # 装配图主价值
# 输出: pdf/dxf 对 Draft 有效; ⚠ image 对 Draft 报 "Cannot access view object"
export_file(format='pdf', file_path=r'D:\out\dwg.pdf', overwrite=True)
print_control(action='print', copies=1, all_sheets=True)
```

**图纸幅面**：A0 1189×841 / A1 841×594 / A2 594×420 / A3 420×297 / A4 297×210 mm。GB 模板路径 `C:\Program Files\NDS\TianGong 2025\Template\GB Metric\GB 公制工程图.dft`（原生 COM 出图路线见知识库 concepts/solid-edge-com-drafting.md）。

# 七、导出与批量

```python
export_file(format='step',      file_path=r'D:\out\part.stp', overwrite=True)
export_file(format='stl',       file_path=r'D:\out\part.stl', overwrite=True)
export_file(format='iges',      file_path=r'D:\out\part.igs', overwrite=True)
export_file(format='parasolid', file_path=r'D:\out\part.x_t', overwrite=True)
export_file(format='jt',        file_path=r'D:\out\part.jt',  overwrite=True)
export_file(format='image',     file_path=r'D:\out\view.png', width=1600, height=1200, overwrite=True)
import_file(file_path=r'D:\in\part.step')             # STEP/IGES/Parasolid → 新文档
```

批量转换（替代 SW skill 的 batch_convert）：循环 `open_document(method='background', file_path=…)` → `export_file(...)` → `close_document(save=False)`。也可使用工作区 `solid-edge-batch` 技能做 .dft→DWG/PDF 批处理。

# 八、结果自审查清单（每次交付必查）

1. 关键特征后 `recompute(scope='model')` 无错误；
2. `query_body(property='spatial_context')`：实体数、包围盒与预期一致；
3. `query_body(property='user_physical_properties')`：体积/质量合理（材料已 `manage_material`）；
4. 输出文件真实存在且 >0 字节（`os.path.getsize`）；
5. `camera_control(action='set_orientation', view='Iso')` + `export_file(format='image')` 导出等轴测，复杂件再补 Front/Top/Right；
6. 目视清单：主体是否出现、比例是否 mm 误当 m、孔/槽/圆角是否齐全、装配是否悬空穿模。

# 九、已知 unsupported 清单（来自工具描述，勿踩）

| 工具 | 不可用方法 | 替代 |
|------|-----------|------|
| `create_extrude`/`create_extruded_cutout`/`create_revolve`/`create_revolved_cutout`/`create_normal_cutout` | `by_keypoint*`（需 KeyPoint 对象） | `finite` / `from_to` / `through_all` / `full` |
| `create_pattern` | `circular_ex`/`duplicate`/`by_fill*`/`by_table*`/`by_curve_ex` | `rectangular_ex` 或 UI 中阵列 |
| `create_mirror` | `sync_ex`（SAFEARRAY byref） | `basic` |
| `create_round`/`create_blend` | `variable`（需 VertexArray） | 等半径 `all_edges`/`on_face`/`surface` |
| `create_reinforcement` | `lip`（需边+侧面+盖面选择） | `rib` 或 UI |
| `create_louver` | `sync` | `basic`（需开放线草图+正 height） |
| `create_surface_mark` 等 | `add_body(method='by_mesh')` | `add_body(method='feature', import_file_path=…)` |
| `delete_topology` | `faces`（无 FaceSet 构造途径） | `hole`/`hole_by_face`/`blend` 或 UI |
| `create_ref_plane` | `angle`（需 Pivot 线性元素）/`three_points`（需 keypoints） | `offset`/`midplane` 或 UI |
| `assembly_feature` | `mirror`/`pattern`（E_ACCESSDENIED） | 零件内做，或 `manage_component(action='mirror'/'pattern')` |
| `simplify` | 全部方法 | UI 中简化 |
| `convert_by_file_path` | SE2026 整体 refused | open + `export_file` |
| `manage_component` | `suppress=False` 无法取消压缩 | UI |
| `query_component` | `property='interference'`（实测：CheckInterference 走 out 参数，pywin32 拿不到） | UI 干涉检查 / bounding_box 重叠粗判 |
| `export_file` | `format='image'` 对 **Draft 文档**报 "Cannot access view object"（实测；零件 3D 窗口正常） | 工程图验收用 `format='pdf'` 转图 |
| `create_sheet_metal_base` | `flange`/`contour_advanced` 实测 E_FAIL（SE2026） | `type='tab'` |
| `create_flange` | ordered 文档/basic 路线记录特征但不出几何（实测） | 先 `set_mode='synchronous'` 建基体，再 `method='sync'` |
| `add_drawing_view` | 直接打开的 .dft 无 model link（实测 "No model link found"） | 零件活动 + `manage_sheet(create_drawing)` |
| `create_loft` | `thin_wall` 之外注意轮廓累积 | 先画多个闭合轮廓 |
| `create_extrude(operation='Intersect')` | 不支持 | 用 Cut 组合 |

# 十、与 SolidWorks skill 的关系

本 skill 由 `skills/solidworks-automation` 的方法论改编而来：三大铁律、W-A-R、尺寸台账、结果自审查等框架保留；所有 SolidWorks pywin32 直连代码（FeatureExtrusion3/SelectByID2/VARIANT 包装/智能路由/VBA 宏生成）替换为 SolidEdge-MCP 工具调用；**模具设计（原第九章）、Simulation（第十章）、Flow Simulation（第十一章）因 Solid Edge 无对应模块/MCP 未暴露 API 而删除**。设计方法论见 `se-designer` skill。
