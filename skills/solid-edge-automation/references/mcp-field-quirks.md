# Solid Edge MCP 实战坑位手册（Solid Edge 2025 期实测 + Solid Edge 2026 复核）

> 对应 SolidWorks 版 `com-dualinterface-quirks.md` 的角色：**本文件全部结论来自
> 2026-12-11 在 Solid Edge 2025（225.03.00.165，`SolidEdge.Application` ProgID
> 注册）+ SolidEdge-MCP（fastmcp 4.2.8）上的真机流水线实测**，不是推测。
> **2026-12-16 环境变更**：已切换至西门子正版 Solid Edge 2026（226.00.11.04，
> `C:\Program Files\Siemens\Solid Edge 2026`，GB 模板在 `Template\GB Metric\`）。
> 协议层/字段层坑位依然适用；**路径类与环境判定类结论（如 .dft 无 model link、
> GB 模板位置）需在 2026 复验后再引用**。
> 排查思路与 SW 版一致：**返回值不可信，几何断言才可信**。

## 0. MCP 层与 COM 直连层的本质差异

| 维度 | SolidWorks 直连（pywin32） | SolidEdge-MCP |
|------|---------------------------|---------------|
| 调用面 | 动态 IDispatch，成员时灵时不灵 | 119 个固定工具，schema 即契约 |
| 单位 | 米 | **米**（角度=度，不是弧度） |
| 失败形态 | 静默返回 None | 工具返回 `isError` / 抛错文本 |
| 头号杀手 | 轮廓不闭合 → 拉伸 None | **模态对话框 → 阻塞整个服务器** |
| 验证 | GetPartBox/CreateMassProperty | `query_body(spatial_context / user_physical_properties)` |

- 动态 COM 的"双接口怪癖"（属性/方法漂移、byref 出参炸）在 MCP 层已被 server 代码吸收，
  **但代价是某些能力根本出不来**：`query_component(property='interference')` 实测不可达
  （底层 CheckInterference 走 out 参数，pywin32 拿不到值）——不要指望它。
- **不要凭记忆调用**：`list_features` 在个别工具描述里被提及，但 tools/list 里**不存在**
  这个工具；特征名用 `diagnose_feature_tool(feature_index=i)` 逐个读。

## 1. 模态框：MCP 会话的头号杀手 🔴

Solid Edge 对以下情况弹**模态对话框**，服务器后续所有调用全部挂起，直到有人在 UI 上点掉：

1. 传入**不存在的文件路径**（open_document / run_macro / add_assembly_component /
   create_lofted_flange 的 part_filename）；
2. 保存/导出**目标已存在**且未带 `overwrite=true`；
3. `convert_by_file_path` 在 SE2026 上整体 refused（写不出文件），同样先确认再调用。

**纪律**：每次传路径前 `os.path.exists()` 检查；每次保存/导出显式 `overwrite=True`；
`run_macro` 只跑确认存在的 .vba。卡死后先看 `get_active_command` 是否有命令挂起。

## 2. 草图：闭合校验与"良性 -103"

- `manage_sketch(action='close', closed=True)` 返回 `validation_code`：**0=干净闭合**。
- 实测：矩形四角不闭合时 close 会报非 0；**个别情形（如钣金基体矩形）返回 -103 但最终
  实体正常**——以 `query_body` 实体结果为准，不要见非 0 就推翻重来，也不要见非 0 就假装没看见。
- 圆弧是**圆心+半径+起终角**（`draw(shape='arc', center_x, center_y, radius, start_angle, end_angle)`），
  三点式是 `arc_3pt`（起点/弧上过点/终点）。SW 里 CreateArc2"弧先画才合并"的坑在 SE 表现为：
  **轮廓元素端点必须严格重合**，差 1e-5 都不闭合；用 `sketch_advanced_modify(action='clean',
  small_tolerance=0.0001)` 清理杂点/微小残段。
- 旋转特征：轴必须在 **close 之前** `manage_sketch(action='set_axis', ...)` 设好，
  否则 `create_revolve` 失败。
- `sketch_constraint` 的元素索引是 **1-based**，且顺序 = `get_geometry` 返回顺序；
  先 get_geometry 再下约束，不要盲猜。
- **负坐标丢负号**（2026-12-16 齿轮实测）：`draw` 传含负值的 line/rectangle 坐标时部分值的负号
  被吞 → 画出来是歪线/对角线/退化重合线，`close` 永远过不了。**对称件标准打法**：只画正侧一半，
  再用 `sketch_modify` 的 mirror 补对称；镜像轴语义注意「关于 Y 轴 = 翻 x、关于 X 轴 = 翻 y」，
  镜像后必读 `get_geometry` 或截图核对方向，别假设。
- **spline 围闭合环**：`draw(shape='spline')` 的点列**末点必须重复首点**，否则该环不闭合，
  后续切除特征静默失败（齿槽"怎么都切不动"的根因，与 close 返回值无关）。
- **多重闭合环**：同一草图放 N 条各自闭合的环（实测 30 条齿槽样条）→ 一次 `create_extruded_cutout`
  走 `through_all` 全部切除可行，不必逐条建特征。

## 3. 实体特征：Add 与 Cut 的分工

- `create_extrude(operation='Cut')` 需要**已有基体特征**，且 `Intersect` 不支持；
  独立切除一律走 `create_extruded_cutout` / `create_revolved_cutout` / `create_hole` 等专用工具。
- 通孔/通槽一律 `method='through_all'`，别猜深度（贯穿意图优先）。
- 薄壁：`create_extrude(method='thin_wall', wall_thickness=0.002)`；方向枚举里
  `'Symmetric'` 只对 finite/thin_wall 有意义，其余方法按 Normal 处理。
- 原语最快：`create_primitive(shape='cylinder'|'sphere'|'box_*')`，无需草图。
- `create_hole` 的 `plane_index` 是 1-based 参考平面；`finite/sync/multi_body` 才用 depth。
- 阵列只有 `rectangular_ex`（+`user_defined`）可靠：`feature_name` 必须精确（diagnose 读名），
  圆形阵列 unsupported → 用三角函数坐标循环 `create_hole` 替代。
- `create_primitive_cutout` 在 ordered 模式（已有基体特征）下被拒（synchronous-only）→
  切台阶/槽改走 `create_extruded_cutout`，或按第 4 节切同步模式。
- **相同参数重复调用触发防循环保护**：补剩余对称孔时若 `create_hole` 参数与前次重复会被拦截
  → 每条调用给出**不同**圆心坐标，或降级为「草图画圆 + 拉伸切除」/「画一个再 `sketch_modify`
  rotate 到对称位」（负坐标场景尤其推荐 rotate）。
- **GB 材料牌号缺失**：`manage_material` 的 `set_by_name('Q235')` 本机库无此牌号（列表偏有色金属）
  → 改 `set_density(7850)` + 自定义属性写「材料=Q235」，再用体积×密度反查质量做校验
  （齿轮 φ160×25 去孔后 2.475 kg 合理）。

## 4. 钣金（SE2026 实测路线，与文档口径不同）🔴

- `create_sheet_metal_base` 的 `flange` / `contour_advanced` 实测 **E_FAIL**；
  **只有 `type='tab'` 可靠**（`width`=投影距离，必传 >0，缺省 0.0 会失败）。
- 边线法兰：ordered 文档 + `create_flange(method='basic')` 会**记录特征但不出几何**（假成功！）。
  正确姿势：**新建钣金文档后、建基体之前** `manage_feature_tree(action='set_mode', mode='synchronous')`，
  然后 `create_flange(method='sync', face_index=…, edge_index=…)`。事后切模式无效。
- 大面 face_index 用 `query_body(property='faces')` 探明（100×60 基板的正面在 index 4/5，
  随特征历史变化，**永远实测不要背数**）。
- 展开：`export_file(format='flat_dxf', ...)` 实测可用（32KB DXF 产出）。

## 5. 工程图（Draft）实测结论

- **MCP 唯一可靠出图路线**：零件**已存盘且为活动文档** →
  `manage_sheet(action='create_drawing', views=[...])`（server 自动建 ModelLink + 摆视图）。
- 直接 `open_document` 打开 .dft（含 GB 模板）的文档**没有 model link**，
  `add_drawing_view` 报 `No model link found`。GB 图框+模型视图要走原生 COM
  （Documents.Open 模板 + ModelLinks.Add + AddPartView，枚举 Front=4/Top=1/Right=2/Iso=9，
  见知识库 concepts/solid-edge-com-drafting.md）。
- `export_file(format='image')` 对 **Draft 文档**报 `Cannot access view object`（实测）；
  3D 零件窗口正常。工程图验收用 `format='pdf'` 导出后转图目视。
- 尺寸标注是**吸附式**：`add_dimension_annotation` 的每个坐标点找最近图元，
  远了报 `No element to dimension from found near ...`。可靠打法：先
  `manage_drawing_view(action='move', view_index, x, y)` 把视图摆到已知坐标，
  再在其轮廓线附近给两点；返回的 attached_to 和 `query_sheet(type='dimensions')` 做 W-A-R。
- 明细栏 `create_table(type='parts_list', auto_balloon=True)` 默认位置可能出图框，创建后挪位；
  标题栏"错误：没有参考" → `manage_property(action='set_custom', ...)` 补自定义属性。

## 6. 装配

- 组件放置 `add_assembly_component(file_path=...)`：路径不存在 → 模态框（见第 1 节），
  与 SW "AddComponent5 要求零件先在内存"不同，SE 直接按文件插。
- 配合 `add_assembly_constraint` 走面索引（0-based，先 `query_body(property='faces')` 探面）：
  `mate`/`align`/`planar_align` 要平面，`axial_align` 要圆柱面，`angle` 带角度。
- **干涉检查不可达**（out 参数问题）→ `query_component(property='bounding_box')` 重叠粗判 +
  截图目视，或 UI 中检查。
- 先 `manage_component(action='ground', ground=True)` 固定基准件，再配合。
- `assembly_feature` 的 mirror/pattern 实测 E_ACCESSDENIED → 在零件内做，或
  `manage_component(action='mirror'/'pattern')`。

## 7. 视图与截图

- `camera_control(action='set_orientation')` 只有 **Iso / Top / Front / Right** 四个命名视图；
  Bottom/Back/Left 报 unsupported → 应用对面视图再 `rotate(angle=180)`。
- 3D 验收链：`camera_control(set_orientation, view='Iso')` → `export_file(format='image',
  width=1600, height=1200, overwrite=True)` → 目视。
- `display_control(action='set_mode', mode='ShadedWithEdges')` 让截图可读性最好。

## 8. 排查套路（承袭 SW 版，MCP 化）

1. **工具报错先读全文**：MCP 的错误文本直接带 COM 错误码/原因（E_FAIL / No model link found /
   Cannot access view object），比 SW 的 None 友好，别忽略。
2. **变量隔离**：怀疑某参数时，把整条链拆到最小复现（一个草图+一个特征）。
3. **三重断言**：`spatial_context`（实体数+包围盒）查"有没有、在哪"，
   `user_physical_properties`（体积/质量）查"多少料"，`diagnose_feature_tool` 特征树查"留了什么垃圾"。
4. **几何实验替代文档**：枚举值不确定（hem_type、fold_direction、section_type）就小步试+读回，
   数值会骗人，包围盒不会。
5. **窗口纪律**：`close_document(save=…)` 及时收尾；批量任务每批 ≤20 件；
   `scope='all'` 会关掉**所有**未保存文档，慎用。
