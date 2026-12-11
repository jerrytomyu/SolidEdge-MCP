# SE设计狮 — Solid Edge 专业设计手册（MCP 版）

> 由 sw-designer `references/design-manual.md`（v2.6.0，17 章）改编：
> **保留全部设计方法论**，代码/工具映射到 SolidEdge-MCP（119 工具）；
> **删除**：第九章中的模具设计/Simulation/Flow 小节、第十一章冲压模具设计（Solid Edge
> 无对应模块、MCP 未暴露仿真 API）。用法：`rg -n "关键词" references/design-manual.md`
> 定位后窄读，不要整读。

## 第一章：参数化设计

### 1.1 核心原理

参数化 = 用参数、变量及数学关系驱动设计对象变化。Solid Edge 对应机制是
**Variable Table（变量表）**——MCP `manage_variable`。

### 1.2 四大工具对照（SW → SE/MCP）

| SW | Solid Edge / MCP |
|----|------------------|
| 方程式 + 全局变量 | `manage_variable(action='set'/'set_formula')`，公式裸数字按文档单位解析，显式写 `"25 mm"` 最稳 |
| 配置管理器 | 族表 `manage_component(action='swap_family')`；特征抑制 `manage_feature_tree(action='suppress')` |
| 设计表(Excel) | MCP 无设计表 API → 脚本层参数表 + `manage_variable` 循环 |
| API 二次开发 | SolidEdge-MCP 119 工具（solid-edge-automation skill） |

### 1.3 常见错误（四大类）

| 类别 | 问题 | 解决 |
|------|------|------|
| 命名 | 变量名含空格/特殊符号 | 英文/数字/下划线 |
| 单位 | mm/inch 混用 | MCP 一律传**米**；公式带单位字符串 |
| 关联逻辑 | 循环引用 / 引用被抑制特征 | `manage_variable(action='query', pattern='*')` 核对依赖 |
| 重建 | 改变量后未重建 | `recompute(scope='model')` + `query_body(spatial_context)` 断言 |

## 第二章：自动化建模方法

### 2.1 三级自动化体系

| 级别 | 方法 | 适用 |
|------|------|------|
| 初级 | MCP 工具链直接建模 | 标准件、参数化系列 |
| 中级 | MCP + 变量表驱动 | 批量修改、变体生成 |
| 高级 | `run_macro`（VBA）/ 原生 COM | MCP unsupported 的极少数操作（FaceSet 删除、变量圆角等）。⚠ .vba 必须真实存在，否则模态框阻塞会话 |

### 2.2 脚本开发流程（最佳实践，承 SW 13.5）

```
1. 先跑最小验证链（方块 primitive + 一个 cutout）确认连接与断言环境 ✅
2. 再写完整脚本，每个特征后 recompute + query_body 断言
3. 每次工具调用检查 isError，失败立即熔断 return，不在错误基础上继续
4. 日志全量落文件，方便复盘
```

## 第三章：批量零件设计

1. **变量表驱动**：母版文档循环 `manage_variable(set)` → `recompute` →
   `save_document(method='copy_as', file_path=…)`（copy_as 保持当前文档活动，天然适合出变体）。
2. **装配替换**：`manage_component(action='replace', new_file_path=…, replace_all=True)`。
3. **批量转换**：`open_document(method='background')` → `export_file` →
   `close_document(save=False)`；或工作区 `solid-edge-batch` 技能。
4. 批量前跑 1 个样本目视验收；保留母版作回退点；每批 ≤20 件防 COM 堆积。

## 第四章：性能优化

- `app_config(property='set_performance', delay_compute=True, screen_updating=False)`
  批量期间关即时刷新，结束恢复；
- `manage_sketch(action='set_visibility', visible=False)` 隐藏草图噪声；
- 卡死排查：`get_active_command` 看命令挂起；模态框须人工点掉（见 MCP 坑位手册第 1 节）。

## 第五章：建模前规划

### 5.1 零件建模思考清单

1. 用途 → 精度、材料（`manage_material`）、表面处理；
2. 对称特征 → 建一半 + `create_mirror(method='basic', mirror_plane_index=…)`；
3. 未来会改的尺寸 → 变量表；
4. 基准面选择 → 与工程图投影方向对上（1=Top/XY, 2=Right/YZ, 3=Front/XZ）；
5. 参考其他零件 → 装配内 `sketch_project`。

### 5.2 建模策略选择

| 零件类型 | MCP 策略 |
|----------|----------|
| 轴类 | `manage_sketch(set_axis)` → `create_revolve` + `create_pattern` |
| 板类 | `create_extrude` + `create_extruded_cutout` |
| 壳体 | `create_extrude(method='thin_wall')` 或曲面 `thicken` |
| 曲面产品 | `create_lofted_surface`/`create_swept_surface` → `thicken` |
| 管件/线材 | `create_sweep`（path_profile_index） |
| 塑料件 | 基体 + `create_reinforcement(type='rib')` + `create_draft_angle` |
| 钣金件 | `create_sheet_metal_base(type='tab')`（SE2026 实测）→ `create_flange(method='sync')` |
| 框架 | `draw_3d_line` → `structural_frame` |

### 5.3 特征创建黄金顺序

基体（拉/旋/扫/放）→ 切除/孔 → 倒角/圆角 → 装饰（`create_surface_mark`）→ 阵列/镜像。
⛔ 圆角不要放前面。

## 第六章：草图与零件技巧

### 6.1 草图闭合铁律

`manage_sketch(action='close', closed=True)` 的 `validation_code=0` 才能出实体；
非 0 用 `get_geometry` 逐条排查（断点/重叠/开口），杂点用
`sketch_advanced_modify(action='clean', small_tolerance=0.0001)`。

### 6.2 特征报错速诊

| 报错 | 原因 | MCP 排查 |
|------|------|----------|
| 拉伸失败 | 草图交叉/不封闭 | close 的 validation_code；clean |
| 圆角失败 | 半径大于相邻面 | 减小 radius 或 `on_face` |
| 放样扭曲 | 截面点数不一致 | 统一每段元素数与起始点 |
| 切除无效果 | Cut 无基体 | 改 `create_extruded_cutout` |
| 后续调用全挂 | 模态框阻塞 | 文件存在性/overwrite；`get_active_command` |

## 第七章：装配体设计

1. 自底向上：先零件后装配（`add_assembly_component`）；
2. 自顶向下：装配内 `sketch_project` 引用组件几何；
3. 混合：框架自上而下 + 标准件自下而上。

**配合黄金顺序**：`manage_component(action='ground')` 基准件 → `mate` 锚定 →
`axial_align` 对轴 → `angle`/offset 收尾。旋转件留自由度，不要三平面锁死。
面索引一律先 `query_body(property='faces')` 探明，不得凭空猜。

## 第八章：工程图出图

### 标注顺序（国标）

总体尺寸 → 定位尺寸 → 定型尺寸 → 公差 → 形位公差 → 粗糙度。
❌ 封闭尺寸链、重复标注。

### MCP 出图要点（真机实测）

- 主路线：零件已存盘且活动 → `manage_sheet(action='create_drawing', views=[...])`；
- 直接开 .dft 无 model link（`No model link found`）→ GB 图框走原生 COM（知识库）；
- 尺寸吸附：先 `manage_drawing_view(action='move')` 摆视图到已知坐标再给两点；
- 装配图价值：`create_table(type='parts_list', auto_balloon=True)`；
- 输出：Draft 用 `format='pdf'/'dxf'`（`image` 对 Draft 不可用）；
- 幅面：A0 1189×841 / A1 841×594 / A2 594×420 / A3 420×297 / A4 297×210 mm。

## 第九章：专业模块速查（Solid Edge 实际能力）

### 曲面
G0→G1→G2；`create_bounded_surface`/`create_lofted_surface` 造型，`thicken` 实体化。
能做实体不碰曲面。

### 钣金
K因子：钢 0.44 / 不锈钢 0.35 / 铝 0.33 / 铜 0.35。最小折弯半径 ≥ 板厚；孔距折弯边 ≥ 2T+R。
MCP 实测路线：先 `set_mode='synchronous'` 再建基体；`create_sheet_metal_base(type='tab')`；
`create_flange(method='sync')`；展开 `export_file(format='flat_dxf')`。

### 焊件（结构框架）
`draw_3d_line` 3D 路径 → `structural_frame(part_filename=型材截面, path_indices=[…])`。

### 线束
`wiring(type='wire'/'cable'/'bundle'/'splice')` —— Solid Edge 特色。

> ⛔ 模具设计 / Simulation / Flow：Solid Edge 无对应模块、MCP 未暴露 API。
> 遇到此类需求如实告知，不凭空编写。

## 第十章：设计检查清单

### 建模
- [ ] close 校验 validation_code=0
- [ ] 无失败/异常特征（`diagnose_feature_tool` 抽查）
- [ ] 材料已指定（`manage_material`）
- [ ] 变量命名合法、公式无循环引用
- [ ] 修改后 `recompute(scope='model')` 通过

### 装配体
- [ ] 无过约束（保留应有自由度）
- [ ] 干涉：MCP interference 不可达 → UI / bounding_box 粗判
- [ ] BOM 正确（`query_component(property='bom')`）

### 工程图
- [ ] 视图完整、尺寸不缺、无封闭尺寸链
- [ ] 明细栏在图框内、标题栏无"没有参考"
- [ ] PDF 导出后目视验收

## 第十一章：正交几何设计核心铁律

### 11.1 设计环境净化 🔴
第一步 `diagnose_api` 查当前文档状态；遗留文档 `close_document(scope='all', save=False)`
（⚠ 会关掉所有未保存文档，须先确认）；异常退出也要收尾，严禁垃圾画布。

### 11.2 实体级验证取代过程计数 🔴
```
L1: 工具返回无 isError                      → 最弱
L2: 特征数变化                              → 假阳性（空草图也建特征）
L3: query_body(spatial_context) 实体+包围盒  → ✅ 基本可信
L4: user_physical_properties + measure      → ✅ 体积/质量/距离
L5: export_file(format='image') 目视         → 最高
```
设计规范：验证必须到 L3；交付必须 L5。

### 11.3 基准面选择的设计决策 🔴
永远在系统基准面（Top/Right/Front）+ 绝对坐标上描述几何；不在实体斜面上直接建草图。
偏移平面：`create_ref_plane(method='offset', parent_plane_index=…, distance=…)`，
之后 `manage_sketch(action='create_on_plane', plane_index=4+)` 在其上画。

### 11.4 贯穿意图优先 🔴
通孔/通槽 `method='through_all'`——"无论模型怎么变，这个特征永远切穿"，不猜深度。

### 11.5 坐标系映射 🔴

| 草图平面 | 平面坐标 | 拉伸方向 |
|----------|---------|---------|
| Top (XY) | X→X, Y→Y | Z |
| Front (XZ) | 草图X→X, 草图Y→Z | Y |
| Right (YZ) | 草图X→Y, 草图Y→Z | X |

写代码前先定平面→写映射注释。`query_body(property='spatial_context')` 返回平面-轴映射可核对。

### 11.6 设计→实现降级策略

| 级别 | 策略 | 适用 |
|:---:|------|------|
| Tier 1 | MCP 工具直调 | 草图、拉/旋/孔/圆角、装配、出图 |
| Tier 2 | unsupported 清单外的组合技巧（rib 代 lip、三角坐标循环 hole 代圆形阵列） | 受限特征 |
| Tier 3 | `run_macro` VBA 或 UI 人工 | 变量圆角、FaceSet 删除、自定义阵列 |

### 11.7 设计-实现转换雷区（SE 版）

| # | 设计意图 | 常见错误 | 正确实现 |
|:---:|------|------|------|
| 1 | 单位 | 传 50 想表示 50mm | 传 0.05（米）；公式写 "50 mm" |
| 2 | 旋转轴 | 直接 `create_revolve` | 先 `manage_sketch(action='set_axis')` 再 close |
| 3 | 切除 | `create_extrude(operation='Cut')` 无基体 | `create_extruded_cutout` |
| 4 | 覆盖保存 | 不带 overwrite | `overwrite=True`，否则模态框阻塞 |
| 5 | 圆弧 | 以为 arc 是三点式 | `arc`=圆心+半径+起终角；三点式 `arc_3pt` |
| 6 | 一草图多轮廓 | 矩形+圆混画一次拉伸 | 通孔环用同心多轮廓 OK；不相交多轮廓分步：画→close→特征→再画 |
| 7 | 索引 | 参考平面当 0-based | 平面 **1-based**；面/边/特征/视图/组件 **0-based** |
| 8 | 目视验收 | 外部截屏 | `export_file(format='image')` 走 SE 内部渲染（仅 3D 窗口） |

## 第十二章：连接件避坑指南（叉形接头实战，SE 版）

### 12.1 先判形态
看到"叉耳/clevis"图纸先读三视图主方向：

| 图纸特征 | 类型 | 设计策略 |
|---|---|---|
| 圆盘底座+竖双耳，正视孔在圆头内，侧视有槽底高 | 竖直叉耳支座 | 底座 → 槽底实体桥 → 两片耳板 → 孔 |
| 水平连杆端部开叉 | 水平叉形接头 | 叉部基体 → 柄部 → 槽 → 端孔 |

竖直叉耳尺寸优先级：底座直径/高 → 耳总高/宽 → 耳包深/槽宽 → 槽底高 → 孔径/孔心。
槽底高度必须建成"以下实体连接、以上贯通镂空"；孔心缺尺寸可按圆头 R=耳宽/2 推断并标注。

### 12.2 建模分段策略（MCP 化）

| 阶段 | MCP 操作 |
|------|----------|
| 叉部基体 | Front 平面草图 → `create_extrude(method='symmetric', distance=…)`（对称拉伸免选边） |
| 扁柄 | 探明后端面（`query_body(property='extreme_point', direction_x=-1)`）→ 偏移平面草图 → extrude |
| 端部 R 半圆+通孔 | `draw(arc)` + `create_hole(method='through_all')` |
| U 形槽 | `create_extruded_cutout(method='through_all')`，槽宽居中用对称坐标 ±w/2 |

### 12.3 面/位置定位策略

| 目标 | MCP 方法 | 可靠性 |
|------|----------|:---:|
| 系统基准面 | `manage_sketch(create, plane=…)` | ⭐⭐⭐⭐⭐ |
| X 最小面 | `query_body(property='extreme_point', direction_x=-1)` | ⭐⭐⭐⭐⭐ |
| 指定面法向 | `query_face(property='normal', face_index=i)` | ⭐⭐⭐⭐ |
| 射线选面 | `query_body(property='faces_by_ray', …)` | ⭐⭐⭐（几何变形后易脱靶，兜底用） |

### 12.4 尺寸居中公式
总高 50mm 的柄部 Z 居中 → 坐标 ±0.0125 m；槽宽 25mm 居中 → ±0.0125 m。
一律以对称中心为原点写 ±half，不写 0~h。

## 第十三章：双重嵌套纠错环 — 设计验证层级体系

### 13.1 四级信任层级（MCP 版）

| 层级 | 验证方式 | 可信度 | 假阳性风险 |
|:---:|------|:---:|------|
| L1 | 工具返回无 isError | ⭐ | 极高——SE2026 实测 ordered 钣金 flange 记录特征但不出几何 |
| L2 | 特征数增长（diagnose_feature_tool） | ⭐⭐ | 高——空草图也建特征 |
| L3 | `query_body(spatial_context/user_physical_properties)` | ⭐⭐⭐⭐ | 低——抓不到"槽切反了"这类宏观错误 |
| L4 | `export_file(format='image')` 多视图 + VLM 交叉审查 | ⭐⭐⭐⭐⭐ | 极低 |

### 13.2 为什么必须双环
"调用不报错 + recompute 通过" ≠ "模型画对了"。内环保证**调用链能跑**
（isError 熔断 + recompute），外环保证**几何正确**（L3 断言 + L4 视觉）。
双环分离是设计意图的表达，不是实现细节。

### 13.3 迭代中止决策

| 决策点 | 规则 | 理由 |
|------|------|------|
| 内环重试 | ≤5 轮 | 超过多为环境/模态框问题 |
| 外环迭代 | 3~8 轮按复杂度 | 超出说明设计意图本身有问题 |
| 同类错误重复 | 3 次 → 熔断 | 根本性错误，不是参数微调能解决 |
| 优先级 | 几何 FAIL 先于视觉 FAIL | 几何是硬错误，视觉是软错误 |

### 13.4 VLM 审查（SE 版）

几何内核抓不到的靠视觉：槽切了外侧（实体数对形状错）、凸台偏左、盲孔当通孔、耳片不对称。
Prompt 原则：① 先给 L3 数据（实体数/包围盒/体积）当地面真相；② 5 项逐项判定清单；
③ 输出 PASS/FAIL/MODIFY 结构化；④ FAIL 必须给到具体调用/坐标的修改建议。
⚠ Draft 文档不能 `format='image'`（实测报错），工程图视觉审查导 PDF 再转图。

### 13.5 状态机

```
[待执行] → 内环(调用链+recompute) → [执行通过] → 外环 L3 几何断言
   ├─ PASS → L4 视觉QA → PASS → ✅ 交付
   └─ FAIL → 偏差数据 → 修参数/修调用 → [待执行]（同错3次熔断上报）
```

## 第十四章：斜面建草图的绝对禁止规则 🔴

**绝对禁止在斜面上新建草图用于拉伸/切除**——草图平面坐标系倾斜，拉伸沿面法向而非世界方向，
特征悬空或歪斜，换参数也救不回来。

正确设计决策：
- 在 Front/Top/Right 系统平面画轮廓；
- 需要"从斜面长出"的竖直特征：世界平面轮廓 + `create_extrude(method='symmetric')` 对称穿过；
- 确实要在斜面方向加工：`create_ref_plane`（offset/tangent 法）建平行参考面 →
  `manage_sketch(action='create_on_plane', plane_index=4+)`。

决策树：
```
需要竖直特征（耳片/凸台）？
├── 顶面水平？ → 顶面草图可行
├── 侧面倾斜？ → ⛔ 禁止斜面草图 → Front 平面轮廓 + symmetric 拉伸
└── 必须沿斜面加工？ → create_ref_plane 建平行面再 create_on_plane
```

## 第十五章：参数化设计的 Python 封装架构

### 15.1 参数表 vs 硬编码

```python
# ❌ 硬编码
draw(shape='rectangle', x1=-0.05, y1=0, x2=0.05, y2=0.03)

# ✅ 参数表驱动（毫米进、米出）
PARAMS = {"base_width": 100.0, "base_height": 60.0, "t": 2.0}
mm = lambda v: v / 1000.0
w2 = mm(PARAMS["base_width"]) / 2
draw(shape='rectangle', x1=-w2, y1=0, x2=w2, y2=mm(PARAMS["base_height"]))
```

**设计规范**：所有尺寸来源于 `PARAMS`，脚本不得出现裸数字；即使单件也建参数表。
封装成类（`self.call(...)` 走 MCP 客户端）以获得复用/可测/异常清理（try/finally 关文档）。

### 15.2 验证闭环

```
PARAMS → MCP 建模 → spatial_context 包围盒断言 → 与期望比对 → 修正 PARAMS
   ↑                                                              |
   └──────────────────────────────────────────────────────────────┘
```
验证不是可选步骤，是设计的强制性组成部分。

## 第十六章：通用国标（GB）设计规范

- GB/T 1804-2000 一般公差（未注公差 IT14/m 级）
- GB/T 1184-1996 形位公差 → `add_symbol_annotation(type='geometric_tolerance', tolerance_text='…')`
- GB/T 1031-2009 表面粗糙度 → `add_symbol_annotation(type='surface_finish')`
- 粗糙度常值：配合面 Ra0.8~1.6 / 一般面 Ra3.2~6.3 / 毛坯 Ra12.5~25
- 课设说明书结构：封面→目录→方案分析→建模过程→工程图→装配→总结→参考文献
- （模具/冲压相关国标随源第十一章一并删除）

## 知识来源与版本

| 版本 | 日期 | 变更 |
|:---:|------|------|
| v1.1.0 | 2026-12-11 | 对齐 sw-designer v2.7.0 分层结构：新增 references 手册；补连接件避坑、双重嵌套纠错环、斜面禁令、参数表封装四章（MCP 化）；SE2026 实测结论并入 |
| — | — | 由 sw-designer design-manual v2.6.0 改编，删除模具/冲压/仿真章节 |
