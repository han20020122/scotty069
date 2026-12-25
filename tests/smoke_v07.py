"""Real local desktop/mobile browser smoke for imports and guided coaching.
Requires Playwright and Chromium (set CHROMIUM_PATH for a system binary).
Only synthetic material; no DeepSeek/API spend.
"""
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from test_document_import import docx, para, minimal_pdf
BASE="http://127.0.0.1:18767"
proc=subprocess.Popen([sys.executable,str(ROOT/"server.py"),"--port","18767"],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
try:
    for _ in range(60):
        try:
            urllib.request.urlopen(BASE+"/api/config",timeout=.4).close();break
        except OSError:time.sleep(.1)
    else: raise AssertionError("Server not ready")
    with sync_playwright() as pw:
        launch={"headless":True,"args":["--no-sandbox"]}
        if os.getenv("CHROMIUM_PATH"): launch["executable_path"]=os.environ["CHROMIUM_PATH"]
        browser=pw.chromium.launch(**launch)
        page=browser.new_page(viewport={"width":1440,"height":1080})
        errors=[];paths=[]
        page.on("pageerror",lambda e: errors.append(str(e)))
        page.on("request",lambda r: paths.append(r.url))
        page.goto(BASE+"/")
        assert page.locator("#learning-style").input_value()=="guided"
        page.locator("#document-file").set_input_files({"name":"rubric.docx","mimeType":"application/vnd.openxmlformats-officedocument.wordprocessingml.document","buffer":docx(para("Synthetic rubric: 比较学习理论，批判性分析 40%"))})
        page.wait_for_selector("#import-preview:not(.hidden)")
        assert "比较学习理论" in page.locator("#preview-text").input_value()
        assert page.locator("#material").input_value()==""
        assert not any("/api/run" in x or "/api/guide" in x for x in paths)
        page.locator("#use-preview").click()
        assert "比较学习理论" in page.locator("#material").input_value()
        page.locator("#run").click()
        page.wait_for_selector("#guide-panel:not(.hidden)")
        assert "第 1 /" in page.locator("#guide-progress").inner_text()
        assert page.locator("#guide-next").is_disabled()
        first_title=page.locator("#guide-title").inner_text()
        page.locator("#guide-hint").click();page.wait_for_selector("#guide-hint-text:not(.hidden)")
        assert "第 1 /" in page.locator("#guide-progress").inner_text()
        page.locator("#guide-answer").fill("我会比较两种学习动机理论，并依据评分要求寻找支持论点的真实研究证据。")
        page.locator("#guide-submit").click();page.wait_for_selector("#guide-feedback-box:not(.hidden)")
        assert page.locator("#guide-next").is_enabled()
        page.locator("#guide-next").click()
        page.wait_for_function("document.querySelector('#guide-progress').textContent.includes('第 2 /')")
        assert page.locator("#guide-title").inner_text()!=first_title
        assert page.locator("#guide-next").is_disabled()
        page.locator("#guide-back").click()
        page.wait_for_function("document.querySelector('#guide-progress').textContent.includes('第 1 /')")
        assert "比较两种学习动机理论" in page.locator("#guide-answer").input_value()
        page.locator("#reset").click();page.wait_for_selector("#empty:not(.hidden)")
        assert page.locator("#material").input_value()==""
        # Text PDF preview and scan warning; no actual learner materials.
        page.locator("#document-file").set_input_files({"name":"sample.pdf","mimeType":"application/pdf","buffer":minimal_pdf(b"BT /F1 12 Tf (Synthetic PDF rubric) Tj ET")})
        page.wait_for_selector("#import-preview:not(.hidden)")
        assert "Synthetic PDF rubric" in page.locator("#preview-text").input_value()
        page.locator("#cancel-preview").click()
        page.locator("#document-file").set_input_files({"name":"scan.pdf","mimeType":"application/pdf","buffer":minimal_pdf(b"q Q")})
        page.wait_for_selector("#import-error:not(.hidden)")
        assert "OCR" in page.locator("#import-error").inner_text()
        # A long preview cannot silently overwrite or truncate existing materials.
        page.locator("#document-file").set_input_files({"name":"long.docx","mimeType":"application/vnd.openxmlformats-officedocument.wordprocessingml.document","buffer":docx(para("a"*7000))})
        page.wait_for_selector("#import-preview:not(.hidden)")
        page.locator("#use-preview").click();page.wait_for_selector("#import-error:not(.hidden)")
        assert page.locator("#material").input_value()==""
        page.locator("#preview-text").evaluate("(e)=>e.setSelectionRange(100,300)")
        page.locator("#use-preview").click();assert len(page.locator("#material").input_value())==200
        # Guided mode remains usable on a small viewport with no page overflow.
        for width in (390,320):
            m=browser.new_page(viewport={"width":width,"height":844},is_mobile=True,has_touch=True)
            m.on("pageerror",lambda e: errors.append(str(e)))
            m.goto(BASE+"/");m.locator('[data-mode="plan"]').click();m.locator("#sample").click();m.locator("#run").click()
            m.wait_for_selector("#guide-panel:not(.hidden)")
            assert m.evaluate("document.documentElement.scrollWidth<=window.innerWidth"),width
            assert m.locator("#guide-title").is_visible()
            m.close()
        assert not errors,errors
        browser.close()
        print("PASS: actual local browser DOCX/PDF preview, scanned-PDF warning, long selection, guide hint/answer/next/back/reset, mobile 390/320 widths; synthetic data, zero live API calls.")
finally:
    proc.terminate();proc.wait(timeout=10)
