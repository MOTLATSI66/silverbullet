# Original Selenium-based capture test (archived). You can restore or reference this file if needed.
import time
from pathlib import Path
from src.capture.screenshot import capture_chart_screenshot


def test_capture_with_selenium_original(tmp_path):
    # Create a simple HTML chart placeholder
    html = tmp_path / 'chart.html'
    html.write_text('<html><body><div style="width:800px;height:400px;background:#222;color:#fff;display:flex;align-items:center;justify-content:center;font-size:48px">TEST CHART</div></body></html>', encoding='utf-8')
    url = f'file://{html}'

    # Start headless Chrome via webdriver-manager
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.chrome.options import Options
    from webdriver_manager.chrome import ChromeDriverManager

    options = Options()
    options.add_argument('--headless=new')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)

    out = tmp_path / 'out.png'
    try:
        res = capture_chart_screenshot(driver, url, str(out), width=800, height=400, delay=0.5)
        assert Path(res).exists()
    finally:
        driver.quit()
