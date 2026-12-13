from extractor import extract_product_label


def test_extractor_returns_expected_product_label_fields():
    fake_ocr = [
        {"bbox": [[0, 0], [100, 0], [100, 20], [0, 20]], "text": "LAY'S", "confidence": 0.95},
        {"bbox": [[0, 30], [200, 30], [200, 50], [0, 50]], "text": "Classic Salted Chips", "confidence": 0.94},
        {"bbox": [[0, 60], [150, 60], [150, 80], [0, 80]], "text": "MRP Rs 50", "confidence": 0.95},
        {"bbox": [[0, 90], [180, 90], [180, 110], [0, 110]], "text": "Net Quantity 100 g", "confidence": 0.92},
    ]

    product = extract_product_label(fake_ocr)["product_label"]
    required_fields = {
        "food_name", "common_or_generic_name", "brand_name", "net_quantity",
        "maximum_retail_price", "ingredients", "nutrition_information",
        "veg_nonveg_declaration", "manufacturer", "packer", "importer",
        "brand_owner", "fssai_license_number", "batch_lot_code",
        "date_marking", "consumer_contact", "country_of_origin",
        "instructions_for_use", "allergen_declaration", "food_additives",
    }

    assert required_fields.issubset(product)
