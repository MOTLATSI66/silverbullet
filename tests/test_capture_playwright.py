from pathlib import Path
from src.capture.screenshot import capture_chart_screenshot_playwright


def test_capture_with_playwright(tmp_path):
    html = tmp_path / 'chart.html'
    html.write_text('<html><body><div style="width:800px;height:400px;background:#222;color:#fff;display:flex;align-items:center;justify-content:center;font-size:48px">PLAYWRIGHT TEST</div></body></html>', encoding='utf-8')
    url = f'file://{html}'
    out = tmp_path / 'out_pw.png'
    res = capture_chart_screenshot_playwright(url, str(out), width=800, height=400, delay=0.2)
    assert Path(res).exists()
