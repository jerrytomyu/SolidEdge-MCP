"""
Solid Edge MCP 自动化示例 3: 工程图生成
从已保存的零件生成工程图（三视图+等轴测）、尺寸标注、导出 PDF/DXF

对应 solidworks-automation/examples/03_drawing.py:
  NewDocument(gb_drw-a4.drwdot)   → manage_sheet(action='create_drawing', views=[...])
  Create3rdAngleViews2(part_path) → create_drawing 内部完成(自动 ModelLink + AddPartView)
  AddHorizontal/VerticalDimension → add_dimension_annotation(坐标吸附最近图元)
  SaveAs3(pdf)                    → export_file(format='pdf', overwrite=True)

⚡ 2026-12-11 真机实测结论（天工 CAD 2025 环境，225.03；路径类结论在
   Siemens Solid Edge 2026 上引用前请复验）:
  1. 正确路线: 零件已保存且为活动文档 → manage_sheet(create_drawing, views=[...])。
     它自动建 model link 并放置 Front/Top/Right/Isometric 四视图
  2. ⚠ open_document 直接打开 .dft(含 GB 模板)时文档无 model link,
     add_drawing_view 报 "No model link found. Create a drawing with
     create_drawing() first." → MCP 路线下 GB 图框+模型视图组合暂不可行,
     需原生 COM ModelLinks.Add(见知识库 concepts/solid-edge-com-drafting.md)
  3. 视图先用 manage_drawing_view(action='move', x, y) 挪到已知坐标,
     再在该坐标 ±尺寸范围内给 add_dimension_annotation 两点 → 吸附成功,
     返回 attached_to 证据; 距离点远了报 "No element to dimension from found near ..."
  4. export_file(format='image') 对 Draft 文档报 "Cannot access view object",
     工程图目视验收走 PDF; 3D 零件窗口 image 截图正常
"""

import json
import os

from _mcp_client import SolidEdgeMCP, mm


def create_drawing_from_part(part_path, out_dir="."):
    mcp = SolidEdgeMCP()
    try:
        part_path = os.path.abspath(part_path)
        assert os.path.exists(part_path), f"零件不存在: {part_path}"

        print("[1/4] 连接, 打开零件（create_drawing 要求模型为活动文档）...")
        mcp.start()
        mcp.call("open_document", method="foreground", file_path=part_path)

        print("[2/4] 一步生成 前/俯/右/等轴测 视图...")
        r = mcp.call("manage_sheet", action="create_drawing",
                     views=["Front", "Top", "Right", "Isometric"])
        sc = r.get("structuredContent") or {}
        print("  ", json.dumps(sc, ensure_ascii=False)[:260])
        assert sc.get("total_views", 0) >= 4, "W-A-R: 视图未全部生成"

        print("[3/4] 布局 + 尺寸标注（吸附验证）...")
        # 把主视图挪到已知坐标, 便于吸附
        mcp.call("manage_drawing_view", action="move", view_index=0,
                 x=mm(150), y=mm(200))
        # 圆柱 Φ50×100: 视图中心(150,200) → 高度方向两点(上下轮廓线)
        d1 = mcp.call("add_dimension_annotation", type="dimension",
                      x1=mm(150), y1=mm(150), x2=mm(150), y2=mm(250))
        s1 = d1.get("structuredContent") or {}
        print("  高度尺寸:", json.dumps(s1, ensure_ascii=False)[:220])
        assert s1.get("status") == "created", "W-A-R: 尺寸未挂上"
        mcp.call("add_annotation", type="text_box", x=mm(60), y=mm(60),
                 text="Solid Edge MCP 自动生成", height=mm(5))
        dims = mcp.call("query_sheet", type="dimensions")
        print("  尺寸总数:", (dims.get("structuredContent") or {}).get("count"))

        print("[4/4] 保存并导出 PDF/DXF...")
        dft = os.path.abspath(os.path.join(out_dir, "part_draw.dft"))
        mcp.call("save_document", method="save", file_path=dft, overwrite=True)
        pdf = os.path.abspath(os.path.join(out_dir, "part_draw.pdf"))
        mcp.call("export_file", format="pdf", file_path=pdf, overwrite=True)
        dxf = os.path.abspath(os.path.join(out_dir, "part_draw.dxf"))
        mcp.call("export_file", format="dxf", file_path=dxf, overwrite=True)
        for p in (dft, pdf, dxf):
            assert os.path.exists(p) and os.path.getsize(p) > 0, f"输出缺失: {p}"
            print(f"  ✓ {p} ({os.path.getsize(p)} bytes)")
        print("\n✓ 工程图完成 —— 请目视 PDF 做 L5 验收")
    finally:
        mcp.close()


if __name__ == "__main__":
    print("=== Solid Edge MCP 示例 3: 工程图生成 ===\n")
    create_drawing_from_part("cylinder_part.par")
