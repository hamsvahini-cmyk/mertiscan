from compliance_engine import evaluate_compliance


def test_compliance_evaluates_configured_rules_once():
    rules = [
        {
            "id": "RULE_NAME",
            "field": "food_name",
            "requirement": "Food name should be declared.",
            "legal_reference": "Test reference",
            "check_type": "presence",
            "automation_level": "HIGH",
            "failure_status": "POTENTIAL_VIOLATION",
        },
        {
            "id": "RULE_QUANTITY_UNIT",
            "field": "quantity_unit",
            "requirement": "Quantity unit should be declared.",
            "check_type": "format",
            "automation_level": "HIGH",
            "failure_status": "POTENTIAL_VIOLATION",
        },
    ]
    data = {
        "product_label": {
            "food_name": "Potato Chips",
            "net_quantity": {"value": "50", "unit": "g"},
        }
    }

    report = evaluate_compliance(data, rules)

    assert report["total_rules_checked"] == 2
    assert len({item["rule_id"] for item in report["assessments"]}) == 2
    assert report["assessments"][0]["status"] == "COMPLIANT"
    assert report["assessments"][1]["status"] == "NEEDS_REVIEW"
    assert report["summary"]["compliant"] == 1


def test_missing_ocr_field_is_review_not_automatic_violation():
    rules = [{
        "id": "RULE_MRP",
        "field": "maximum_retail_price",
        "requirement": "MRP should be declared.",
        "failure_status": "POTENTIAL_VIOLATION",
        "check_type": "presence",
        "automation_level": "HIGH",
    }]
    report = evaluate_compliance({"product_label": {}}, rules)
    assert report["overall_status"] == "NEEDS_REVIEW"
    assert report["assessments"][0]["status"] == "NEEDS_REVIEW"


def test_extractor_field_aliases_are_resolved():
    rules = [
        {"id": "CONTACT", "field": "consumer_complaint_contact", "requirement": "Contact"},
        {"id": "IMPORTER", "field": "importer_details", "requirement": "Importer"},
        {"id": "ROLES", "field": "manufacturer_packer_importer", "requirement": "Roles"},
    ]
    data = {
        "product_label": {
            "consumer_contact": {"telephone": "9876543210", "email": "Not detected"},
            "importer": {"name": "Importer Co", "address": "India"},
            "manufacturer": {"name": "Maker Co"},
            "packer": {"name": "Packer Co"},
        }
    }
    report = evaluate_compliance(data, rules)
    assert len(report["assessments"]) == 3
    assert all(item["status"] == "NEEDS_REVIEW" for item in report["assessments"])
