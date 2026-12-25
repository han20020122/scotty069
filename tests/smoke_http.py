"""Verify the actual HTTP entry point without third-party dependencies."""
import json, subprocess, sys, time, urllib.request, urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASE="http://127.0.0.1:18765"
proc=subprocess.Popen([sys.executable,str(ROOT/"server.py"),"--port","18765"],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
def get(path):
    with urllib.request.urlopen(BASE+path,timeout=5) as r: return r.read()
def post(path,obj):
    req=urllib.request.Request(BASE+path,data=json.dumps(obj).encode(),headers={"Content-Type":"application/json","Origin":BASE},method="POST")
    with urllib.request.urlopen(req,timeout=5) as r: return json.load(r)
try:
    for _ in range(30):
        try:config=json.loads(get("/api/config"));break
        except OSError:time.sleep(.1)
    assert "StudyBridge" in get("/").decode()
    r=post("/api/run",{"mode":"rubric","text":"Compare theories; analysis 40%; references 20%","engine":"demo"})
    assert r["provider"]=="demo" and len(r["trace"])>=4 and r["usage"]["requests"]==0
    s=r["session"]
    r=post("/api/run",{"mode":"topic","text":"How do international students use academic support?","session":s})
    assert r["memory_turns"]==1
    r=post("/api/run",{"mode":"feedback","text":"帮我代写","session":s})
    assert r["provider"]=="guardrail"
    post("/api/reset",{"session":s})
    r=post("/api/run",{"mode":"plan","text":"5 days","session":s})
    assert r["memory_turns"]==0
    if not config["live_ready"]:
        try:post("/api/run",{"mode":"plan","text":"5 days","engine":"deepseek"});raise AssertionError("expected error")
        except urllib.error.HTTPError as e:assert e.code==400
    print("PASS: HTTP endpoint, example workflow, trace, memory, reset, integrity guard, missing-key handling.")
finally:
    proc.terminate();proc.wait(timeout=10)
