import json
from pathlib import Path
from src.workers.screenshot_worker import process_one, load_planner, save_processed, mark_processed, PLANNER_PATH, PROCESSED_PATH


def test_process_one_and_mark(tmp_path, monkeypatch):
    planner = tmp_path / 'planner.json'
    processed = tmp_path / 'processed.json'

    # create a fake planner with one entry
    entry = {'timestamp': 't', 'source': 'test', 'payload_summary': {'liquidity_sweep': True, 'text': 'test'}}
    planner.write_text(json.dumps([entry]), encoding='utf-8')

    monkeypatch.setattr('src.workers.screenshot_worker.PLANNER_PATH', planner)
    monkeypatch.setattr('src.workers.screenshot_worker.PROCESSED_PATH', processed)

    # Provide a fake capture and sender
    def fake_capture(_driver, url, out):
        p = Path(out)
        p.write_text('fakeimage', encoding='utf-8')
        return str(p)

    def fake_annotate(img, out, annotations):
        p = Path(out)
        p.write_text('annot', encoding='utf-8')
        return str(p)

    def fake_send(payload):
        return {'sent': True, 'payload': payload}

    res = process_one({'source': 'test', 'chart_url': 'http://x', 'annotations': []}, capture_fn=fake_capture, annotate_fn=fake_annotate, senders={'discord': fake_send, 'email': fake_send, 'sms': fake_send})
    assert 'annotated_path' in res
    assert res['discord']['sent'] is True

    # Now test load/save/mark flow
    planner_data = load_planner(planner)
    assert len(planner_data) == 1

    save_processed({'planner_index': 0, 'result': res}, processed)
    arr = json.loads(processed.read_text(encoding='utf-8'))
    assert len(arr) == 1

    # mark processed should remove the planner entry
    mark_processed(planner_path=planner, processed_indices=[0])
    assert planner.read_text(encoding='utf-8') == '[]'
