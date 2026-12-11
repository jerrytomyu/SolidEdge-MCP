"""
Solid Edge MCP 共享客户端（示例脚本公用）

最小 MCP stdio 客户端: JSON-RPC 2.0 over stdio → tools/call。
对应 server: SolidEdge-MCP (.venv/Scripts/solidedge-mcp.exe, 119 工具)

铁律1: 一切从 manage_connection(connect, start_if_needed=True) 开始;
       保存/导出覆盖已有文件必须 overwrite=True, 否则 Solid Edge 弹模态框
       阻塞服务器后续所有调用。
铁律3: 工具返回 isError 直接抛异常熔断, 严禁静默捕获。
"""

import json
import os
import subprocess

DEFAULT_EXE = os.environ.get(
    "SOLIEDGE_MCP_EXE",
    r"C:\Users\yuqia\cow\SolidEdge-MCP\.venv\Scripts\solidedge-mcp.exe",
)


def mm(v):
    """⛔ 约定: Solid Edge 参数一律米制, mm → m"""
    return v / 1000.0


class SolidEdgeMCP:
    def __init__(self, exe=DEFAULT_EXE):
        self.proc = subprocess.Popen(
            [exe], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, cwd=os.path.dirname(exe),
        )
        self._id = 0

    def _send(self, msg):
        self.proc.stdin.write((json.dumps(msg) + "\n").encode())
        self.proc.stdin.flush()

    def _recv(self):
        while True:
            line = self.proc.stdout.readline().decode("utf-8", "replace").strip()
            if not line:
                raise RuntimeError("MCP server 无响应")
            try:
                return json.loads(line)
            except json.JSONDecodeError:
                continue

    def start(self):
        """initialize + 铁律1 连接 Solid Edge"""
        self._send({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                    "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                               "clientInfo": {"name": "se-example", "version": "1"}}})
        self._recv()
        self._send({"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}})
        return self.call("manage_connection", action="connect", start_if_needed=True)

    def call(self, tool, **args):
        self._id += 1
        self._send({"jsonrpc": "2.0", "id": self._id, "method": "tools/call",
                    "params": {"name": tool, "arguments": args}})
        r = self._recv()
        if "error" in r:
            raise RuntimeError(f"[{tool}] MCP error: {r['error']}")
        res = r.get("result", {})
        if res.get("isError"):
            txt = ""
            for c in res.get("content", []):
                txt += c.get("text", "")
            raise RuntimeError(f"[{tool}] 工具返回错误: {txt}")
        return res

    def close(self, quit_app=False):
        if quit_app:
            try:
                self.call("manage_connection", action="quit")
            except Exception:
                pass
        self.proc.kill()
