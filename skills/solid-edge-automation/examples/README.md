# Verified Examples — 全部真机跑通的 MCP 流水线

来源：2026-12-11 Solid Edge 2025 + SolidEdge-MCP 实测；2026-12-16 起环境已切换为
西门子 Solid Edge 2026（226.00.11.04），流水线核心结论经抽验仍成立，路径类结论见
`../references/mcp-field-quirks.md` 头部说明。
四个示例**全部实际执行成功**并产出文件（非纸面代码），实测中踩到的坑已回写进
`../references/mcp-field-quirks.md` 与 SKILL.md。

## 文件

| 脚本 | 验证内容 | 实测产出 |
|------|----------|----------|
| `_mcp_client.py` | 公共 MCP stdio 客户端（initialize + tools/call + isError 熔断）+ `mm()` 换算 | — |
| `01_basic_part.py` | 草图→拉伸→切除→圆角→材料→W-A-R 断言→存盘/导出 | Φ50×100 圆柱 .par + .stp，bbox 0.05/0.05/0.1 精确命中 |
| `02_assembly.py` | 装配插入→ground→BOM→bbox 校验 | 2 组件 .asm，BOM 计数正确 |
| `03_drawing.py` | `manage_sheet(create_drawing)` 出图路线→尺寸吸附→PDF/DXF | 四视图 + 尺寸 attached_to 命中，PDF/DXF 落盘 |
| `04_sheet_metal.py` | synchronous + `tab` 基体 + `create_flange(sync)` + 展开 | 钣金件 + flat_dxf 32KB |

## 运行

```bash
# 前提: Solid Edge 在跑或允许拉起; MCP exe 路径可用环境变量覆盖
set SOLIEDGE_MCP_EXE=C:\Users\yuqia\cow\SolidEdge-MCP\.venv\Scripts\solidedge-mcp.exe
python 01_basic_part.py
```

## 五个最容易踩的坑（详见 quirks 手册）

1. 保存/导出忘 `overwrite=True` → 模态框阻塞整个会话
2. 钣金直接 `flange` 基体 → SE2026 E_FAIL；必须 `tab` + 建基体前切 synchronous
3. 直接开 .dft 出视图 → "No model link found"；必须零件活动 + `create_drawing`
4. `export_file(format='image')` 对 Draft → "Cannot access view object"；工程图验收导 PDF
5. 干涉检查 `query_component(interference)` 不可达 → bbox 粗判 + 目视，别谎称已检查
