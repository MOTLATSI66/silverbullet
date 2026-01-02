import os
from src.capture.screenshot import create_sample_annotated_image, annotate_placeholder


def test_create_and_annotate(tmp_path):
    out = tmp_path / 'sample.png'
    # create sample annotated image
    annotated = create_sample_annotated_image(str(out))
    assert os.path.exists(annotated)
    # run annotate directly on the annotated image
    out2 = str(tmp_path / 'annot2.png')
    res = annotate_placeholder(annotated, out2, [{'type':'FVG','label':'Test','box':[10,10,100,60]}])
    assert os.path.exists(res)
