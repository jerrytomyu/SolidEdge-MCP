"""
Solid Edge MCP 自动化示例 1: 基础零件建模
创建直径50mm、高100mm的圆柱体零件，保存 .par 并导出 .stp

对应 solidworks-automation/examples/01_basic_part.py:
  win32com 直连(SldWorks.Application) → SolidEdge-MCP 工具调用
  FeatureExtrusion2(23参数)          → create_extrude(method='finite', distance=0.1)
  GetFeatureCount 断言               → query_body(spatial_context / user_physical_properties)

铁律: 单位米、角度度；覆盖保存必须 overwrite=True；isError 抛异常熔断。
"""

import json
import os

from _mcp_client import SolidEdgeMCP, mm


def create_cylinder(out_dir="."):
    mcp = SolidEdgeMCP()
    try:
        # === 铁律1: 单例连接 ===
        print("[1/6] 连接 Solid Edge...")
        mcp.start()
        env = mcp.call("app_config", property="get_environment")
        print("  ✓ 已连接:", json.dumps(env, ensure_ascii=False)[:120])

        # === 新建零件文档（自动成为活动文档） ===
        print("[2/6] 新建零件文档...")
        mcp.call("create_document", type="part")

        # === W-A-R: 修改前指纹 ===
        before = mcp.call("query_body", property="spatial_context")
        print("  before:", json.dumps(before, ensure_ascii=False)[:200])

        # === 草图: Top/XY 平面 R25 圆 ===
        print("[3/6] Top 平面草图: 圆 R=25mm...")
        mcp.call("manage_sketch", action="create", plane="Top")
        mcp.call("draw", shape="circle", center_x=0.0, center_y=0.0, radius=mm(25))
        closed = mcp.call("manage_sketch", action="close", closed=True)
        print("  闭合校验:", json.dumps(closed, ensure_ascii=False)[:200])
        # validation_code=0 表示干净闭合（非0时先修草图再继续）

        # === 拉伸 100mm ===
        print("[4/6] 拉伸 100mm...")
        mcp.call("create_extrude", method="finite", distance=mm(100))
        mcp.call("recompute", scope="model")

        # === Assert: 实体几何 + 物理属性断言（L3/L4） ===
        print("[5/6] W-A-R 断言...")
        after = mcp.call("query_body", property="spatial_context")
        props = mcp.call("query_body", property="user_physical_properties")
        blob = json.dumps(after, ensure_ascii=False) + json.dumps(props, ensure_ascii=False)
        print("  after:", blob[:300])
        assert "0.1" in blob or "100" in blob, \
            f"W-A-R 断言失败: 结果中未见 0.1m 高度: {blob[:200]}"

        # === 保存 + 导出（overwrite=True 防模态框） ===
        print("[6/6] 保存与导出...")
        par = os.path.abspath(os.path.join(out_dir, "cylinder_part.par"))
        mcp.call("save_document", method="save", file_path=par, overwrite=True)
        step = os.path.abspath(os.path.join(out_dir, "cylinder_part.stp"))
        mcp.call("export_file", format="step", file_path=step, overwrite=True)
        for p in (par, step):
            assert os.path.exists(p) and os.path.getsize(p) > 0, f"输出文件缺失: {p}"
            print(f"  ✓ {p} ({os.path.getsize(p)} bytes)")

        print("\n✓ 圆柱体零件完成（Φ50 × 100mm）")
    finally:
        mcp.close()


if __name__ == "__main__":
    print("=== Solid Edge MCP 示例 1: 基础零件建模 ===\n")
    create_cylinder()
