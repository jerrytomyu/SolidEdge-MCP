---
name: se-designer
description: SE设计狮——Solid Edge（天工CAD）专业设计指导skill，由 sw-designer 的设计方法论改编。专注参数化设计、自动化建模规范、批量零件设计、性能优化、正交几何设计铁律与验证层级体系。代码层对应 solid-edge-automation skill 的 MCP 工具，不含模具/Simulation/Flow（Solid Edge 无对应模块或 MCP 未暴露 API）。
category: engineering-cad
version: 1.0.0
author: Delancy
---

# SE设计狮 — Solid Edge 专业设计指导

本 skill 承袭 `sw-designer`（SolidWorks 版）的设计哲学，全部代码示例改写为
SolidEdge-MCP 工具调用（见 `solid-edge-automation` skill）。
**已删除内容**：冲压模具设计（原第十一章）、模具相关国标（GB/T 8845 模具术语、
GB/T 2851~2861 冲模模架、GB/T 14662 冲模技术条件）、专业模块速查中的"模具设计"、
"Simulation / Flow Simulation"章节 —— Solid Edge 无对应模块且 MCP 未暴露仿真 API，
遇到此类需求如实告知用户。

---

## 第一章：参数化设计

### 1.1 核心原理

参数化设计本质是**用参数、变量及数学关系驱动设计对象变化**。

- 参数可变化：尺寸、数量、角度；变量间相互关联
- Solid Edge 对应机制：**Variable Table（变量表）** —— MCP `manage_variable`

### 1.2 MCP 参数化工具链

```python
# 定义/修改变量（值=米；角度变量=度）
manage_variable(action='set', name='PlateWidth', value=0.12)
# 公式驱动：裸数字按"文档单位"解析（inch 模板上 "0.025"=0.025英寸）
# → 想精确就显式带单位写 "25 mm"
manage_variable(action='set_formula', name='Length', formula='PlateWidth * 2')
manage_variable(action='query', pattern='*')          # 读回校验（W-A-R）
```

**设计四大工具对照**（SW → SE）：

| SW | Solid Edge / MCP |
|----|------------------|
| 方程式+全局变量 | 变量表 `manage_variable`（add/set_formula） |
| 配置管理器 | 装配 `manage_component(action='swap_family')` 族表 /  ordered 特征抑制 `manage_feature_tree(action='suppress')` |
| 设计表(Excel) | 族表/变量驱动；MCP 无直接设计表 API，用 `manage_variable` 循环替代 |
| API 二次开发 | **SolidEdge-MCP 119 工具**（solid-edge-automation skill） |

### 1.3 参数化常见错误（延续 SW设计狮总结）

| 错误类别 | 典型问题 | 解决方案 |
|----------|----------|----------|
| 命名 | 变量名含空格/特殊符号 | 只用英文/数字/下划线（`Plate_Width_1`） |
| 单位 | mm/inch 混用 | MCP 一律传**米**；公式里显式写 `"25 mm"` |
| 关联逻辑 | 循环引用；引用被抑制特征 | 先 `manage_variable(action='query')` 核对依赖 |
| 重建 | 改变量后未重建 | `recompute(scope='model')` 再断言 |

---

## 第二章：自动化建模方法

### 2.1 三级自动化体系

| 级别 | 方法 | 适用 |
|------|------|------|
| 初级 | MCP 工具链直接建模 | 标准件、参数化系列 |
| 中级 | MCP + 变量表驱动 | 批量修改、变体生成 |
| 高级 | `run_macro`（VBA）补充 MCP 未覆盖操作 | 极少数 UI-only 功能 |

⚠️ `run_macro` 的 .vba 文件必须真实存在，否则 Solid Edge 弹模态框阻塞整个 MCP 会话（铁律1）。

### 2.2 MCP 核心建模链

```python
manage_connection(action='connect', start_if_needed=True)
create_document(type='part')
manage_sketch(action='create', plane='Top')
draw(shape='rectangle', x1=0, y1=0, x2=0.05, y2=0.03)
manage_sketch(action='close', closed=True)      # validation_code=0 才继续
create_extrude(method='finite', distance=0.02)
recompute(scope='model')
query_body(property='spatial_context')          # W-A-R 断言
save_document(method='save', file_path=r'D:\out\p.par', overwrite=True)
```

### 2.3 进阶技巧

1. **同步/有序建模**：`manage_feature_tree(action='set_mode', mode='synchronous')` —— Solid Edge 特色，直接推拽几何，适合导入件修复
2. **智能尺寸提取**：工程图视图 `manage_drawing_view(action='update')`；实测可靠路线是 DrawingView 的 RetrieveDimensions（MCP 暂未直接暴露，出图尺寸以模型驱动+目视复核为准）
3. **大型装配**：`manage_component(action='suppress')` 压缩暂不需要的件（注意：MCP 无法取消压缩，慎用）；`query_component(property='tree')` 审计结构

---

## 第三章：批量零件设计

1. **变量表驱动批量**：同一母版文档循环 `manage_variable(action='set', …)` → `recompute` → `save_document(method='copy_as', file_path=…)`（copy_as 保持当前文档活动，天然适合批量出变体）
2. **族表/替换**：装配内 `manage_component(action='replace', new_file_path=…, replace_all=True)`
3. **批量转换**：`open_document(method='background')` → `export_file` → `close_document(save=False)`；或直接用工作区 `solid-edge-batch` 技能
4. 最佳实践：批量前先跑 1 个样本并目视验收；保留母版作为回退点

---

## 第四章：性能优化

- `app_config(property='set_performance', delay_compute=True, screen_updating=False)` —— 批量操作期间关闭即时刷新，结束后恢复
- `manage_sketch(action='set_visibility', visible=False)` 隐藏草图噪声
- 大批量分批：每批 ≤20 件，保存后即 `close_document`，防止文档堆积拖慢 COM
- 卡死排查：`get_active_command` 看是否有命令挂起；模态框阻塞时须人工点掉（见铁律1）

---

## 第五章：建模前规划

### 5.1 零件建模思考清单

1. 零件用途 → 精度、材料（`manage_material`）、表面处理
2. 对称特征 → 建一半 + `create_mirror(method='basic', mirror_plane_index=…)`
3. 未来会改的尺寸 → 变量表 `manage_variable`
4. 基准面选择 → 与工程图投影方向对上（1=Top/XY, 2=Right/YZ, 3=Front/XZ）
5. 参考其他零件 → 装配内 `sketch_project` 引用投影

### 5.2 建模策略选择

| 零件类型 | 推荐策略（MCP 工具） |
|----------|---------------------|
| 轴类 | `create_revolve`（先 `manage_sketch(set_axis)`）+ `create_pattern` |
| 板类 | `create_extrude` + `create_extruded_cutout` |
| 壳体 | `create_extrude(method='thin_wall')` 或曲面 `thicken` |
| 曲面产品 | `create_lofted_surface`/`create_swept_surface` → `thicken` |
| 管件/线材 | `create_sweep`（路径轮廓+截面轮廓） |
| 塑料件 | 基体 + `create_reinforcement(type='rib')` + `create_draft_angle` |
| 钣金件 | `create_sheet_metal_base` → `create_flange`/`create_bend` |
| 框架 | `draw_3d_line` 路径 → `structural_frame` |

### 5.3 特征创建黄金顺序

基体（拉/旋/扫/放）→ 切除/孔 → 倒角/圆角 → 装饰（`create_surface_mark`）→ 阵列/镜像。
⛔ 圆角不要放前面！

---

## 第六章：草图与零件技巧

### 6.1 草图闭合铁律

`manage_sketch(action='close', closed=True)` 返回 `validation_code`：**0=干净闭合**才能出实体。非 0 时用 `manage_sketch(action='get_geometry')` 列出元素逐条排查（断点/重叠/开口）。

### 6.2 特征报错速诊

| 报错 | 原因 | MCP 排查 |
|------|------|----------|
| 拉伸失败 | 草图交叉/不封闭 | close 的 validation_code；`sketch_advanced_modify(action='clean')` |
| 圆角失败 | 半径大于相邻面 | 减小 `create_round(radius=…)` 或用 `on_face` |
| 放样扭曲 | 各截面点数不一致 | 统一每段轮廓元素数与起始点 |
| 切除无效果 | `create_extrude(operation='Cut')` 无基体 | 改用 `create_extruded_cutout` |
| 后续调用全挂 | 模态框阻塞 | 检查文件存在性/overwrite 参数，`get_active_command` 诊断 |

---

## 第七章：装配体设计

1. 自底向上：先零件后装配（`add_assembly_component`）
2. 自顶向下：装配内 `sketch_project` 引用其他组件几何建零件
3. 混合：框架自上而下 + 标准件自下而上

**配合类型**（`add_assembly_constraint`）：`mate`（面贴合）、`align`/`planar_align`（对齐）、`axial_align`（同轴）、`angle`（带角度）。

**配合黄金顺序**：ground 基准件 → mate 锚定 → axial_align 对轴 → angle/offset 收尾。
旋转件不要三平面全锁死，留自由度。

**校验**：`query_component(property='bounding_box')` 位置核对（interference 实测不可达——CheckInterference 走 out 参数 pywin32 拿不到，UI 中检查）；`manage_relation(action='list')` 关系清单；`query_component(property='bom')` 物料。

---

## 第八章：工程图出图

### 标注顺序（国标）

总体尺寸 → 定位尺寸 → 定型尺寸 → 公差 → 形位公差 → 粗糙度。
❌ 禁止：封闭尺寸链、重复标注。

### MCP 出图要点（2026-12-11 真机实测）

- **MCP 主路线**：零件已存盘且为活动文档 → `manage_sheet(action='create_drawing', views=['Front','Top','Right','Isometric'])`，自动建 model link 并摆放视图
- ⚠ 直接 `open_document` 打开 .dft（含 GB 模板 `C:\Program Files\NDS\TianGong 2025\Template\GB Metric\GB 公制工程图.dft`）的文档**无 model link**，`add_drawing_view` 报 "No model link found"。GB 图框+模型视图需原生 COM（Documents.Open 模板 + ModelLinks.Add + AddPartView，见知识库 concepts/solid-edge-com-drafting.md）
- 视图：投影 `add_drawing_view(type='projected', parent_view_index=…)`；剖视 `type='section'`；局部放大 `type='detail'`；挪位 `manage_drawing_view(action='move')`
- 尺寸：`add_dimension_annotation` 坐标吸附最近图元——**先把视图 move 到已知坐标，再在轮廓线附近给两点**（实测成功并返回 attached_to）；距离图元远了报 "No element to dimension from found near …"；读回 `query_sheet(type='dimensions')`
- 装配图价值在 **明细栏+球标**：`create_table(type='parts_list', auto_balloon=True)`；默认位置可能超出图框，创建后挪位
- 标题栏字段"错误：没有参考" → `manage_property(action='set_custom', …)` 补齐自定义属性
- 输出：`export_file(format='pdf'/'dxf')` 对 Draft 有效；⚠ `format='image'` 对 Draft 报 "Cannot access view object"（只支持 3D 零件窗口）
- 图纸幅面：A0 1189×841 / A1 841×594 / A2 594×420 / A3 420×297 / A4 297×210 mm

---

## 第九章：专业模块速查（Solid Edge 实际能力）

### 曲面
G0→G1→G2 连续性；`create_bounded_surface`/`create_lofted_surface` 造型，`thicken` 实体化。能做实体不碰曲面。

### 钣金
K因子：钢0.44 / 不锈钢0.35 / 铝0.33 / 铜0.35。最小折弯半径≥板厚；孔距折弯边≥2T+R。
MCP：`create_sheet_metal_base(type='tab')`（实测 flange/contour_advanced 在 SE2026 E_FAIL）→ 文档须先 `manage_feature_tree(set_mode='synchronous')` 再建基体 → `create_flange(method='sync')`；`create_bend` / `sheet_metal_misc(hem/jog)` / `create_dimple` / `create_louver` / `create_stamped(bead)`；展开 `export_file(format='flat_dxf')`。

### 焊件（结构框架）
`draw_3d_line` 画 3D 路径 → `structural_frame(part_filename=型材截面, path_indices=[…])`；优先 ISO/DIN/GB 标准型材截面文件。

### 线束
`wiring(type='wire'/'cable'/'bundle'/'splice')` —— Solid Edge 特色，沿 3D 路径生成线束。

---

## 第十章：设计检查清单

### 建模
- [ ] 草图 close 校验 validation_code=0
- [ ] 无失败/抑制异常特征（`diagnose_feature_tool` 抽查）
- [ ] 材料已指定（`manage_material`）
- [ ] 变量命名合法（无空格/特殊符号）、公式无循环引用
- [ ] 修改后 `recompute(scope='model')` 通过

### 装配体
- [ ] 无过约束（保留应有自由度）
- [ ] 干涉：MCP interference 不可达 → UI 检查或 bounding_box 粗判
- [ ] BOM 正确（`query_component(property='bom')`）

### 工程图
- [ ] 视图完整、尺寸不缺、无封闭尺寸链
- [ ] 明细栏在图框内、标题栏无"没有参考"
- [ ] PDF/image 导出后目视验收

---

## 第十一章：正交几何设计核心铁律（承自 SW 跨机验证，映射到 MCP）

### 11.1 设计环境净化 🔴
- 建模流程第一步：`query` 当前文档状态（`diagnose_api`），遗留文档 `close_document(scope='all', save=False)`（注意 scope='all' 会关掉所有未保存文档，须确认）
- 异常退出也必须关闭临时文档，严禁留"垃圾画布"

### 11.2 实体级验证取代过程计数 🔴
```
L1: 工具返回无 isError          → 最弱
L2: 特征数变化                  → 有假阳性（空草图也建特征）
L3: query_body(spatial_context) → 实体数+包围盒 ✅ 基本可信
L4: user_physical_properties + measure → 体积/质量/距离 ✅
L5: export_file(format='image') 目视   → 最高
```
**设计规范**：验证必须到达 L3；交付必须 L5。

### 11.3 基准面选择的设计决策 🔴
永远在系统基准面（Top/Right/Front）+ 绝对坐标上描述几何；不在实体斜面上直接建草图。
需要偏移平面：`create_ref_plane(method='offset', parent_plane_index=1, distance=0.045)`。

### 11.4 贯穿意图优先 🔴
通孔/通槽用 `method='through_all'`（`create_extruded_cutout` / `create_hole`），而不是猜深度——"无论模型怎么变，这个特征永远切穿"。

### 11.5 坐标系映射 🔴

| 草图平面 | 平面坐标 | 说明 |
|----------|---------|------|
| Top (plane='Top', XY) | X→X, Y→Y | 拉伸沿 Z |
| Front (plane='Front', XZ) | 草图X→X, 草图Y→Z | 拉伸沿 Y |
| Right (plane='Right', YZ) | 草图X→Y, 草图Y→Z | 拉伸沿 X |

生成代码前先确定平面→写出映射注释。`query_body(property='spatial_context')` 会返回平面-轴对应关系可核对。

### 11.6 设计→实现降级策略

| 级别 | 策略 | 适用 |
|:---:|------|------|
| Tier 1 | MCP 工具直调 | 草图、拉伸/旋转/孔/圆角、装配、出图 |
| Tier 2 | MCP unsupported 清单外的组合技巧（如 rib 代 lip、rectangular_ex 阵列代自定义阵列） | 受限特征 |
| Tier 3 | `run_macro` VBA 或 UI 人工 | 变量圆角、FaceSet 删除、自定义阵列等 |

### 11.7 设计-实现转换雷区（SE 版）

| # | 设计意图 | 常见错误 | 正确实现 |
|:---:|------|------|------|
| 1 | 单位 | 直接传 50 想表示 50mm | 传 0.05（米）；公式里写 "50 mm" |
| 2 | 旋转轴 | 直接 `create_revolve` | 先 `manage_sketch(action='set_axis')` 再 close |
| 3 | 切除 | `create_extrude(operation='Cut')` 无基体时报错 | `create_extruded_cutout` |
| 4 | 覆盖保存 | 不带 overwrite | `overwrite=True`，否则模态框阻塞 |
| 5 | 圆弧 | 以为 arc 是三点式 | `arc`=圆心+半径+起终角；三点式用 `arc_3pt`(起点/过点/终点) |
| 6 | 一草图多轮廓 | 矩形+圆混画一次拉伸 | 分步：画→close→特征→再画下一个 |
| 7 | 索引 | 参考平面当 0-based | 平面 **1-based**；面/边/特征/视图/组件 **0-based** |
| 8 | 目视验收 | GDI 截屏 | `export_file(format='image')` 走 SE 内部渲染 |

---

## 第十二章：通用国标（GB）设计规范

- GB/T 1804-2000《一般公差》（未注公差 IT14 对应 m 中等精度）
- GB/T 1184-1996《形状和位置公差》—— 标注用 `add_symbol_annotation(type='geometric_tolerance', tolerance_text='…')`
- GB/T 1031-2009《表面粗糙度》—— `add_symbol_annotation(type='surface_finish')`
- 常见表面粗糙度：配合面 Ra0.8~1.6 / 一般面 Ra3.2~6.3 / 毛坯面 Ra12.5~25
- 课程设计说明书结构：封面→目录→方案分析→建模过程→工程图→装配→总结→参考文献

---

## 知识来源与分工

| skill | 职责 |
|-------|------|
| `solid-edge-automation` | 怎么写代码（MCP 119 工具、铁律、unsupported 清单） |
| `se-designer`（本文件） | 怎么设计才对（方法论、验证层级、GB 规范） |
| `solid-edge-batch` | 批量转换 DWG/PDF、装配打包 |

| 版本 | 日期 | 变更 |
|:---:|------|------|
| v1.0.0 | 2026-12-11 | 由 sw-designer v2.6.0 改编：代码层全部映射到 SolidEdge-MCP 工具；删除模具（原第十一章）、Simulation/Flow 章节及模具国标 |
