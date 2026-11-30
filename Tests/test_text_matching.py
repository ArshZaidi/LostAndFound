from backend.schemas.matching import ItemInput
from backend.services.text_matching import match_text


def test_identical_items_score_high():
    item = ItemInput(description="blue backpack with red zipper", category="bag", tags=["blue", "backpack"], location="library")
    res, score = match_text(item, item)
    assert score > 0.9
    assert res.candidates[0].confidence == "high"


def test_unrelated_items_score_low():
    lost = ItemInput(description="black umbrella", category="accessory", tags=["umbrella"])
    found = ItemInput(description="silver laptop", category="electronics", tags=["laptop"])
    res, score = match_text(lost, found)
    assert score < 0.3
    assert res.candidates[0].confidence == "low"


def test_reasons_are_present():
    a = ItemInput(description="red water bottle", category="bottle", tags=["red"])
    b = ItemInput(description="red metal bottle", category="bottle", tags=["red", "metal"])
    res, _ = match_text(a, b)
    assert res.candidates[0].reasons