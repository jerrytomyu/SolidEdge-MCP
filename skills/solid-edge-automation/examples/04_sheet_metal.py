"""
Solid Edge MCP 自动化示例 4: 钣金件 + 展开图
（替代原 solidworks-automation 的 04_simulation.py —— Solid Edge 无模具模块,
  MCP 未暴露 Simulation/Flow API, 不得凭空编写仿真调用）

流程: sheet_metal 文档 → 切 synchronous 模式 → 草图 → 基体 tab → 边线法兰 sync → 展开 DXF

⚡ 2026-12-11 真机实测结论（天工 CAD 2025 环境，225.03；SE 2026 引用前复验）:
  1. create_sheet_metal_base(type='flange'/'contour_advanced') 报 E_FAIL,
     只有 type='tab' 可靠 → 基体用 tab(thickness + width 必传)
  2. create_flange 的 ordered 路线(AddFlange*)在 SE2026 记录特征但不生成几何,
     必须: 建文档后先 manage_feature_tree(set_mode='synchronous') 再建基体,
     然后 create_flange(method='sync')。事后切换模式无效(E_FAIL)
  3. 基体 tab 的 6 个面中, 大面(100×60mm)在 face_index 4/5, 边线法兰挂 face_index=4
  4. validation_code=-103 在矩形草图上是良性的, 以实体是否生成为准
  5. export_file(format='flat_dxf') 对钣金文档有效(实测 ~32KB)
"""

import json
import os

from _mcp_client import SolidEdgeMCP, mm


def create_sheet_metal_bracket(out_dir="."):
    mcp = SolidEdgeMCP()
    try:
        print("[1/5] 连接, 新建钣金文档, 切 synchronous 模式...")
        mcp.start()
        mcp.call("create_document", type="sheet_metal")
        mcp.call("manage_feature_tree", action="set_mode", mode="synchronous")

        print("[2/5] Top 平面 100×60mm 草图 → 基体 tab t=2mm...")
        mcp.call("manage_sketch", action="create", plane="Top")
        mcp.call("draw", shape="rectangle",
                 x1=0.0, y1=0.0, x2=mm(100), y2=mm(60))
        mcp.call("manage_sketch", action="close", closed=True)
        base = mcp.call("create_sheet_metal_base", type="tab",
                        thickness=mm(2), width=mm(20))
        print("  base:", json.dumps(base.get("structuredContent", {}),
                                    ensure_ascii=False)[:160])

        print("[3/5] 边线法兰 20mm（sync, 大面 face_index=4）...")
        fl = mcp.call("create_flange", method="sync",
                      face_index=4, edge_index=0,
                      flange_length=mm(20), inside_radius=mm(1))
        print("  flange:", json.dumps(fl.get("structuredContent", {}),
                                      ensure_ascii=False)[:200])
        mcp.call("recompute", scope="model")

        print("[4/5] W-A-R 断言: 实体包围盒应含 20mm 法兰高度...")
        sp = mcp.call("query_body", property="spatial_context").get("structuredContent") or {}
        print("  spatial:", json.dumps(sp.get("bounding_box"), ensure_ascii=False))
        assert sp.get("body_count", 0) >= 1, "W-A-R: 无实体"
        bb = sp.get("bounding_box") or {}
        dims = bb.get("dimensions") or {}
        assert dims.get("z", 0) >= mm(15), f"W-A-R: 法兰未生效 z={dims.get('z')}"

        print("[5/5] 保存 + 展开 DXF 导出...")
        par = os.path.abspath(os.path.join(out_dir, "bracket_sm.par"))
        mcp.call("save_document", method="save", file_path=par, overwrite=True)
        dxf = os.path.abspath(os.path.join(out_dir, "bracket_sm_flat.dxf"))
        mcp.call("export_file", format="flat_dxf", file_path=dxf, overwrite=True)
        assert os.path.exists(dxf) and os.path.getsize(dxf) > 0, "展开 DXF 未生成"
        print(f"  ✓ {dxf} ({os.path.getsize(dxf)} bytes)")
        print("\n✓ 钣金件完成")
    finally:
        mcp.close()


if __name__ == "__main__":
    print("=== Solid Edge MCP 示例 4: 钣金件 + 展开图 ===\n")
    create_sheet_metal_bracket()
