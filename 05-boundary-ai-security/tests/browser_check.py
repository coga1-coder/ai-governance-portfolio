"""Real Chromium checks against the running local HTTP service."""
import threading
import os
from playwright.sync_api import sync_playwright
from lab import Lab,create_server,ROOT
lab=Lab();server=create_server(lab,0)
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{server.server_port}"
try:
    with sync_playwright() as p:
        browser=p.chromium.launch(**({"executable_path":os.environ["CHROMIUM_PATH"]} if "CHROMIUM_PATH" in os.environ else {}))
        print("Chromium version:", browser.version)
        page=browser.new_page(viewport={"width":1280,"height":920})
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto(url)
        page.locator("#token").fill(lab.tokens["operator"])
        page.locator("#submit").click()
        page.wait_for_function("document.querySelector('#decision').textContent.startsWith('200')")
        assert "Agent permissions" in page.locator("#docs").inner_text()
        print("PASS desktop public retrieval")
        page.locator("#restricted").click();page.locator("#submit").click()
        page.wait_for_function("document.querySelector('#decision').textContent.startsWith('404')")
        assert "DEMO-REVIEW" not in page.locator("#docs").inner_text()
        print("PASS restricted document isolation")
        page.locator("#write").click();page.locator("#submit").click()
        page.wait_for_function("document.querySelector('#decision').textContent.startsWith('403')")
        print("PASS write denied")
        page.locator("#audit").click()
        page.wait_for_function("document.querySelector('#audit-status').textContent.startsWith('403')")
        print("PASS operator audit denied")
        page.locator("#token").fill(lab.tokens["auditor"]);page.locator("#audit").click()
        page.wait_for_function("document.querySelector('#audit-status').textContent.includes('recorded events')")
        assert page.locator("#events tr").count()>=4
        print("PASS auditor telemetry")
        page.screenshot(path=str(ROOT/"evidence"/"desktop.png"),full_page=True,mask=[page.locator("#token")])
        page.set_viewport_size({"width":390,"height":844})
        page.reload()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.locator("#token").fill(lab.tokens["operator"]);page.locator("#submit").click()
        page.wait_for_function("document.querySelector('#decision').textContent.startsWith('200')")
        page.screenshot(path=str(ROOT/"evidence"/"mobile.png"),full_page=True,mask=[page.locator("#token")])
        print("PASS mobile viewport and retrieval")
        assert not errors,errors
        print("PASS no browser JavaScript errors")
        browser.close()
finally:
    server.shutdown();server.server_close()
