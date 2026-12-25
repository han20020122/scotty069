"""Exercise the real HTTP handler with an injected DeepSeek transport; no key/network."""
import json, re, sys, threading, urllib.request, urllib.error
from pathlib import Path
from http.server import ThreadingHTTPServer
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import server
from harness import Harness, DeepSeek, ProviderError

fixture=[{
    "choices":[{"finish_reason":"tool_calls","message":{"content":None,"tool_calls":[{
        "id":"fixture-call","type":"function","function":{"name":"rubric_check","arguments":"{}"}
    }]}}],"usage":{"prompt_tokens":12,"completion_tokens":3}
}]
def transport(payload):
    if fixture:return fixture.pop(0)
    raise ProviderError("模拟网络错误；未连接真实服务。")

original=server.APP
server.APP=Harness(DeepSeek(key="fixture-not-a-real-api-key",transport=transport))
httpd=ThreadingHTTPServer(("127.0.0.1",0),server.Handler)
thread=threading.Thread(target=httpd.serve_forever,daemon=True);thread.start()
base=f"http://127.0.0.1:{httpd.server_address[1]}"
try:
    req=urllib.request.Request(base+"/api/run",data=json.dumps({"mode":"rubric","text":"PRIVATE_MATERIAL_MARKER","engine":"deepseek"}).encode(),headers={"Content-Type":"application/json","Origin":base},method="POST")
    try:
        urllib.request.urlopen(req,timeout=5)
        raise AssertionError("Expected a 502")
    except urllib.error.HTTPError as e:
        assert e.code==502
        raw=e.read().decode()
        data=json.loads(raw)
    assert set(data)=={"error","trace","usage","session","provider"}
    assert data["provider"]=="deepseek" and re.fullmatch(r"[0-9a-f]{32}",data["session"])
    assert data["usage"]=={"requests":2,"prompt_tokens":12,"completion_tokens":3}
    assert any(t["stage"]=="模型请求" and t["status"]=="error" for t in data["trace"])
    assert all(isinstance(t["t_ms"],int) and t["t_ms"]>=0 for t in data["trace"])
    assert "PRIVATE_MATERIAL_MARKER" not in raw and "fixture-not-a-real-api-key" not in raw
    assert not server.APP.memory.get(data["session"])
    print("PASS: mocked provider failure reaches the actual HTTP 502 handler with trace, partial usage and session; no input/key leakage or memory write.")
finally:
    httpd.shutdown();httpd.server_close();thread.join(timeout=5);server.APP=original
