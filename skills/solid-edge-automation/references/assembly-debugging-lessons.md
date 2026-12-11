# Solid Edge 装配调试经验（Assembly Debugging Lessons, MCP 版）

> 由 solidworks-automation `references/assembly-debugging-lessons.md` 改编：
> 核心教训（重复实例计数、实际变换点、渲染截图进验证环、过程截图、卫生纪律）
> **全部保留**——它们是 CAD 无关的；代码/工具名替换为 SolidEdge-MCP，
> SolidWorks 专有 API（TransformPoint/AddMate3/ComposeTransform）改为 MCP 等价物。

## 核心教训

1. **单项数值检查不可信**。摆位变换看起来"点重合"，标准视图里装配可能依然明显错误。
   渲染视图必须与图纸的 front/top/side/iso 参考逐项比对：
   `camera_control(action='set_orientation', view='Iso'/'Front'/'Top'/'Right')` +
   `export_file(format='image', overwrite=True)`（Bottom/Back/Left 用对面视图+rotate 180°）。

2. **把目标装配当装配读，不要当孤立零件读**。图纸要求：
   支座 1 件、叉形连杆 2 件、销轴 2 件、支座-连杆间 1 销、连杆-连杆间 1 销。
   建模前用 `query_component(property='tree')` / `'bom'` 对照清点。

3. **从图纸识别重复件**。同一叉形连杆在头部和支座侧都出现 → 同一 .par 插两次
   （`add_assembly_component` 同一路径两次，位置不同），**不要用多余的销轴
   顶替缺失的重复连杆**。

4. **用组件的实际装配变换验证摆位**，不要假设世界坐标。
   放在 (0,0,0) 的支座，其孔中心不一定在世界坐标的假定位置。稳健模式：
   - 用 `query_component(property='transform', component_index=i)` 读回实际变换；
   - 结合零件内孔坐标手算装配系孔心；
   - 以此**实际点**为第二个连杆/销轴的目标位置（`set_component_orientation`
     origin + angle，或 `transform_component(method='move', dx,dy,dz)`）；
   - 每一步后用 `query_component(property='bounding_box')` 断言落位。

5. **截图是验证环的一部分**，至少：插基准件后 iso、插第一连杆后 iso、
   插销轴与重复件后 iso、top、front。

6. **课程/审计类交付要回放建模过程**：每个主要凸台/切除/孔/装配落位后
   `export_file(format='image')` 存一张过程图，而不是只交最终图。

## 装配完成前检查清单

- [ ] 生成的 iso 视图 vs 图纸 iso 视图；
- [ ] front/top/side 关系对照图纸，不只看一个视角；
- [ ] 重复件数量：图纸 vs `query_component(property='count')` 与 `'tree'`；
- [ ] 每根销确实穿过一对可见孔（截面/多视角目视）；
- [ ] 叉/单耳嵌套关系正确；
- [ ] 任何标准视图里没有零件悬空；
- [ ] 关系清单核对：`manage_relation(action='list')`；
- [ ] 干涉：MCP `query_component(property='interference')` 实测不可达 →
      bounding_box 重叠粗判 + UI 检查，**不得谎称已自动干涉检查**；
- [ ] 修正装配后重新生成全部截图；
- [ ] 收尾 `close_document` / `manage_connection(action='disconnect')`，不留僵尸窗口。

## 稳健摆位模式（MCP 版）

```python
# 支座: 落原点并固定
add_assembly_component(method='basic', file_path=BRACKET, x=0, y=0, z=0)
manage_component(action='ground', component_index=0, ground=True)

# 孔心在装配系的实际位置 = 组件变换 ∘ 零件局部孔坐标(米)
tr = query_component(property='transform', component_index=0)
hole_asm = apply_transform(tr, local=(0.0, 0.115, 0.0))

# 连杆: 以实际孔心为目标摆位 + 转角
set_component_orientation(method='set_transform', component_index=1,
                          origin_x=hole_asm[0], origin_y=hole_asm[1], origin_z=hole_asm[2],
                          angle_x=0, angle_y=0, angle_z=135)
# 配合收尾: 同轴 + 端面贴合
add_assembly_constraint(type='axial_align', component1_index=0, component2_index=1,
                        face1_index=cyl_face_a, face2_index=cyl_face_b)   # 面索引先 query_body(faces) 探明
add_assembly_constraint(type='mate', component1_index=1, component2_index=2,
                        face1_index=flat_a, face2_index=flat_b)
```

摆位后**用装配 bbox 做位姿硬校验**（手算期望 bbox，逐项 ±2mm 断言），再截图目视。

## 隐私与仓库卫生

不要提交生成物：`.par/.asm/.dft`、渲染截图、含私人路径的文档、临时锁文件、
凭据/token。仓库只留可复用源码与经验；用户交付物放用户目录。
