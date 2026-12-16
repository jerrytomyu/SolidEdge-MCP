# SolidEdge-MCP 工具手册（119 工具全量 API 参考）

> **本文件由脚本从 MCP server `tools/list` 的真实 schema 自动生成**（2026-12-11，
> SolidEdge-MCP @ cow 仓库，fastmcp 4.2.8，Solid Edge 2025 环境快照）。
> 描述与参数逐字来自工具定义，**不含任何人工臆写**。
> **2026-12-16 更新**：仓库 master 回退为上游 SE 2026 原路径（119 工具），并已在
> 真机 Siemens Solid Edge 2026（226.00.11.04）逐项验证；下文
> `create_ref_plane(midplane)` 与 `edit_feature_extent(thin_wall)` 两节已按
> 2026 原生 API 重写，其余「type library 无 X」表述若与真机冲突请以真机为准。
> 用法：先 `rg -n "关键词" references/automation-manual.md` 定位，再读对应小节；不要整读。

## 全局约定（务必先读）

- **单位：米（m）**。所有坐标/长度/半径一律米；**角度：度**。mm 建模时 `值/1000`。
- **索引**：参考平面 **1-based**（1=Top/XY, 2=Right/YZ, 3=Front/XZ, 4+=用户平面）；
  面/边/特征/视图/组件/轮廓 **0-based**。
- **unsupported**：描述中标注 `(unsupported: ...)` 的方法不可调用，按描述用替代方法。
- **模态框风险**：文件不存在 / 覆盖未带 `overwrite=true` / `run_macro` 缺文件 →
  Solid Edge 弹模态对话框**阻塞服务器全部后续调用**。
- 建模标准链：`manage_sketch(create)` → `draw(...)` → `manage_sketch(close, closed=True)`
  （`validation_code=0`）→ 实体特征。

## 目录

1. **连接与应用控制**（9 个）：`manage_connection` `app_command` `app_config` `arrange_windows` `get_active_command` `run_macro` `undo_redo` `diagnose_api` `diagnose_feature_tool`
2. **文档生命周期与导入导出**（8 个）：`create_document` `open_document` `close_document` `save_document` `activate_document` `import_file` `export_file` `convert_by_file_path`
3. **草图创建与编辑**（7 个）：`manage_sketch` `draw` `sketch_modify` `sketch_advanced_modify` `sketch_constraint` `sketch_project` `draw_3d_line`
4. **实体添加特征**（7 个）：`create_extrude` `create_revolve` `create_helix` `create_loft` `create_sweep` `create_primitive` `add_body`
5. **实体切除特征**（9 个）：`create_extruded_cutout` `create_revolved_cutout` `create_normal_cutout` `create_lofted_cutout` `create_swept_cutout` `create_helix_cutout` `create_primitive_cutout` `create_hole` `create_slot`
6. **修饰特征**（11 个）：`create_round` `create_chamfer` `create_blend` `create_draft_angle` `create_thread` `create_surface_mark` `create_reinforcement` `create_web_network` `create_split` `face_operation` `delete_topology`
7. **阵列与镜像**（2 个）：`create_pattern` `create_mirror`
8. **曲面**（6 个）：`create_extruded_surface` `create_revolved_surface` `create_lofted_surface` `create_swept_surface` `create_bounded_surface` `thicken`
9. **参考几何**（3 个）：`create_ref_plane` `create_ref_plane_on_curve` `create_ref_plane_tangent`
10. **钣金**（10 个）：`create_sheet_metal_base` `create_flange` `create_contour_flange` `create_lofted_flange` `create_bend` `create_dimple` `create_louver` `create_drawn_cutout` `create_stamped` `sheet_metal_misc`
11. **焊件结构框架与线束**（2 个）：`structural_frame` `wiring`
12. **装配**（12 个）：`add_assembly_component` `manage_component` `query_component` `set_component_appearance` `transform_component` `set_component_orientation` `rotate_component` `add_assembly_constraint` `add_assembly_relation` `manage_relation` `virtual_component` `assembly_feature`
13. **工程图 Draft**（14 个）：`manage_sheet` `add_drawing_view` `manage_drawing_view` `add_annotation` `add_dimension_annotation` `add_symbol_annotation` `add_2d_dimension` `draw_sheet_geometry` `query_sheet` `create_table` `add_smart_frame` `manage_annotation_data` `print_control` `draft_config`
14. **查询与度量**（6 个）：`measure` `query_body` `query_face` `query_edge` `query_bspline` `recompute`
15. **特征树与参数**（9 个）：`manage_feature` `manage_feature_tree` `edit_feature_extent` `manage_variable` `manage_property` `manage_material` `set_appearance` `manage_layer` `select_set`
16. **视图与相机**（3 个）：`camera_control` `set_camera` `display_control`
17. **模型简化**（1 个）：`simplify`

---

# 第1章 连接与应用控制（9 个工具）

### `manage_connection`

> Manage the Solid Edge application connection.
>
> connect: attach to a running instance (start_if_needed launches one).
> disconnect: drop the COM reference. quit: exit Solid Edge (unsaved work
> may be lost). activate: bring the window to the foreground.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| action | string | `'connect'` | connect \| disconnect \| quit \| activate |
| start_if_needed | boolean | `True` | - |

### `app_command`

> Drive the Solid Edge command engine.
>
> start: run command_id (Solid Edge command constant).
> abort: cancel the running command (abort_all cancels nested ones too).
> idle: let Solid Edge process pending events.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| action | string | - | **必填** start \| abort \| idle |
| command_id | integer | `0` | - |
| abort_all | boolean | `True` | - |

### `app_config`

> Get or set application-level settings.
>
> set_performance: delay_compute/screen_updating/interactive/display_alerts
> (None leaves a flag unchanged). set_status_bar: text. set_visible: visible.
> get_global/set_global: parameter (ApplicationGlobalConstants) [+ value].
> get_template/set_template: doc_type 1=Part, 2=Draft, 3=Assembly,
> 4=SheetMetal [+ template_path].

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| property | string | - | **必填** set_performance \| get_environment \| get_status_bar \| set_status_bar \| get_visible \| set_visible \| get_global \| set_global \| get_template \| set_template |
| delay_compute | ? | - | - |
| screen_updating | ? | - | - |
| interactive | ? | - | - |
| display_alerts | ? | - | - |
| text | string | `''` | - |
| visible | boolean | `True` | - |
| parameter | integer | `0` | - |
| value | number | `0.0` | - |
| doc_type | integer | `1` | - |
| template_path | string | `''` | - |

### `arrange_windows`

> Arrange open document windows. style: 1=Tiled, 2=Horizontal, 4=Vertical, 8=Cascade.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| style | integer | `1` | - |

### `get_active_command`

> Return the currently active Solid Edge command (read-only).

### `run_macro`

> Run a VBA macro file (.vba/.exe path) in Solid Edge.
>
> The file must exist. Solid Edge answers a missing one with a modal dialog
> titled with the path, which blocks the server until somebody clicks it.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| filename | string | - | **必填** |

### `undo_redo`

> Undo or redo the last operation in the active document.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| action | string | `'undo'` | undo \| redo |

### `diagnose_api`

> Inspect the COM connection and active document (type, collections, methods).

### `diagnose_feature_tool`

> Inspect a Models entry (0-based feature_index): type, properties, methods.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| feature_index | integer | `0` | - |

# 第2章 文档生命周期与导入导出（8 个工具）

### `create_document`

> Create a new document of the given type; it becomes the active document.
>
> template: optional template file path, which must exist (None uses the
> Solid Edge default).

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| type | string | `'part'` | part \| assembly \| sheet_metal \| draft \| weldment |
| template | ? | - | - |

### `open_document`

> Open an existing document.
>
> foreground/background: file_path (must exist). with_template: file_path +
> template. dialog: shows the Solid Edge open dialog (optional filename
> preset, dialog_title).

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'foreground'` | foreground \| background \| with_template \| dialog |
| file_path | string | `''` | - |
| template | string | `''` | - |
| filename | ? | - | - |
| dialog_title | ? | - | - |

### `close_document`

> Close the active document or all documents.
>
> save=False discards unsaved changes. scope='all' closes every open
> document, including ones you did not create; if any has unsaved changes it
> is refused and they are named, unless discard_unsaved=true.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| scope | string | `'active'` | active \| all |
| save | boolean | `True` | - |
| discard_unsaved | boolean | `False` | - |

### `save_document`

> Save the active document.
>
> save: in place, or Save As when file_path is given.
> copy_as: write a copy to file_path (required) and keep the current file active.
> overwrite: required to replace an existing file. Without it the call is
> refused, because Solid Edge would raise a modal overwrite prompt that
> blocks the server until someone clicks it.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'save'` | save \| copy_as |
| file_path | ? | - | - |
| overwrite | boolean | `False` | - |

### `activate_document`

> Make an open document active, by document name or 0-based index.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| name_or_index | ? | - | **必填** |

### `import_file`

> Import an external CAD file (STEP, IGES, Parasolid, ...) as a new document.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| file_path | string | - | **必填** |

### `export_file`

> Export the active document to file_path.
>
> Writing over an existing file is refused unless overwrite=true: Solid Edge
> answers one with a modal prompt that blocks every later call.
> plmxml: also ini_file_path. image: screenshot at width x height pixels.
> flat_dxf needs a sheet metal part; pdf/dxf work best on drafts.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| format | string | `'step'` | step \| stl \| iges \| pdf \| dxf \| parasolid \| jt \| flat_dxf \| prc \| plmxml \| image |
| file_path | string | `''` | - |
| ini_file_path | string | `''` | - |
| width | integer | `800` | - |
| height | integer | `600` | - |
| overwrite | boolean | `False` | - |

### `convert_by_file_path`

> Convert a CAD file by extension (e.g. .par -> .step) -- refused on Solid Edge
> 2026, where Application.ConvertByFilePath writes nothing; open the file and use
> export_file.
>
> input_path must exist and output_path must not, unless overwrite=true:
> Solid Edge answers a missing input or an existing output with a modal
> prompt that blocks every later call.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| input_path | string | - | **必填** |
| output_path | string | - | **必填** |
| overwrite | boolean | `False` | - |

# 第3章 草图创建与编辑（7 个工具）

### `manage_sketch`

> Create, close, or configure the active 2D sketch.
>
> create: on named plane (Top=XY, Right=YZ, Front=XZ).
> create_on_plane: 1-based plane_index (1=Top/XY, 2=Right/YZ, 3=Front/XZ,
> 4+ = user planes). close: finish the profile; closed=True validates a
> closed region (needed for solids) and returns 'validation_code' (0=clean).
> set_axis: revolve axis from (x1,y1) to (x2,y2) in meters.
> set_visibility: visible. get_geometry: ordered element list.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| action | string | `'create'` | create \| close \| create_on_plane \| set_axis \| set_visibility \| get_geometry |
| plane | string | `'Top'` | Top \| Front \| Right \| XY \| XZ \| YZ |
| plane_index | integer | `1` | - |
| x1 | number | `0.0` | - |
| y1 | number | `0.0` | - |
| x2 | number | `0.0` | - |
| y2 | number | `0.0` | - |
| visible | boolean | `False` | - |
| closed | boolean | `True` | - |

### `draw`

> Draw one element in the active sketch. Meters; angles in degrees.
>
> line/construction_line/rectangle/circle_2pt: (x1,y1)-(x2,y2).
> circle: center_x/y + radius. arc: center + radius + start/end_angle.
> polygon: center + radius + sides. ellipse: center + major/minor_radius + angle.
> spline: points [[x,y],...]. arc_3pt: (x1,y1) start, (x2,y2) a point the arc
> passes through, (x3,y3) end. circle_3pt: three points. point: x,y.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| shape | string | `'line'` | line \| circle \| rectangle \| arc \| polygon \| ellipse \| spline \| arc_3pt \| circle_2pt \| circle_3pt \| point \| construction_line |
| x1 | number | `0.0` | - |
| y1 | number | `0.0` | - |
| x2 | number | `0.0` | - |
| y2 | number | `0.0` | - |
| x3 | number | `0.0` | - |
| y3 | number | `0.0` | - |
| center_x | number | `0.0` | - |
| center_y | number | `0.0` | - |
| radius | number | `0.0` | - |
| major_radius | number | `0.0` | - |
| minor_radius | number | `0.0` | - |
| start_angle | number | `0.0` | - |
| end_angle | number | `360.0` | - |
| angle | number | `0.0` | - |
| sides | integer | `6` | - |
| points | ? | - | - |
| x | number | `0.0` | - |
| y | number | `0.0` | - |

### `sketch_modify`

> Modify all geometry in the active sketch. Meters.
>
> fillet: radius. chamfer/offset: distance. rotate: center_x/y + angle_degrees.
> scale: center_x/y + scale_factor. mirror: axis X or Y (adds mirrored copies).
> paste: paste clipboard geometry.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| action | string | - | **必填** fillet \| chamfer \| offset \| rotate \| scale \| mirror \| paste |
| radius | number | `0.0` | - |
| distance | number | `0.0` | - |
| center_x | number | `0.0` | - |
| center_y | number | `0.0` | - |
| angle_degrees | number | `0.0` | - |
| scale_factor | number | `1.0` | - |
| axis | string | `'X'` | X \| Y |

### `sketch_advanced_modify`

> Specialized sketch operations. Meters.
>
> mirror_spline: axis (axis_x1,axis_y1)-(axis_x2,axis_y2); copy keeps original.
> offset_2d: offset toward point (offset_side_x, offset_side_y) by offset_distance.
> clean: delete stray points/splines/duplicates/tiny elements (< small_tolerance)
> per the clean_* flags.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| action | string | - | **必填** mirror_spline \| offset_2d \| clean |
| axis_x1 | number | `0.0` | - |
| axis_y1 | number | `0.0` | - |
| axis_x2 | number | `0.0` | - |
| axis_y2 | number | `0.0` | - |
| copy | boolean | `True` | - |
| offset_side_x | number | `0.0` | - |
| offset_side_y | number | `0.0` | - |
| offset_distance | number | `0.0` | - |
| clean_points | boolean | `True` | - |
| clean_splines | boolean | `True` | - |
| clean_identical | boolean | `True` | - |
| clean_small | boolean | `True` | - |
| small_tolerance | number | `0.0001` | - |

### `sketch_constraint`

> Add a 2D relation in the active sketch. Element indices are 1-BASED.
>
> geometric: constraint_type plus the elements to relate, named either as
> elements=[["line", 1], ["line", 2]] or as element1_type/element1_index and
> element2_type/element2_index. Type is line/circle/arc/ellipse/spline.
> Horizontal/Vertical take one element, the rest take two.
> keypoint: weld element1 keypoint1 to element2 keypoint2. Keypoints are
> 0=start, 1=end, 2=midpoint (lines/arcs); 0=center (circles).

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| type | string | `'geometric'` | geometric \| keypoint |
| constraint_type | string | `'Horizontal'` | Horizontal \| Vertical \| Parallel \| Perpendicular \| Equal \| Concentric \| Tangent |
| elements | ? | - | - |
| element1_type | string | `'line'` | line \| circle \| arc \| ellipse \| spline |
| element1_index | integer | `0` | - |
| keypoint1 | integer | `0` | - |
| element2_type | string | `'line'` | line \| circle \| arc \| ellipse \| spline |
| element2_index | integer | `0` | - |
| keypoint2 | integer | `0` | - |

### `sketch_project`

> Bring external geometry into the active sketch.
>
> edge/include_edge: 0-based face_index + edge_index. ref_plane: 1-based
> plane_index (1=Top/XY, 2=Right/YZ, 3=Front/XZ). silhouette: body outline.
> region_faces: 0-based face_indices. chain: pick a chain near (x,y) within
> tolerance (meters). to_curve: convert included geometry to curves.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| source | string | - | **必填** edge \| include_edge \| ref_plane \| silhouette \| region_faces \| chain \| to_curve |
| face_index | integer | `0` | - |
| edge_index | integer | `0` | - |
| plane_index | integer | `1` | - |
| face_indices | ? | - | - |
| x | number | `0.0` | - |
| y | number | `0.0` | - |
| tolerance | number | `0.001` | - |

### `draw_3d_line`

> Draw a 3D sketch line (meters) in the active part or assembly.
>
> Lines accumulate in the document's active 3D sketch (new_sketch=true
> starts another) and are the paths structural_frame runs along, named by
> the 0-based index this returns.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| x1 | number | `0.0` | - |
| y1 | number | `0.0` | - |
| z1 | number | `0.0` | - |
| x2 | number | `0.0` | - |
| y2 | number | `0.0` | - |
| z2 | number | `0.0` | - |
| new_sketch | boolean | `False` | - |

# 第4章 实体添加特征（7 个工具）

### `create_extrude`

> Create an extruded protrusion from the active sketch profile.
>
> Lengths in meters. distance: finite/thin_wall/symmetric/by_keypoint.
> wall_thickness: thin_wall. direction 'Symmetric' only for finite/thin_wall
> (others treat it as Normal). from/to_plane_index: required for from_to*
> methods; 1-based (1=Top/XY, 2=Right/YZ, 3=Front/XZ).
> operation applies to 'finite' only: 'Cut' removes material and needs an
> existing base feature; 'Intersect' is unsupported.
> 'by_keypoint' (unsupported: needs a KeyPoint or tangent face object this
> server cannot select); use 'finite' or 'from_to'.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'finite'` | finite \| infinite \| through_next \| from_to \| thin_wall \| symmetric \| through_next_v2 \| from_to_v2 \| by_keypoint \| from_to_single \| through_next_single |
| distance | number | `0.0` | - |
| direction | string | `'Normal'` | Normal \| Reverse \| Symmetric |
| operation | string | `'Add'` | Add \| Cut \| Intersect |
| wall_thickness | number | `0.0` | - |
| from_plane_index | integer | `0` | - |
| to_plane_index | integer | `0` | - |

### `create_revolve`

> Create a revolved protrusion around the sketch's revolve axis.
>
> angle in degrees (used by all but by_keypoint*). wall_thickness in meters
> (thin_wall). The revolve axis always comes from the sketch: set it with
> manage_sketch(action='set_axis') before closing. 'by_keypoint' and
> 'by_keypoint_sync' are unsupported (they
> need a KeyPoint or tangent face object this server cannot select); use
> 'full'. 'full_360' only accepts treatment_type='None' -
> RevolvedProtrusions.Add has no draft or crown slots.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'full'` | full \| finite \| sync \| finite_sync \| thin_wall \| by_keypoint \| full_360 \| by_keypoint_sync |
| angle | number | `360.0` | - |
| wall_thickness | number | `0.0` | - |
| treatment_type | string | `'None'` | None \| Draft \| Crown \| CrownAndDraft |

### `create_helix`

> Create a helical protrusion (springs, threads) from the active sketch.
>
> Lengths in meters. height/revolutions (default height/pitch): non-from_to
> methods. direction (hand): finite only. wall_thickness: *thin_wall.
> from/to_plane_index: required for from_to*; 1-based (1=Top/XY,
> 2=Right/YZ, 3=Front/XZ).

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'finite'` | finite \| sync \| thin_wall \| sync_thin_wall \| from_to \| from_to_thin_wall \| from_to_sync \| from_to_sync_thin_wall |
| pitch | number | `0.0` | - |
| height | number | `0.0` | - |
| revolutions | ? | - | - |
| direction | string | `'Right'` | Right \| Left |
| wall_thickness | number | `0.0` | - |
| from_plane_index | integer | `0` | - |
| to_plane_index | integer | `0` | - |

### `create_loft`

> Create a loft between multiple closed profiles.
>
> profile_indices / guide_profile_indices: 0-based indices into accumulated
> profiles (default: all). wall_thickness in meters (thin_wall).
> guide_profile_indices: with_guides only.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'solid'` | solid \| thin_wall \| with_guides |
| profile_indices | ? | - | - |
| wall_thickness | number | `0.0` | - |
| guide_profile_indices | ? | - | - |

### `create_sweep`

> Create a sweep of a closed profile along a path profile.
>
> path_profile_index: 0-based index of the path profile (default: auto).
> wall_thickness in meters (thin_wall).

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'solid'` | solid \| thin_wall |
| path_profile_index | ? | - | - |
| wall_thickness | number | `0.0` | - |

### `create_primitive`

> Create a primitive solid (no sketch needed).
>
> All coordinates/dimensions in meters. box_two_points: (x1,y1,z1)-(x2,y2,z2)
> corners. box_center: center (x1,y1,z1) + length/width/height.
> box_three_points: three corner points. cylinder: center (x1,y1,z1),
> radius, depth. sphere: center (x1,y1,z1), radius.
> plane_index is 1-based (1=Top/XY, 2=Right/YZ, 3=Front/XZ).

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| shape | string | `'box_two_points'` | box_two_points \| box_center \| box_three_points \| cylinder \| sphere |
| x1 | number | `0.0` | - |
| y1 | number | `0.0` | - |
| z1 | number | `0.0` | - |
| x2 | number | `0.0` | - |
| y2 | number | `0.0` | - |
| z2 | number | `0.0` | - |
| x3 | number | `0.0` | - |
| y3 | number | `0.0` | - |
| z3 | number | `0.0` | - |
| length | number | `0.0` | - |
| width | number | `0.0` | - |
| height | number | `0.0` | - |
| radius | number | `0.0` | - |
| depth | number | `0.0` | - |
| plane_index | integer | `1` | - |

### `add_body`

> Add a new body to the part document.
>
> basic: body_type is passed to Models.AddBody ('Solid'/'Part',
> 'SheetMetal', 'Construction') along with body_name (defaults to 'Body').
> feature: import_file_path, the absolute path of an existing file to
> import the body from (required; copied in via Models.AddCopiedPart).
> construction: construction_index, 0-based into
> doc.Constructions. by_tag: tag. 'by_mesh' (unsupported: needs an array
> of facet vertex coordinates; import the mesh in the Solid Edge UI).

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'basic'` | basic \| by_mesh \| feature \| construction \| by_tag |
| body_type | string | `'Solid'` | Solid \| Part \| SheetMetal \| Construction |
| body_name | string | `''` | - |
| import_file_path | string | `''` | - |
| construction_index | integer | `0` | - |
| tag | string | `''` | - |

# 第5章 实体切除特征（9 个工具）

### `create_extruded_cutout`

> Create an extruded cutout (removes material) from the active sketch.
>
> distance in meters (finite, multi_body). from/to_plane_index: required for
> from_to* methods; 1-based (1=Top/XY, 2=Right/YZ, 3=Front/XZ).
> 'by_keypoint' (unsupported: needs a KeyPoint or tangent face object this
> server cannot select); use 'finite', 'from_to' or 'through_all'.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'finite'` | finite \| through_all \| through_next \| from_to \| from_to_v2 \| by_keypoint \| through_next_single \| multi_body \| from_to_multi_body \| through_all_multi_body |
| distance | number | `0.0` | - |
| direction | string | `'Normal'` | Normal \| Reverse |
| from_plane_index | integer | `0` | - |
| to_plane_index | integer | `0` | - |

### `create_revolved_cutout`

> Create a revolved cutout around the sketch's revolve axis.
>
> angle in degrees. 'by_keypoint' (unsupported: needs a KeyPoint or tangent
> face object this server cannot select); use 'finite' or 'full'.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'finite'` | finite \| sync \| by_keypoint \| multi_body \| full \| full_sync |
| angle | number | `360.0` | - |

### `create_normal_cutout`

> Create a normal cutout (perpendicular to a face) from the active sketch.
>
> distance in meters (finite). from/to_plane_index: required for from_to;
> 1-based (1=Top/XY, 2=Right/YZ, 3=Front/XZ).
> 'by_keypoint' (unsupported: needs a KeyPoint or tangent face object this
> server cannot select); use 'finite' or 'through_all'.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'finite'` | finite \| through_all \| from_to \| through_next \| by_keypoint |
| distance | number | `0.0` | - |
| direction | string | `'Normal'` | Normal \| Reverse |
| from_plane_index | integer | `0` | - |
| to_plane_index | integer | `0` | - |

### `create_lofted_cutout`

> Create a lofted cutout between multiple closed profiles.
>
> profile_indices: optional 0-based indices into accumulated profiles
> (default: all).

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'basic'` | basic \| full |
| profile_indices | ? | - | - |

### `create_swept_cutout`

> Create a swept cutout along a path profile.
>
> path_profile_index: 0-based index of the path profile (multi_body only;
> default: auto).

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'basic'` | basic \| multi_body |
| path_profile_index | ? | - | - |

### `create_helix_cutout`

> Create a helical cutout from the active sketch.
>
> pitch/height in meters. height, revolutions (default height/pitch) and
> direction (hand of helix) apply to finite/sync. from/to_plane_index:
> required for from_to*; 1-based (1=Top/XY, 2=Right/YZ, 3=Front/XZ).

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'finite'` | finite \| sync \| from_to \| from_to_sync |
| pitch | number | `0.0` | - |
| height | number | `0.0` | - |
| revolutions | ? | - | - |
| direction | string | `'Right'` | Right \| Left |
| from_plane_index | integer | `0` | - |
| to_plane_index | integer | `0` | - |

### `create_primitive_cutout`

> Create a primitive cutout (removes material; no sketch needed).
>
> All coordinates/dimensions in meters. box: (x1,y1,z1)-(x2,y2,z2) corners.
> cylinder: center (x1,y1,z1), radius, height. sphere: center, radius.
> plane_index is 1-based (1=Top/XY, 2=Right/YZ, 3=Front/XZ).

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| shape | string | `'box'` | box \| cylinder \| sphere |
| x1 | number | `0.0` | - |
| y1 | number | `0.0` | - |
| z1 | number | `0.0` | - |
| x2 | number | `0.0` | - |
| y2 | number | `0.0` | - |
| z2 | number | `0.0` | - |
| radius | number | `0.0` | - |
| height | number | `0.0` | - |
| plane_index | integer | `1` | - |

### `create_hole`

> Create a hole at (x, y) on a reference plane.
>
> All lengths in meters. depth: finite*, sync*, multi_body. plane_index is
> 1-based (1=Top/XY, 2=Right/YZ, 3=Front/XZ; ignored by finite/from_to*).
> from/to_plane_index: required for from_to/from_to_ex; 1-based.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'finite'` | finite \| through_all \| from_to \| through_next \| sync \| finite_ex \| from_to_ex \| through_next_ex \| through_all_ex \| sync_ex \| multi_body \| sync_multi_body |
| x | number | `0.0` | - |
| y | number | `0.0` | - |
| diameter | number | `0.0` | - |
| depth | number | `0.0` | - |
| direction | string | `'Normal'` | Normal \| Reverse |
| plane_index | integer | `1` | - |
| from_plane_index | integer | `0` | - |
| to_plane_index | integer | `0` | - |

### `create_slot`

> Create a slot from the active sketch profile.
>
> width and depth in meters (depth <= 0 cuts through all). 'basic' cuts a slot
> along an OPEN line path with direction='Normal' (Slots.Add; 'Reverse' records
> a slot that removes nothing on Solid Edge 2026). 'ex' is unsupported;
> 'sync', 'multi_body' and 'sync_multi_body' take width + depth + direction.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'basic'` | basic \| ex \| sync \| multi_body \| sync_multi_body |
| width | number | `0.0` | - |
| depth | number | `0.0` | - |
| direction | string | `'Normal'` | Normal \| Reverse |

# 第6章 修饰特征（11 个工具）

### `create_round`

> Round (fillet) edges of the active solid body.
>
> radius and radii in meters; all face indices are 0-based.
> all_edges: radius on every edge. on_face: radius on the edges of
> face_index. blend / surface_blend: radius between face_index1 and
> face_index2. 'variable' (unsupported: Rounds.AddVariable needs a
> VertexArray naming the vertices each radius applies to, which cannot be
> selected here); use a constant-radius method.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'all_edges'` | all_edges \| on_face \| variable \| blend \| surface_blend |
| radius | number | `0.0` | - |
| face_index | ? | - | - |
| radii | ? | - | - |
| face_index1 | integer | `0` | - |
| face_index2 | integer | `0` | - |

### `create_chamfer`

> Chamfer edges of the active solid body.
>
> Distances in meters; angle in degrees. face_index is 0-based and selects
> the face whose edges are chamfered (ignored by 'equal', which chamfers all
> edges). distance: equal / on_face / angle. distance1 and distance2:
> unequal / unequal_on_face. angle: 'angle' method only.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'equal'` | equal \| on_face \| unequal \| unequal_on_face \| angle |
| distance | number | `0.0` | - |
| face_index | integer | `0` | - |
| distance1 | number | `0.0` | - |
| distance2 | number | `0.0` | - |
| angle | number | `0.0` | - |

### `create_blend`

> Create a blend (face-to-face fillet).
>
> Radii in meters; all face indices are 0-based.
> basic: radius on face_index. surface: radius (required, must be > 0)
> between face_index1 and face_index2. 'variable' (unsupported:
> Blends.AddVariable needs a VertexArray naming the vertices each radius
> applies to, which cannot be selected here); use 'basic' or 'surface'.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'basic'` | basic \| variable \| surface |
| radius | number | `0.0` | - |
| face_index | ? | - | - |
| radius1 | number | `0.0` | - |
| radius2 | number | `0.0` | - |
| face_index1 | integer | `0` | - |
| face_index2 | integer | `0` | - |

### `create_draft_angle`

> Add a draft (taper) to a face, pulled from a reference plane.
>
> angle in degrees. face_index is 0-based. plane_index is the 1-based draft
> (parting) plane: 1=Top/XY, 2=Right/YZ, 3=Front/XZ. side is which way the
> face tapers.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| face_index | integer | - | **必填** |
| angle | number | - | **必填** |
| plane_index | integer | `1` | - |
| side | string | `'inside'` | inside \| outside |

### `create_thread`

> Create a thread on a cylindrical face.
>
> 'basic' is cosmetic; 'physical' cuts real geometry. face_index is 0-based.
> Diameter and depth in meters; leave at 0 to auto-detect from the face.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'basic'` | basic \| physical |
| face_index | integer | `0` | - |
| thread_diameter | number | `0.0` | - |
| thread_depth | number | `0.0` | - |

### `create_surface_mark`

> Emboss or etch the active sketch profile onto the body.
>
> clearance and thickness in meters; face_indices are 0-based. All
> parameters other than the discriminator apply to 'emboss'; 'etch' takes
> the active profile alone.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| type | string | `'emboss'` | emboss \| etch |
| face_indices | ? | - | - |
| clearance | number | `0.001` | - |
| thickness | number | `0.0` | - |
| thicken | boolean | `False` | - |
| default_side | boolean | `True` | - |

### `create_reinforcement`

> Create a reinforcement from the active sketch: a rib or a lip.
>
> thickness in meters (the lip uses it as the lip depth). direction is the
> side material is added to; 'Symmetric' is accepted by 'rib' only.
> 'lip' (unsupported: Lips.Add needs the body edges to run the lip along
> plus a side face and a cap face, which cannot be selected here); use
> 'rib', or add the lip in the Solid Edge UI.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| type | string | `'rib'` | rib \| lip |
| thickness | number | `0.0` | - |
| direction | string | `'Normal'` | Normal \| Reverse \| Symmetric |

### `create_web_network`

> Create a web network from the active sketch (sheet metal / plastic part).
>
> The web geometry comes from the open sketch profiles. thickness (the web
> thickness, required and must be > 0) and depth (the finite web depth) are
> in meters; direction is the side material is added to.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| thickness | number | `0.0` | - |
| depth | number | `0.0` | - |
| direction | string | `'Normal'` | Normal \| Reverse \| Symmetric |

### `create_split`

> Split the solid body with a reference plane into two design bodies.
>
> plane_index is 1-based (1=Top, 2=Right, 3=Front, 4+ = planes made with
> create_ref_plane); the plane has to pass through the body, so it is
> usually an offset plane. Reports the Splits and Models counts afterwards.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| plane_index | integer | `1` | - |

### `face_operation`

> Rotate a face of the solid body about an axis.
>
> angle in degrees. All indices are 0-based. rotate_by_points takes the axis
> from vertex1_index/vertex2_index; rotate_by_edge takes it from edge_index.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| type | string | `'rotate_by_points'` | rotate_by_points \| rotate_by_edge |
| face_index | integer | `0` | - |
| vertex1_index | integer | `0` | - |
| vertex2_index | integer | `0` | - |
| edge_index | integer | `0` | - |
| angle | number | `0.0` | - |

### `delete_topology`

> Remove topology from the body: fill holes, remove blends or faces.
>
> max_diameter in meters; face indices are 0-based. This deletes geometry.
> hole: fills every hole of hole_type up to max_diameter.
> hole_by_face: fills the hole owning face_index.
> blend: removes the blend on face_index.
> 'faces' (unsupported: DeleteFaces.Add takes one FaceSet object and the
> Part API exposes no way to build a FaceSet from face indices); delete the
> faces in the Solid Edge UI.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| type | string | `'hole'` | hole \| hole_by_face \| blend \| faces |
| max_diameter | number | `1.0` | - |
| hole_type | string | `'All'` | All \| Round \| NonRound |
| face_index | integer | `0` | - |
| face_indices | ? | - | - |

# 第7章 阵列与镜像（2 个工具）

### `create_pattern`

> Pattern an existing feature, selected by name (see list_features).
>
> rectangular_ex: x_count/y_count + x_spacing/y_spacing (meters), the
> 1-based plane_index the grid sits on (1=Top/XY, 2=Right/YZ, 3=Front/XZ)
> and rectangle_angle (degrees, grid rotation). user_defined: feature_name
> alone. Every other method is unsupported - circular_ex, duplicate,
> by_fill, by_fill_ex, by_table, by_table_sync and by_curve_ex need
> keypoints, region profiles or Excel tables that cannot be built here.
> Use 'rectangular_ex', or pattern the feature in the Solid Edge UI.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'rectangular_ex'` | rectangular_ex \| circular_ex \| duplicate \| by_fill \| by_table \| by_table_sync \| by_fill_ex \| by_curve_ex \| user_defined |
| feature_name | string | `''` | - |
| x_count | integer | `1` | - |
| y_count | integer | `1` | - |
| x_spacing | number | `0.0` | - |
| y_spacing | number | `0.0` | - |
| count | integer | `1` | - |
| angle | number | `0.0` | - |
| axis_face_index | integer | `0` | - |
| fill_region_face_index | integer | `0` | - |
| x_offsets | ? | - | - |
| y_offsets | ? | - | - |
| curve_edge_index | integer | `0` | - |
| spacing | number | `0.0` | - |
| plane_index | integer | `1` | - |
| rectangle_angle | number | `0.0` | - |

### `create_mirror`

> Mirror a feature across a reference plane, or save a mirrored part.
>
> mirror_plane_index is 1-based (1=Top/XY, 2=Right/YZ, 3=Front/XZ, 4+ = user
> planes). feature_name (see list_features): basic/sync_ex. new_file_name
> (absolute .par path) and link_to_original: save_as_part, which needs
> overwrite=true to replace an existing file.
> 'sync_ex' (unsupported: MirrorCopies.AddSyncEx needs an [in,out] SAFEARRAY
> that COM late binding cannot pass byref); use 'basic'.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'basic'` | basic \| sync_ex \| save_as_part |
| feature_name | string | `''` | - |
| mirror_plane_index | integer | `3` | - |
| new_file_name | string | `''` | - |
| link_to_original | boolean | `True` | - |
| allow_mode_switch | boolean | `False` | - |
| overwrite | boolean | `False` | - |

# 第8章 曲面（6 个工具）

### `create_extruded_surface`

> Create an extruded surface from the active sketch.
>
> distance in meters and direction: finite/by_curves/full. end_caps: finite.
> from/to_plane_index: required for from_to; 1-based (1=Top/XY, 2=Right/YZ,
> 3=Front/XZ). keypoint_type: by_keypoint. treatment_type and draft_angle
> (degrees): full.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'finite'` | finite \| from_to \| by_keypoint \| by_curves \| full |
| distance | number | `0.0` | - |
| direction | string | `'Normal'` | Normal \| Symmetric |
| end_caps | boolean | `True` | - |
| from_plane_index | integer | `0` | - |
| to_plane_index | integer | `0` | - |
| keypoint_type | string | `'End'` | Start \| End |
| treatment_type | string | `'None'` | None \| Draft \| Crown \| CrownAndDraft |
| draft_angle | number | `0.0` | - |

### `create_revolved_surface`

> Create a revolved surface around the sketch's revolve axis.
>
> angle in degrees (all but by_keypoint). keypoint_type: by_keypoint only.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'finite'` | finite \| sync \| by_keypoint \| full \| full_sync |
| angle | number | `360.0` | - |
| want_end_caps | boolean | `False` | - |
| keypoint_type | string | `'End'` | Start \| End |

### `create_lofted_surface`

> Create a lofted surface through the accumulated sketch profiles.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'basic'` | basic \| v2 |
| want_end_caps | boolean | `False` | - |

### `create_swept_surface`

> Create a swept surface along a path profile.
>
> path_profile_index: 0-based index of the path profile (default: auto).

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'basic'` | basic \| ex |
| path_profile_index | ? | - | - |
| want_end_caps | boolean | `False` | - |

### `create_bounded_surface`

> Create a bounded (blue) surface from the accumulated sketch profiles.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| want_end_caps | boolean | `True` | - |
| periodic | boolean | `False` | - |

### `thicken`

> Thicken a construction surface into a solid.
>
> basic: Models.AddThickenFeature over the faces of construction surface
> surface_index (0-based, in document order; make one with
> create_extruded_surface first). thickness in meters; direction is
> 'Both' | 'Normal' | 'Reverse'. sync makes the same call (Thickens.AddSync
> lives on a Model, and a surface-only document has none).

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'basic'` | basic \| sync |
| thickness | number | `0.0` | - |
| direction | string | `'Both'` | - |
| surface_index | integer | `0` | - |

# 第9章 参考几何（3 个工具）

### `create_ref_plane`

> Create a reference plane from a basic geometric definition.
>
> distance and coordinates in meters; angle in degrees. Plane indices are
> 1-based (1=Top/XY, 2=Right/YZ, 3=Front/XZ, 4+ = user planes).
> offset: parent_plane_index + distance + normal_side.
> midplane: required plane1_index and plane2_index, both 1-based; the two
> planes must be parallel and distinct. Runs RefPlanes.AddMidPlane(ParentPlane,
> ParallelPlane, Pivot, PivotOrigin, Local, FlipNormal) natively — member
> exists in the SE 2026 type library and verified on 226.00.11.04 runtime.
> 'angle' (unsupported: RefPlanes.AddAngularByAngle needs a Pivot linear
> element to rotate about) and 'three_points' (unsupported: AddBy3Points
> builds the plane from keypoints of existing edges, not XYZ coordinates);
> use 'offset', or place the plane in the Solid Edge UI.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'offset'` | offset \| angle \| three_points \| midplane |
| parent_plane_index | integer | `1` | - |
| distance | number | `0.0` | - |
| normal_side | string | `'Normal'` | Normal \| Reverse |
| angle | number | `0.0` | - |
| x1 | number | `0.0` | - |
| y1 | number | `0.0` | - |
| z1 | number | `0.0` | - |
| x2 | number | `0.0` | - |
| y2 | number | `0.0` | - |
| z2 | number | `0.0` | - |
| x3 | number | `0.0` | - |
| y3 | number | `0.0` | - |
| z3 | number | `0.0` | - |
| plane1_index | integer | `0` | - |
| plane2_index | integer | `0` | - |

### `create_ref_plane_on_curve`

> Create a reference plane normal to a curve or model edge.
>
> distance/distance_along in meters; ratio is a 0-1 arc-length fraction.
> Non-v2 methods use the active sketch curve with curve_end (or
> keypoint_type) and the 1-based pivot_plane_index (1=Top/XY, 2=Right/YZ,
> 3=Front/XZ). The *_v2 methods instead take a 0-based curve_edge_index, the
> 1-based orientation_plane_index, and normal_side_int (1=left, 2=right).

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'normal_to_curve'` | normal_to_curve \| normal_at_distance \| normal_at_arc_ratio \| normal_at_distance_along \| normal_at_keypoint \| normal_at_distance_v2 \| normal_at_arc_ratio_v2 \| normal_at_distance_along_v2 |
| curve_end | string | `'End'` | Start \| End |
| pivot_plane_index | integer | `2` | - |
| distance | number | `0.0` | - |
| ratio | number | `0.0` | - |
| distance_along | number | `0.0` | - |
| keypoint_type | string | `'End'` | Start \| End |
| curve_edge_index | integer | `0` | - |
| orientation_plane_index | integer | `0` | - |
| normal_side_int | integer | `2` | - |

### `create_ref_plane_tangent`

> Create a reference plane tangent to a face or cylinder.
>
> angle in degrees (tangent_cylinder_angle only). face_index is 0-based;
> parent_plane_index is the 1-based orientation plane (1=Top/XY, 2=Right/YZ,
> 3=Front/XZ). normal_side: parallel_by_tangent. keypoint_type ('Start' or
> 'End'): tangent_cylinder_keypoint / tangent_surface_keypoint.
> normal_side_int (1=left, 2=right): tangent_parallel.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'parallel_by_tangent'` | parallel_by_tangent \| tangent_cylinder_angle \| tangent_cylinder_keypoint \| tangent_surface_keypoint \| tangent_parallel |
| parent_plane_index | integer | `1` | - |
| face_index | integer | `0` | - |
| normal_side | string | `'Normal'` | Normal \| Reverse |
| angle | number | `0.0` | - |
| keypoint_type | string | `'End'` | Start \| End |
| normal_side_int | integer | `2` | - |

# 第10章 钣金（10 个工具）

### `create_sheet_metal_base`

> Create the base feature of a sheet metal part from the active sketch.
>
> All dimensions in meters. thickness applies to every type.
> width: flange (defaults to 0.0), tab, and contour_advanced, where it is
> the flange projection distance and must be > 0. bend_radius: flange and
> contour_advanced (defaults to 0.001). relief_type is accepted for
> contour_advanced but the COM call does not currently consume it.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| type | string | `'flange'` | flange \| tab \| contour_advanced \| tab_multi_profile |
| thickness | number | `0.0` | - |
| width | ? | - | - |
| bend_radius | ? | - | - |
| relief_type | string | `'Default'` | - |

### `create_flange`

> Create a flange on an edge of a sheet metal part.
>
> Lengths and radii in meters; bend_angle in degrees. face_index,
> edge_index (within that face) and ref_face_index are 0-based.
> inside_radius: basic / by_match_face / sync / match_face_with_bend
> (defaults to 0.001 when omitted). bend_angle: basic only.
> bend_deduction: *_bend_calc methods. ref_face_index and bend_radius:
> by_face / by_face_with_bend.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'basic'` | basic \| by_match_face \| sync \| by_face \| with_bend_calc \| sync_with_bend_calc \| match_face_with_bend \| by_face_with_bend |
| face_index | integer | `0` | - |
| edge_index | integer | `0` | - |
| flange_length | number | `0.0` | - |
| side | string | `'Right'` | Left \| Right \| Both |
| inside_radius | ? | - | - |
| bend_angle | ? | - | - |
| bend_deduction | number | `0.0` | - |
| ref_face_index | integer | `0` | - |
| bend_radius | number | `0.001` | - |

### `create_contour_flange`

> Sweep the active sketch profile into a contour flange (sheet metal).
>
> Thickness, radii and deduction in meters. direction is the side the
> material is projected to. face_index and edge_index (0-based) select the
> attachment edge and apply to the sync* methods only. bend_deduction:
> sync_with_bend only.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'ex'` | ex \| sync \| sync_with_bend \| v3 \| sync_ex |
| thickness | number | `0.0` | - |
| bend_radius | number | `0.001` | - |
| direction | string | `'Normal'` | Normal \| Reverse |
| face_index | integer | `0` | - |
| edge_index | integer | `0` | - |
| bend_deduction | number | `0.0` | - |

### `create_lofted_flange`

> Create a lofted flange between two sketch profiles (sheet metal).
>
> Sketch two OPEN profiles (lines/arcs) on different planes, closing each
> with closed=false, then call this. Meters. 'basic' uses a 1 mm bend
> radius, 'advanced' takes bend_radius; thickness is the document's and is
> echoed. 'ex' (AddLoftedFlangeEx) is not driven live and refuses.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'basic'` | basic \| advanced \| ex |
| thickness | number | `0.0` | - |
| bend_radius | number | `0.0` | - |

### `create_bend`

> Bend a sheet metal face along the active sketch line.
>
> The sketch must be an open line across the face: a closed shape is
> refused. bend_angle in degrees; bend_deduction in meters. direction is the
> side the material folds toward; moving_side selects which side of the bend
> line moves. bend_deduction applies to 'with_calc' only.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'basic'` | basic \| with_calc |
| bend_angle | number | `90.0` | - |
| direction | string | `'Normal'` | Normal \| Reverse |
| moving_side | string | `'Right'` | Left \| Right |
| bend_deduction | number | `0.0` | - |

### `create_dimple`

> Create a dimple from the active sketch profile (sheet metal).
>
> depth and punch_tool_diameter in meters. direction is the side the
> material is pushed toward. punch_tool_diameter applies to 'ex' only.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'basic'` | basic \| ex |
| depth | number | `0.0` | - |
| direction | string | `'Normal'` | Normal \| Reverse |
| punch_tool_diameter | number | `0.01` | - |

### `create_louver`

> Create a louver from the active sketch profile (sheet metal).
>
> The sketch must be an open line where the louver runs: a closed shape is
> refused. depth and height in meters; Louvers.Add requires a positive height, so
> 'basic' fails without it. direction is the side the material is formed
> toward. 'sync' (unsupported: Louvers.AddSync needs a target face plus
> origin and orientation coordinate arrays that cannot be supplied here);
> use 'basic'.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'basic'` | basic \| sync |
| depth | number | `0.0` | - |
| height | number | `0.0` | - |
| direction | string | `'Normal'` | Normal \| Reverse |

### `create_drawn_cutout`

> Create a drawn cutout from the active sketch profile (sheet metal).
>
> depth in meters. direction is the side the material is drawn toward.
> 'ex' uses the extended COM overload; both take the same parameters.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'basic'` | basic \| ex |
| depth | number | `0.0` | - |
| direction | string | `'Normal'` | Normal \| Reverse |

### `create_stamped`

> Create a stamped feature from the active sketch: a bead or a gusset.
>
> depth in meters (a bead's height above the sheet; the gusset uses it as
> the material thickness). bead: sketch an OPEN line (on the base plane or a
> plane through the sheet face, either works), then call this; width
> defaults to 1.5 x depth. Beads.Add builds it with a circular, rounded,
> punched-end cross-section.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| type | string | `'bead'` | bead \| gusset |
| depth | number | `0.0` | - |
| width | number | `0.0` | - |

### `sheet_metal_misc`

> Hems, jogs, corner closures, multi-edge flanges, and part conversion.
>
> Lengths in meters, jog_angle in degrees; face/edge indices are 0-based.
> hem: face_index, edge_index, hem_width, bend_radius, hem_type.
> jog: jog_offset, jog_angle, direction, moving_side (uses active sketch).
> close_corner: face_index, edge_index, closure_type.
> multi_edge_flange: face_index, edge_indices, flange_length, side.
> convert: turns the solid part into sheet metal of the given thickness.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| action | string | `'hem'` | hem \| jog \| close_corner \| multi_edge_flange \| convert |
| face_index | integer | `0` | - |
| edge_index | integer | `0` | - |
| hem_width | number | `0.005` | - |
| bend_radius | number | `0.001` | - |
| hem_type | string | `'Closed'` | Closed \| Open \| SFlange \| Curl \| OpenLoop \| ClosedLoop \| CenteredLoop |
| jog_offset | number | `0.005` | - |
| jog_angle | number | `90.0` | - |
| direction | string | `'Normal'` | Normal \| Reverse |
| moving_side | string | `'Right'` | Left \| Right |
| closure_type | string | `'Close'` | Close \| Overlap |
| edge_indices | ? | - | - |
| flange_length | number | `0.0` | - |
| side | string | `'Right'` | Left \| Right \| Both |
| thickness | number | `0.001` | - |

# 第11章 焊件结构框架与线束（2 个工具）

### `structural_frame`

> Create a structural frame from part_filename along path_indices (0-based).
>
> by_orientation additionally takes coord_system_name.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'basic'` | basic \| by_orientation |
| part_filename | string | `''` | - |
| path_indices | ? | - | - |
| coord_system_name | string | `''` | - |

### `wiring`

> Create wire-harness elements in the assembly.
>
> wire: path_indices + path_directions. cable: + wire_indices.
> bundle: + conductor_indices. Both may take split_path_indices/directions.
> splice: x,y,z (meters) + conductor_indices. All indices 0-based.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| type | string | `'wire'` | wire \| cable \| bundle \| splice |
| path_indices | ? | - | - |
| path_directions | ? | - | - |
| conductor_indices | ? | - | - |
| wire_indices | ? | - | - |
| split_path_indices | ? | - | - |
| split_path_directions | ? | - | - |
| description | string | `''` | - |
| x | number | `0` | - |
| y | number | `0` | - |
| z | number | `0` | - |

# 第12章 装配（12 个工具）

### `add_assembly_component`

> Place a component (file_path) into the active assembly.
>
> basic/adjustable: x,y,z position. with_transform: origin_x/y/z + angle_x/y/z.
> family/family_with_transform/family_with_matrix: also family_member_name;
> family_with_matrix uses a 16-element row-major 4x4 matrix.
> by_template: template_name. tube: segment_indices (0-based path segments).
> Positions in meters, angles in degrees.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'basic'` | basic \| with_transform \| family \| family_with_transform \| family_with_matrix \| by_template \| adjustable \| tube |
| file_path | string | `''` | - |
| x | number | `0` | - |
| y | number | `0` | - |
| z | number | `0` | - |
| origin_x | number | `0` | - |
| origin_y | number | `0` | - |
| origin_z | number | `0` | - |
| angle_x | number | `0` | - |
| angle_y | number | `0` | - |
| angle_z | number | `0` | - |
| family_member_name | string | `''` | - |
| template_name | string | `''` | - |
| matrix | ? | - | - |
| segment_indices | ? | - | - |

### `manage_component`

> Modify one assembly component (0-based component_index).
>
> delete removes it. replace: new_file_path, plus replace_all to swap every
> occurrence of that file rather than this one. suppress: suppress flag
> (suppress=False is unsupported - COM offers no way back to the
> SuppressComponent object; unsuppress in the Solid Edge UI).
> reorder: target_index. swap_family: new_member_name. ground: ground flag.
> pattern: linear copies via count, spacing (meters), direction X/Y/Z.
> mirror: plane_index is 1-based (1=Top/XY, 2=Right/YZ, 3=Front/XZ).

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| action | string | - | **必填** delete \| replace \| suppress \| reorder \| make_writable \| swap_family \| ground \| pattern \| mirror |
| component_index | integer | `0` | - |
| new_file_path | string | `''` | - |
| replace_all | boolean | `False` | - |
| suppress | boolean | `True` | - |
| target_index | integer | `0` | - |
| new_member_name | string | `''` | - |
| ground | boolean | `True` | - |
| plane_index | integer | `1` | - |
| count | integer | `1` | - |
| spacing | number | `0.0` | - |
| direction | string | `'X'` | X \| Y \| Z |

### `query_component`

> Read assembly component data (read-only).
>
> list/bom/structured_bom/tree/count ignore component_index.
> Per-component properties use 0-based component_index (default 0).
> 'occurrence' looks up by internal_id instead.
> 'interference' checks component_index against all others, or every
> pair when component_index is omitted.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| property | string | `'list'` | list \| info \| bounding_box \| bom \| structured_bom \| tree \| transform \| count \| is_subassembly \| display_name \| document \| sub_occurrences \| bodies \| style \| is_tube \| adjustable_part \| face_style \| occurrence \| interference \| tube |
| component_index | ? | - | - |
| internal_id | integer | `0` | - |

### `set_component_appearance`

> Set visibility or RGB color (0-255) of a component (0-based index).

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| property | string | - | **必填** visibility \| color |
| component_index | integer | `0` | - |
| visible | boolean | `True` | - |
| red | integer | `0` | - |
| green | integer | `0` | - |
| blue | integer | `0` | - |

### `transform_component`

> Reposition a component (0-based index). Meters.
>
> update_position/set_origin/put_origin: absolute x,y,z.
> move: relative dx,dy,dz.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | - | **必填** update_position \| set_origin \| put_origin \| move |
| component_index | integer | `0` | - |
| x | number | `0` | - |
| y | number | `0` | - |
| z | number | `0` | - |
| dx | number | `0` | - |
| dy | number | `0` | - |
| dz | number | `0` | - |

### `set_component_orientation`

> Set full position + rotation of a component (0-based index).
>
> Position in meters and rotation in degrees, named either way: origin_x/y/z
> with angle_x/y/z, or x/y/z with rx/ry/rz. Whichever set you fill is used,
> so naming the rotation the other way no longer rotates by zero and reports
> success.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | - | **必填** set_transform \| put_euler |
| component_index | integer | `0` | - |
| origin_x | number | `0` | - |
| origin_y | number | `0` | - |
| origin_z | number | `0` | - |
| angle_x | number | `0` | - |
| angle_y | number | `0` | - |
| angle_z | number | `0` | - |
| x | number | `0` | - |
| y | number | `0` | - |
| z | number | `0` | - |
| rx | number | `0` | - |
| ry | number | `0` | - |
| rz | number | `0` | - |

### `rotate_component`

> Rotate a component (0-based index) about the axis from point 1 to point 2.
>
> Axis points in meters, angle in degrees.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| component_index | integer | `0` | - |
| axis_x1 | number | `0` | - |
| axis_y1 | number | `0` | - |
| axis_z1 | number | `0` | - |
| axis_x2 | number | `0` | - |
| axis_y2 | number | `0` | - |
| axis_z2 | number | `0` | - |
| angle | number | `0` | - |

### `add_assembly_constraint`

> Constrain two components (0-based indices) through their faces.
>
> mate / align / planar_align relate planar faces face1_index and
> face2_index (0-based faces of each component's body): mate makes them
> touch, align aligns them. axial_align makes two cylindrical faces
> coaxial. angle takes angle in degrees. All go through
> AssemblyDocument.CreateReference, the documented route.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| type | string | - | **必填** mate \| align \| planar_align \| axial_align \| angle |
| component1_index | integer | `0` | - |
| component2_index | integer | `0` | - |
| mate_type | string | `'Mate'` | - |
| angle | number | `0` | - |
| face1_index | integer | `0` | - |
| face2_index | integer | `0` | - |

### `add_assembly_relation`

> Add a 3D relation between two occurrences (0-based indices).
>
> planar and axial take face1_index/face2_index, the 0-based faces of each
> occurrence's body (list them with the part's face query): planar wants
> planar faces, axial cylindrical ones. orientation 'Antialign' mates
> planar faces (they touch); 'Align' aligns them. offset applies to nothing
> here and must be 0. angular: angle in degrees. gear: ratio1/ratio2.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| type | string | - | **必填** planar \| axial \| angular \| point \| tangent \| gear |
| occurrence1_index | integer | `0` | - |
| occurrence2_index | integer | `0` | - |
| offset | number | `0.0` | - |
| orientation | string | `'Align'` | Align \| Antialign \| NotSpecified |
| angle | number | `0.0` | - |
| ratio1 | number | `1.0` | - |
| ratio2 | number | `1.0` | - |
| face1_index | integer | `0` | - |
| face2_index | integer | `0` | - |

### `manage_relation`

> Inspect or edit assembly relations (0-based relation_index; list ignores it).
>
> set_offset: offset (meters). set_angle: angle (degrees). set_normals: aligned.
> delete removes the relation.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| action | string | - | **必填** list \| info \| delete \| get_offset \| set_offset \| get_angle \| set_angle \| get_normals \| set_normals \| suppress \| unsuppress \| get_geometry \| get_gear_ratio |
| relation_index | integer | `0` | - |
| offset | number | `0.0` | - |
| angle | number | `0.0` | - |
| aligned | boolean | `True` | - |

### `virtual_component`

> Add a virtual (placeholder) component to the assembly.
>
> new: name + component_type. predefined: filename of an existing file.
> bidm: doc_number + revision_id + component_type (managed documents).

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'new'` | new \| predefined \| bidm |
| name | string | `''` | - |
| component_type | string | `'Part'` | Part \| Assembly \| Sheetmetal \| Unknown |
| filename | string | `''` | - |
| doc_number | string | `''` | - |
| revision_id | string | `''` | - |

### `assembly_feature`

> Create assembly-level features from the active closed sketch.
>
> Cutouts/hole: scope_parts = 0-based occurrence indices to cut.
> extruded_*: extent_type/extent_side/profile_side + distance (meters).
> revolved_*: angle (degrees). hole: depth and diameter (meters).
> swept_protrusion: num_trace_curves/num_cross_sections.
> recompute: options (raw COM flags, 0=default).
> 'mirror'/'pattern' unsupported: AssemblyFeaturesMirrors.Add and
> AssemblyFeaturesPatterns.Add return E_ACCESSDENIED on SE 2025/2026.
> Mirror or pattern in the part document, or use manage_component.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| type | string | - | **必填** extruded_cutout \| revolved_cutout \| hole \| extruded_protrusion \| revolved_protrusion \| mirror \| pattern \| swept_protrusion \| recompute |
| scope_parts | ? | - | - |
| extent_type | string | `'Finite'` | Finite \| ThroughAll |
| extent_side | string | `'OneSide'` | OneSide \| BothSides |
| profile_side | string | `'Left'` | Left \| Right \| Symmetric |
| distance | number | `0.01` | - |
| angle | number | `360.0` | - |
| depth | number | `0.01` | - |
| diameter | number | `0.006` | - |
| feature_indices | ? | - | - |
| plane_index | integer | `1` | - |
| mirror_type | integer | `1` | - |
| pattern_type | string | `'Rectangular'` | Rectangular \| Circular |
| num_trace_curves | integer | `1` | - |
| num_cross_sections | integer | `1` | - |
| options | integer | `0` | - |

# 第13章 工程图 Draft（14 个工具）

### `manage_sheet`

> Manage draft sheets (0-based sheet_index).
>
> rename: new_name. delete removes the sheet and its views.
> create_drawing: optional template path + views, a list of orientation names
> from Front/Back/Top/Bottom/Right/Left/Isometric (default all four standard).
> add appends an empty sheet and ignores sheet_index.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| action | string | - | **必填** activate \| rename \| delete \| create_drawing \| add |
| sheet_index | integer | `0` | - |
| new_name | string | `''` | - |
| template | ? | - | - |
| views | ? | - | - |

### `add_drawing_view`

> Add a drawing view to the active draft. Positions/radii in meters.
>
> x,y place the view on the sheet. part/sheet_metal/weldment and
> assembly/assembly_ex/with_config:
> orientation + scale (assembly_ex adds config; with_config adds
> configuration). projected/auxiliary: 0-based parent_view_index +
> fold_direction. detail: parent_view_index + circle center_x/center_y/radius.
> by_draft_view: 0-based source_view_index. section: parent_view_index +
> section_type (raw SectionTypeConstants int).

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| type | string | `'part'` | part \| sheet_metal \| weldment \| assembly \| assembly_ex \| with_config \| projected \| detail \| auxiliary \| draft \| by_draft_view \| section |
| x | number | `0.15` | - |
| y | number | `0.15` | - |
| orientation | string | `'Isometric'` | Front \| Back \| Top \| Bottom \| Right \| Left \| Isometric \| Iso |
| scale | number | `1.0` | - |
| config | ? | - | - |
| configuration | string | `'Default'` | - |
| parent_view_index | integer | `0` | - |
| fold_direction | string | `'Up'` | Up \| Down \| Left \| Right |
| center_x | number | `0.0` | - |
| center_y | number | `0.0` | - |
| radius | number | `0.01` | - |
| source_view_index | integer | `0` | - |
| section_type | integer | `0` | - |

### `manage_drawing_view`

> Manage an existing drawing view (0-based view_index). Meters.
>
> show_tangent_edges/show_hidden_edges: show. set_scale: scale.
> move: x,y. set_display_mode: mode. set_orientation: orientation.
> align: second view via 0-based view_index2 + align flag.
> update_all: force_update (ignores view_index). delete removes the view.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| action | string | - | **必填** get_model_link \| show_tangent_edges \| set_scale \| delete \| update \| move \| show_hidden_edges \| set_display_mode \| set_orientation \| activate \| deactivate \| get_dimensions \| align \| update_all |
| view_index | integer | `0` | - |
| view_index2 | integer | `0` | - |
| scale | number | `1.0` | - |
| x | number | `0.0` | - |
| y | number | `0.0` | - |
| show | boolean | `True` | - |
| mode | string | `'Wireframe'` | Wireframe \| HiddenEdgesVisible \| Shaded \| ShadedWithEdges |
| orientation | string | `'Front'` | Front \| Back \| Top \| Bottom \| Right \| Left \| Isometric \| Iso |
| align | boolean | `True` | - |
| force_update | boolean | `True` | - |

### `add_annotation`

> Add a text annotation to the active draft. Meters.
>
> text_box/note: x,y + text + height, the box height in meters, which
> Solid Edge clamps upward to fit the text (the result reports what it
> actually holds, not what you asked for).
> leader: line (x1,y1)-(x2,y2) + text.
> balloon: x,y + text, optional leader tip at leader_x/leader_y.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| type | string | - | **必填** text_box \| leader \| balloon \| note |
| x | number | `0.0` | - |
| y | number | `0.0` | - |
| x1 | number | `0.0` | - |
| y1 | number | `0.0` | - |
| x2 | number | `0.0` | - |
| y2 | number | `0.0` | - |
| text | string | `''` | - |
| height | number | `0.005` | - |
| leader_x | ? | - | - |
| leader_y | ? | - | - |

### `add_dimension_annotation`

> Add a dimension annotation to the active draft. All coordinates in meters.
>
> Solid Edge dimensions attach to a drawing element, so each coordinate is
> resolved to the nearest element on the sheet, the way a mouse pick would.
> The sheet needs geometry near the point: draft 2D geometry, or a drawing
> view of a model. The result reports what each end attached to.
>
> dimension: (x1,y1)-(x2,y2), a point-to-point distance.
> angular_dimension: a point on each of two lines, (x1,y1) and (x3,y3);
> (x2,y2) is the vertex, recorded but derived by Solid Edge.
> radial_dimension/diameter_dimension: center_x/y + point_x/y on the curve.
> ordinate_dimension: origin_x/y + point_x/y.
> dim_x/dim_y are ignored; Solid Edge places the dimension text itself.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| type | string | - | **必填** dimension \| angular_dimension \| radial_dimension \| diameter_dimension \| ordinate_dimension |
| x1 | number | `0.0` | - |
| y1 | number | `0.0` | - |
| x2 | number | `0.0` | - |
| y2 | number | `0.0` | - |
| x3 | number | `0.0` | - |
| y3 | number | `0.0` | - |
| dim_x | ? | - | - |
| dim_y | ? | - | - |
| center_x | number | `0.0` | - |
| center_y | number | `0.0` | - |
| point_x | number | `0.0` | - |
| point_y | number | `0.0` | - |
| origin_x | number | `0.0` | - |
| origin_y | number | `0.0` | - |

### `add_symbol_annotation`

> Add a symbol annotation to the active draft. Positions in meters.
>
> center_mark: x,y. centerline: (x1,y1)-(x2,y2).
> surface_finish: x,y + symbol_type. weld_symbol: x,y + weld_type.
> geometric_tolerance: x,y + tolerance_text (feature control frame text).

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| type | string | - | **必填** center_mark \| centerline \| surface_finish \| weld_symbol \| geometric_tolerance |
| x | number | `0.0` | - |
| y | number | `0.0` | - |
| x1 | number | `0.0` | - |
| y1 | number | `0.0` | - |
| x2 | number | `0.0` | - |
| y2 | number | `0.0` | - |
| symbol_type | string | `'machined'` | machined \| any \| prohibited |
| weld_type | string | `'fillet'` | fillet \| groove \| plug \| spot \| seam |
| tolerance_text | string | `''` | - |

### `add_2d_dimension`

> Add a 2D dimension on the active draft sheet. Meters, in sheet space.
>
> distance: (x1,y1)-(x2,y2). Each end attaches to the nearest element.
> angle: a point on each of two lines, (x1,y1) and (x3,y3); (x2,y2) is the
> vertex, recorded but derived by Solid Edge.
> length: 0-based object_index into the sheet Lines2d collection.
> radius: 0-based object_index into Circles2d or Arcs2d, per object_type.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| type | string | `'distance'` | distance \| length \| radius \| angle |
| x1 | number | `0.0` | - |
| y1 | number | `0.0` | - |
| x2 | number | `0.0` | - |
| y2 | number | `0.0` | - |
| x3 | number | `0.0` | - |
| y3 | number | `0.0` | - |
| object_index | integer | `0` | - |
| object_type | string | `'circle'` | circle \| arc |

### `draw_sheet_geometry`

> Draw 2D geometry on the active draft sheet. Meters, in sheet space.
>
> Draft annotation geometry, not a part sketch: use manage_sketch and draw
> for those. Read it back with query_sheet(type='lines2d'|'circles2d'|
> 'arcs2d') and dimension it with add_2d_dimension.
>
> line: (x1,y1)-(x2,y2). rectangle: (x1,y1) and the opposite corner (x2,y2).
> circle: center_x/y + radius. circle_3point: (x1,y1), (x2,y2), (x3,y3).
> arc: center_x/y, start (x1,y1), end (x2,y2), swept counterclockwise.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| shape | string | - | **必填** line \| rectangle \| circle \| circle_3point \| arc |
| x1 | number | `0.0` | - |
| y1 | number | `0.0` | - |
| x2 | number | `0.0` | - |
| y2 | number | `0.0` | - |
| x3 | number | `0.0` | - |
| y3 | number | `0.0` | - |
| center_x | number | `0.0` | - |
| center_y | number | `0.0` | - |
| radius | number | `0.0` | - |

### `query_sheet`

> List a collection on the active draft sheet (read-only).
>
> Every type ignores view_index except section_cuts, which reads the cuts on
> the drawing view at 0-based view_index.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| type | string | - | **必填** dimensions \| balloons \| text_boxes \| drawing_objects \| sections \| lines2d \| circles2d \| arcs2d \| section_cuts |
| view_index | integer | `0` | - |

### `create_table`

> Create a table on the active draft sheet.
>
> parts_list: placed at x,y (meters); auto_balloon also balloons the views.
> bend: 0-based view_index of a flat-pattern view + optional saved_settings
> name (needs a sheet metal model).

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| type | string | `'parts_list'` | parts_list \| bend |
| auto_balloon | boolean | `True` | - |
| x | number | `0.15` | - |
| y | number | `0.25` | - |
| view_index | integer | `0` | - |
| saved_settings | string | `''` | - |

### `add_smart_frame`

> Add a smart frame (title block/border) to the sheet. Meters.
>
> two_point: corners (x1,y1)-(x2,y2). by_origin: origin x,y + the
> top/bottom/left/right margins. style_name selects the frame style.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'two_point'` | two_point \| by_origin |
| style_name | string | `''` | - |
| x1 | number | `0.0` | - |
| y1 | number | `0.0` | - |
| x2 | number | `0.0` | - |
| y2 | number | `0.0` | - |
| x | number | `0.0` | - |
| y | number | `0.0` | - |
| top | number | `0.0` | - |
| bottom | number | `0.0` | - |
| left | number | `0.0` | - |
| right | number | `0.0` | - |

### `manage_annotation_data`

> Manage sheet symbols and PMI annotation data.
>
> add_symbol: symbol file_path placed at x,y (meters) with insertion_type
> (raw SymbolInsertTypeConstants int).
> set_pmi_visibility: show (all PMI) + show_dimensions + show_annotations.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| action | string | - | **必填** add_symbol \| get_symbols \| get_pmi \| set_pmi_visibility |
| file_path | string | `''` | - |
| x | number | `0.0` | - |
| y | number | `0.0` | - |
| insertion_type | integer | `0` | - |
| show | boolean | `True` | - |
| show_dimensions | boolean | `True` | - |
| show_annotations | boolean | `True` | - |

### `print_control`

> Control printing for the active draft.
>
> print: copies + all_sheets. set_printer: printer_name.
> set_paper_size: width/height in meters + orientation.
> print_full: full DraftPrintUtility control - printer_name, num_copies,
> print_orientation/paper_size/print_range (raw COM ints), scale,
> print_to_file + output_file_name, sheets (e.g. '1-3'), color_as_black,
> collate. None leaves a print_full setting at the document default.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| action | string | - | **必填** print \| set_printer \| get_printer \| set_paper_size \| print_full |
| copies | integer | `1` | - |
| all_sheets | boolean | `True` | - |
| printer_name | string | `''` | - |
| width | number | `0.0` | - |
| height | number | `0.0` | - |
| orientation | string | `'Landscape'` | Landscape \| Portrait |
| num_copies | integer | `1` | - |
| print_orientation | ? | - | - |
| paper_size | ? | - | - |
| scale | ? | - | - |
| print_to_file | boolean | `False` | - |
| output_file_name | ? | - | - |
| print_range | ? | - | - |
| sheets | ? | - | - |
| color_as_black | boolean | `False` | - |
| collate | boolean | `True` | - |

### `draft_config`

> Manage draft document configuration.
>
> get_global/set_global: parameter is a raw DraftGlobalConstants int;
> set_global also takes value. set_origin: symbol file origin x,y in meters.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| action | string | - | **必填** get_global \| set_global \| get_origin \| set_origin |
| parameter | integer | `0` | - |
| value | number | `0.0` | - |
| x | number | `0.0` | - |
| y | number | `0.0` | - |

# 第14章 查询与度量（6 个工具）

### `measure`

> Measure between 3D points (meters). Read-only.
>
> distance: point1 to point2. angle: degrees at vertex point2 between
> point1 and point3.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| type | string | `'distance'` | distance \| angle |
| x1 | number | `0.0` | - |
| y1 | number | `0.0` | - |
| z1 | number | `0.0` | - |
| x2 | number | `0.0` | - |
| y2 | number | `0.0` | - |
| z2 | number | `0.0` | - |
| x3 | number | `0.0` | - |
| y3 | number | `0.0` | - |
| z3 | number | `0.0` | - |

### `query_body`

> Read body-level topology (read-only). Meters.
>
> extreme_point: farthest point along direction_x/y/z.
> faces_by_ray: ray from origin_x/y/z along direction_x/y/z.
> shell_info: 0-based shell_index. point_inside: x,y,z.
> facet_data: tessellate at tolerance (0 = default).
> spatial_context: body count, bounding box with center, whether the body
> sits on the origin, the open sketch's plane, and the plane-to-axis map.
>
> faces / edges / vertices / shells are PAGED: they walk the collection one
> COM call per entity, so they return at most `limit` items starting at the
> 0-based `offset` (default 200, hard ceiling 2000). The reply is
> {total, offset, limit, items, truncated}; keep raising `offset` by `limit`
> while `truncated` is true.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| property | string | - | **必填** extreme_point \| faces_by_ray \| shells \| vertices \| shell_info \| point_inside \| user_physical_properties \| facet_data \| faces \| edges \| spatial_context |
| direction_x | number | `0.0` | - |
| direction_y | number | `0.0` | - |
| direction_z | number | `0.0` | - |
| origin_x | number | `0.0` | - |
| origin_y | number | `0.0` | - |
| origin_z | number | `0.0` | - |
| x | number | `0.0` | - |
| y | number | `0.0` | - |
| z | number | `0.0` | - |
| shell_index | integer | `0` | - |
| tolerance | number | `0.0` | - |
| offset | integer | `0` | - |
| limit | integer | `200` | - |

### `query_face`

> Read face data (read-only). 0-based face_index.
>
> normal/curvature: evaluated at parametric (u, v) in 0.0-1.0.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| property | string | - | **必填** normal \| geometry \| loops \| curvature |
| face_index | integer | `0` | - |
| u | number | `0.5` | - |
| v | number | `0.5` | - |

### `query_edge`

> Read edge data (read-only). 0-based face_index and edge_index within that face.
>
> tangent/curvature: at param 0.0-1.0 along the edge. vertex: which start/end.
> Lengths/points in meters.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| property | string | - | **必填** endpoints \| length \| tangent \| geometry \| curvature \| vertex |
| face_index | integer | `0` | - |
| edge_index | integer | `0` | - |
| param | number | `0.5` | - |
| which | string | `'start'` | start \| end |

### `query_bspline`

> Read NURBS metadata (read-only). curve: 0-based face_index + edge_index.
>
> surface: 0-based face_index.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| type | string | - | **必填** curve \| surface |
| face_index | integer | `0` | - |
| edge_index | integer | `0` | - |

### `recompute`

> Recompute the active model (feature tree) or the whole document.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| scope | string | `'model'` | model \| document |

# 第15章 特征树与参数（9 个工具）

### `manage_feature`

> Manage entries in the feature tree (delete, suppress, reorder, rename).
>
> index and target_index are 0-based positions in the feature tree (see
> list_features). reorder moves 'index' to 'target_index' ('after' places it
> behind the target). rename uses new_name. convert selects the feature by
> feature_name and needs target_type: 'cutout' or 'protrusion'.
> Deleting a feature is destructive and removes its geometry.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| action | string | `'delete'` | delete \| suppress \| unsuppress \| reorder \| rename \| convert |
| index | integer | `0` | - |
| target_index | integer | `0` | - |
| after | boolean | `True` | - |
| new_name | string | `''` | - |
| feature_name | string | `''` | - |
| target_type | string | `''` | - |

### `manage_feature_tree`

> Rename, suppress or unsuppress a feature by name, or set the modeling mode.
>
> set_mode: mode ordered/synchronous (ignores feature_name).

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| action | string | - | **必填** rename \| suppress \| unsuppress \| set_mode |
| feature_name | string | `''` | - |
| new_name | string | `''` | - |
| mode | string | `'ordered'` | ordered \| synchronous |

### `edit_feature_extent`

> Get/set extent data on the named feature. Meters; angles in degrees.
>
> set_direction1/2: extent_type + distance (finite only) + extent_side.
> get_thin_wall: feature.GetThinWallOptions — the five ByRef outputs come
> back late-bound as (ThinWall, AddEndCaps, RemoveInsideMaterial, Thickness,
> ThicknessSide); keys map 1:1 (verified live on SE 2026).
> set_thin_wall: feature.SetThinWallOptions(thin_wall, add_end_caps,
> remove_inside_material, thickness, thickness_side) — native in the 2026
> type library; ThicknessSide values 1–5 all accepted by the runtime.
> thin_wall False disables; add_end_caps / remove_inside_material are
> consumed. set_from_face: offset (reuses the face already on
> the feature; a feature with no from-face cannot be edited here).
> set_body_array: 0-based body_indices + multi_body_cut.
> set_to_face: offset_side + distance.
> apply_direction1_treatment: treatment_type, draft_side, draft_angle,
> crown_* (raw FeaturePropertyConstants ints).

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| property | string | - | **必填** get_direction1 \| set_direction1 \| get_direction2 \| set_direction2 \| get_thin_wall \| set_thin_wall \| get_from_face \| set_from_face \| get_body_array \| set_body_array \| get_to_face \| set_to_face \| get_direction1_treatment \| apply_direction1_treatment |
| feature_name | string | `''` | - |
| extent_type | string | `'finite'` | finite \| through_all \| none |
| distance | number | `0.0` | - |
| extent_side | string | `'right'` | left \| right \| symmetric |
| thickness | number | `0.0` | - |
| thickness_side | string | `'right'` | left \| right \| symmetric |
| thin_wall | boolean | `True` | - |
| add_end_caps | boolean | `False` | - |
| remove_inside_material | boolean | `False` | - |
| offset | number | `0.0` | - |
| body_indices | ? | - | - |
| multi_body_cut | boolean | `True` | - |
| offset_side | string | `'left'` | left \| right |
| treatment_type | integer | `0` | - |
| draft_side | integer | `0` | - |
| draft_angle | number | `0.0` | - |
| crown_type | integer | `0` | - |
| crown_side | integer | `0` | - |
| crown_curvature_side | integer | `0` | - |
| crown_radius_or_offset | number | `0.0` | - |
| crown_takeoff_angle | number | `0.0` | - |

### `manage_variable`

> Manage document variables (Variable Table).
>
> set: name + value in meters, or degrees for an angular variable (the
> result carries units and value_degrees). add/set_formula: name + formula, a
> string whose bare numbers are read in the DOCUMENT's units -- on an inch
> template "0.025" means 0.025 inch, so write "25 mm" to mean 25 mm. The
> result reports the value Solid Edge computed. A constant formula is stored
> as a value and reads back with an empty formula; only expressions such as
> "Width * 2" survive as formulas.
> rename: name + new_name. query: wildcard pattern [+ case_insensitive].
> translate/copy_clipboard/add_from_clipboard: name [+ units_type].

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| action | string | `'set'` | set \| add \| query \| rename \| translate \| copy_clipboard \| add_from_clipboard \| set_formula |
| name | string | `''` | - |
| value | ? | - | - |
| formula | ? | - | - |
| units_type | ? | - | - |
| new_name | ? | - | - |
| pattern | string | `'*'` | - |
| case_insensitive | boolean | `True` | - |

### `manage_property`

> Set a document (Title, Author, ...) or custom property, or delete a custom one.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| action | string | - | **必填** set_document \| set_custom \| delete_custom |
| name | string | `''` | - |
| value | string | `''` | - |

### `manage_material`

> Assign material to the active part.
>
> set/set_by_name: material_name from the material library.
> set_density: density in kg/m3. get_library: list library materials.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| action | string | `'set'` | set \| set_density \| set_by_name \| get_library |
| material_name | string | `''` | - |
| density | number | `0.0` | - |

### `set_appearance`

> Set part body or face appearance.
>
> body_color: RGB 0-255. face_color: 0-based face_index + RGB.
> opacity/reflectivity: 0.0-1.0 on the body.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| target | string | - | **必填** body_color \| face_color \| opacity \| reflectivity |
| red | integer | `0` | - |
| green | integer | `0` | - |
| blue | integer | `0` | - |
| face_index | integer | `0` | - |
| opacity | number | `1.0` | - |
| reflectivity | number | `0.0` | - |

### `manage_layer`

> Manage document layers by name (str) or 0-based index (int).
>
> add requires a name. set_properties: show/selectable (None = unchanged).
> delete removes the layer.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| action | string | - | **必填** add \| activate \| set_properties \| delete |
| name_or_index | ? | `''` | - |
| show | ? | - | - |
| selectable | ? | - | - |

### `select_set`

> Manipulate the document SelectSet.
>
> add: object_type + 0-based index. remove: 0-based index within the
> selection. cut/delete remove the selected objects from the model.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| action | string | - | **必填** clear \| add \| remove \| all \| copy \| cut \| delete \| suspend_display \| resume_display \| refresh_display |
| object_type | string | `'feature'` | feature \| face \| plane |
| index | integer | `0` | - |

# 第16章 视图与相机（3 个工具）

### `camera_control`

> Control the 3D camera/view of the active window.
>
> set_orientation: view. Solid Edge only has named views for Iso, Top,
> Front and Right; Bottom, Back and Left report unsupported, so reach them
> by applying the opposite view and rotating 180 degrees.
> rotate: angle in DEGREES about the axis (axis_x,axis_y,axis_z) through
> center_x/y/z (meters). pan: dx,dy pixels. zoom: factor >1 zooms in,
> <1 zooms out. begin_dynamics/end_dynamics bracket a burst of calls.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| action | string | - | **必填** set_orientation \| zoom_fit \| zoom_to_selection \| rotate \| pan \| zoom \| refresh \| begin_dynamics \| end_dynamics |
| view | string | `'Iso'` | Iso \| Top \| Front \| Right \| Bottom \| Back \| Left |
| angle | number | `0.0` | - |
| center_x | number | `0.0` | - |
| center_y | number | `0.0` | - |
| center_z | number | `0.0` | - |
| axis_x | number | `0.0` | - |
| axis_y | number | `1.0` | - |
| axis_z | number | `0.0` | - |
| dx | integer | `0` | - |
| dy | integer | `0` | - |
| factor | number | `1.0` | - |

### `set_camera`

> Set the 3D camera eye, target, up vector, and projection. Meters.
>
> scale_or_angle is the orthographic view scale when perspective=False, or
> the perspective field-of-view angle in RADIANS when perspective=True.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| eye_x | number | `0.0` | - |
| eye_y | number | `0.0` | - |
| eye_z | number | `1.0` | - |
| target_x | number | `0.0` | - |
| target_y | number | `0.0` | - |
| target_z | number | `0.0` | - |
| up_x | number | `0.0` | - |
| up_y | number | `1.0` | - |
| up_z | number | `0.0` | - |
| perspective | boolean | `False` | - |
| scale_or_angle | number | `1.0` | - |

### `display_control`

> Control display settings and coordinate transforms.
>
> set_mode: mode. set_background: RGB 0-255.
> model_to_screen: model x,y,z (meters) -> pixels.
> screen_to_model: screen_x/screen_y pixels -> model meters.
> set_texture: 0-based face_index + texture_name.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| action | string | - | **必填** set_mode \| set_background \| model_to_screen \| screen_to_model \| set_texture |
| mode | string | `'Shaded'` | Wireframe \| HiddenEdgesVisible \| Shaded \| ShadedWithEdges |
| red | integer | `0` | - |
| green | integer | `0` | - |
| blue | integer | `0` | - |
| x | number | `0.0` | - |
| y | number | `0.0` | - |
| z | number | `0.0` | - |
| screen_x | integer | `0` | - |
| screen_y | integer | `0` | - |
| face_index | integer | `0` | - |
| texture_name | string | `''` | - |

# 第17章 模型简化（1 个工具）

### `simplify`

> Simplify the model for downstream use (lighter assembly representation).
>
> Every method is unsupported: Models.AddAutoSimplify, AddSimplifyEnclosure,
> AddSimplifyDuplicate and AddLocalSimplifyEnclosure all need an array of
> assembly occurrences or topology proxies from a user selection, which
> cannot be built here. Simplify the model in the Solid Edge UI.

| 参数 | 类型 | 默认 | 枚举/说明 |
|------|------|------|-----------|
| method | string | `'auto'` | auto \| enclosure \| duplicate \| local_enclosure |

