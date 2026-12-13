from extractor import extract_product_label


def test_extractor_handles_empty_ocr_results():
    result = extract_product_label([])
    assert "product_label" in result
    assert result["product_label"]["food_name"] == "Not detected"


def test_extractor_accepts_easyocr_style_results():
    results = [
        [[[0, 0], [100, 0], [100, 20], [0, 20]], "Potato Chips", 0.95],
        [[[0, 30], [100, 30], [100, 50], [0, 50]], "Net Quantity 50 g", 0.9],
    ]
    result = extract_product_label(results)
    assert "product_label" in result
    assert result["product_label"]["net_quantity"]["unit"] == "g"
