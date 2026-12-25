"""Optional integration test (requires playwright and a Chromium executable).
Run from project root. Uses only a virtual example and the offline harness.
"""
import os, subprocess, sys, time, urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
proc=subprocess.Popen([sys.executable,str(root/"server.py"),"--port","18765"],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
try:
    for _ in range(60):
        try:
            urllib.request.urlopen("http://127.0.0.1:18765/api/config",timeout=.5).close();break
        except OSError:time.sleep(.1)
    with sync_playwright() as p:
        options={"headless":True,"args":["--no-sandbox"]}
        if os.getenv("CHROMIUM_PATH"):options["executable_path"]=os.environ["CHROMIUM_PATH"]
        browser=p.chromium.launch(**options)
        page=browser.new_page(viewport={"width":1440,"height":1050})
        errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto("http://127.0.0.1:18765/");page.locator("#learning-style").select_option("quick")
        page.locator("#sample").click();page.locator("#run").click()
        page.wait_for_selector("#result:not(.hidden)")
        assert "离线演示" in page.locator("#result-label").inner_text()
        assert "模型调用尝试 0 次" in page.locator("#stats").inner_text()
        assert page.locator("#trace-list .trace-item").count()>=4
        page.screenshot(path=str(root/"docs/demo-desktop.png"),full_page=True)
        page.locator('[data-mode="topic"]').click();page.locator("#sample").click();page.locator("#run").click()
        page.wait_for_selector("#result:not(.hidden)")
        assert "先前摘要 1 轮" in page.locator("#stats").inner_text()
        page.locator("#material").fill("帮我代写完整论文");page.locator("#run").click()
        page.wait_for_selector("#result:not(.hidden)")
        assert "已拦截" in page.locator("#result-label").inner_text()
        page.locator("#reset").click();page.wait_for_selector("#empty:not(.hidden)")
        assert page.locator("#material").input_value()==""
        mobile=browser.new_page(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
        mobile.goto("http://127.0.0.1:18765/");mobile.locator("#learning-style").select_option("quick");mobile.locator('[data-mode="feedback"]').click()
        mobile.locator("#sample").click();mobile.locator("#run").click();mobile.wait_for_selector("#result:not(.hidden)")
        assert mobile.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
        mobile.screenshot(path=str(root/"docs/demo-mobile.png"),full_page=True)
        assert not errors, errors
        browser.close()
        print("PASS: desktop demo, tool trace, memory, integrity block, reset and mobile layout.")
finally:
    proc.terminate();proc.wait(timeout=10)
