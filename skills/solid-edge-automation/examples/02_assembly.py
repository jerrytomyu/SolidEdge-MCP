"""
Solid Edge MCP 自动化示例 2: 装配体建模
创建装配体、添加组件、接地基准件、配合、干涉检查、BOM、保存

对应 solidworks-automation/examples/02_assembly.py:
  NewDocument(gb_assembly.asmdot) → create_document(type='assembly')
  AddComponent5(path,0,'',False,'',x,y,z) → add_assembly_component(method='basic', file_path, x,y,z)
  AddMate3(mate_type,...)          → add_assembly_constraint(type='mate'/'axial_align'/'angle', ...)
  ToolsCheckInterference2          → (MCP interference 实测不可达, 用 bounding_box 粗判)

铁律: 组件/面索引 0-based, 参考平面 1-based; 位置米、角度度。
"""

import json
import os

from _mcp_client import SolidEdgeMCP, mm


def build_assembly(part_paths, out_asm):
    mcp = SolidEdgeMCP()
    try:
        print("[1/4] 连接并新建装配体...")
        mcp.start()
        mcp.call("create_document", type="assembly")

        print("[2/4] 添加组件...")
        for i, p in enumerate(part_paths):
            p = os.path.abspath(p)
            # 文件必须存在: open/add 不存在的路径 → Solid Edge 模态框阻塞
            assert os.path.exists(p), f"零件文件不存在: {p}"
            mcp.call("add_assembly_component", method="basic",
                     file_path=p, x=mm(60 * i), y=0, z=0)
        cnt = mcp.call("query_component", property="count")
        print("  组件数:", json.dumps(cnt, ensure_ascii=False)[:200])

        # 基准件接地
        mcp.call("manage_component", action="ground", component_index=0, ground=True)

        # === 配合 ===
        # mate/align 用平面面索引, axial_align 用圆柱面面索引（均 0-based）。
        # 面索引必须先用 query_body(property='faces') 探明, 不要凭空猜（铁律3）。
        # 示例调用形式:
        # mcp.call("add_assembly_constraint", type="axial_align",
        #          component1_index=0, component2_index=1,
        #          face1_index=1, face2_index=0)
        # mcp.call("add_assembly_constraint", type="mate",
        #          component1_index=0, component2_index=1,
        #          face1_index=0, face2_index=0)
        print("[3/4] 关系检查...")
        rel = mcp.call("manage_relation", action="list")
        print("  关系:", json.dumps(rel, ensure_ascii=False)[:160])
        # ⚠ 实测: query_component(property='interference') 不可达
        #   (CheckInterference 走 out 参数, pywin32 拿不到) → 用包围盒粗判重叠
        bb0 = mcp.call("query_component", property="bounding_box", component_index=0)
        bb1 = mcp.call("query_component", property="bounding_box", component_index=1)
        print("  bbox0:", json.dumps(bb0, ensure_ascii=False)[:160])
        print("  bbox1:", json.dumps(bb1, ensure_ascii=False)[:160])

        print("[4/4] BOM 与保存...")
        bom = mcp.call("query_component", property="bom")
        print("  BOM:", json.dumps(bom, ensure_ascii=False)[:300])
        out = os.path.abspath(out_asm)
        mcp.call("save_document", method="save", file_path=out, overwrite=True)
        assert os.path.exists(out) and os.path.getsize(out) > 0
        print(f"  ✓ 已保存: {out}")
    finally:
        mcp.close()


if __name__ == "__main__":
    print("=== Solid Edge MCP 示例 2: 装配体建模 ===\n")
    # 先运行 01 生成 cylinder_part.par
    build_assembly(["cylinder_part.par", "cylinder_part.par"], "demo_asm.asm")
