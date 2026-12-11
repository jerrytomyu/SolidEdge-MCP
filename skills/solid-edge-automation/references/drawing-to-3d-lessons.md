# Solid Edge 图纸→3D 建模经验（Drawing-to-3D Lessons, MCP 版）

> 由 solidworks-automation `references/drawing-to-3d-lessons.md` 改编：
> **方法论原样保留**（bbox 不可信、图纸文本优先、多轮廓、体积校准、ground-truth 对比），
> 所有 SolidWorks COM 代码替换为 SolidEdge-MCP 工具调用；COM 怪癖条目删除
> （VARIANT/LoadFile4/SelectByID2 等在 MCP 层不存在）。模具/冲压条目不在本文件范围。

## 1. 不要相信 bbox 单项通过 🔴

外包围盒吻合 ≠ 模型正确（SW 版实测体积差 10~72%，SE 同理）：

- 凹槽/沉台、凸台环带、PCD 孔组、倒角、O 形圈槽、法兰贴合面厚度——这些二级特征
  被忽略时 bbox 完全不变。
- **规则**：bbox 断言是必要不充分条件。每个零件必须同时核对
  `query_body(property='user_physical_properties')` 的**体积/表面积**，
  以及从图纸整理的**特征清单**（recess/groove/land/holes/chamfer 逐项打勾）。
- MCP 断言链：

```python
before = query_body(property='spatial_context')       # 实体数/包围盒/中心
# ...建模...
after = query_body(property='spatial_context')
assert after.bbox == 预期(米)
vol = query_body(property='user_physical_properties') # 体积差>5% 即有二级特征缺失
```

## 2. DXF 几何常被炸开 + 尺寸活在文本里

机械车间 DXF 里圆常由大量短线段组成而非 CIRCLE 实体；权威尺寸常在
DIMENSION/MTEXT（`55.0`、`15%%D`）里，不在几何上。

- **规则**：先解析 DIMENSION/MTEXT/TEXT 拿尺寸，弧/线聚类只做兜底；
  绝不因为"看着是圆"就假设有 CIRCLE 实体。
- SE 侧导入：`import_file(file_path=r'...\part.step')`（STEP/IGES/Parasolid→新文档）；
  DXF 参考用 Solid Edge 的 2D 导入或按台账重画，MCP 没有 DXF 尺寸解析器——
  **解析在脚本层做**（ezdxf 等），MCP 只负责重建。

## 3. 通孔稳健模式：单草图多闭合轮廓

SW 的"外环+内环一次 FeatureExtrusion2"在 SE 对应：

```python
manage_sketch(action='create', plane='Top')
draw(shape='circle', center_x=0, center_y=0, radius=0.0275)     # 外环
draw(shape='circle', center_x=0, center_y=0, radius=0.0107)     # 内环(严格在内)
manage_sketch(action='close', closed=True)                       # validation_code=0
create_extrude(method='finite', distance=0.030)                  # 自动成环→带孔实体
```

- 内轮廓必须**严格**在外轮廓内且闭合，否则 close 校验非 0 / 特征失败。
- 仍需单独处理的：面凹槽/非通腔（`create_extruded_cutout(method='finite')`）、
  阶梯外圆（分段 revolve/extrude）、倒角圆角（`create_chamfer`/`create_round`）。
  **只做了通孔拉伸就不要宣称凹槽/台阶已完成**（诚实报告）。

## 4. MCP 层替代原 COM 怪癖条目

| SW COM 坑 | MCP 对应事实 |
|-----------|--------------|
| ForceRebuild3 | `recompute(scope='model')`，关键特征后必调 |
| GetMassProperties 元组 | `query_body(property='user_physical_properties')`（需先 `manage_material` 才有质量） |
| GetPartBox(True)=SI 米 | MCP 全部返回**米**，无单位漂移；断言直接比对 |
| LoadFile4 返回 (doc,status) 元组 | `import_file` 直接产出新文档 |
| SaveAs 需要 VARIANT 包装 | `save_document`/`export_file` + `overwrite=True`（漏了 → 模态框阻塞） |
| SelectByID2 null variant | MCP 无选择器概念，全部走 0-based 索引 + 1-based 平面索引 |

## 5. 校准闭环（Minimum W-A-R）

每个零件完成后最少五项检查（全部 MCP 只读工具）：

1. 特征数增加（`diagnose_feature_tool` 抽查关键索引）；
2. 实体数 == 预期（`query_body(property='spatial_context')`）；
3. 排序后的包围盒三边在容差内；
4. 体积在图纸估算容差内（**不是**外圆柱体积）；
5. 二级特征清单逐项核对：槽径/槽深、凸台长度、孔数与分布圆、倒角角度。

体积误差大而 bbox 完美 ⇒ 几乎必然缺内部/二级特征——**重做特征树，不许缩放凑数**。

## 6. Ground-truth 对比工作流

1. 收齐图纸（DXF/PDF）+ 官方 STEP/模型文件（如有）；
2. 先从图纸文本提取尺寸建台账；
3. 仅凭图纸用 MCP 自动建模；
4. `import_file` 导入 ground-truth STEP；
5. 对比体积/表面积/质心（`query_body(property='user_physical_properties')`）+ 特征清单；
6. 把差值写回本 lessons / 生成器代码；
7. 重跑验证（多轮 open + measure）。

产物放项目工作目录，不要堆桌面；覆盖输出统一 `overwrite=True`。

## 7. 下一步优化优先级

1. 图纸文本尺寸解析器（DXF MTEXT/DIMENSION），不是只有实体几何；
2. 从台账自动生成特征清单校验器；
3. 多步 builder：法兰带+管体+内孔；盘体+面槽（对应 MCP 多特征链）；
4. 用同一清单反推体积估算器；
5. STEP ground-truth 导入+对比 harness（`import_file` + physical properties）；
6. 多轮廓单草图拉伸保持为通孔默认策略。
