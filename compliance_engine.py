import json
import os


def load_rules():
    """Load configured compliance rules from the repository's legal_data folder."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    rules_path = os.path.join(base_dir, "legal_data", "compliance_rules.json")
    try:
        with open(rules_path, "r", encoding="utf-8") as file:
            data = json.load(file)
        rules = data.get("rules", [])
        return rules if isinstance(rules, list) else []
    except (OSError, json.JSONDecodeError) as error:
        print(f"Warning: Could not load compliance_rules.json: {error}")
        return []


# Backwards-compatible name used by an older pipeline script.
load_compliance_rules = load_rules


def _has_detected_value(value):
    """Check strings and nested dictionaries for an actual extracted value."""
    if value is None:
        return False
    if isinstance(value, dict):
        return any(_has_detected_value(item) for item in value.values())
    if isinstance(value, (list, tuple)):
        return any(_has_detected_value(item) for item in value)
    if isinstance(value, str):
        return value.strip().lower() not in ("", "not detected", "none", "null")
    return True


def _get_rule_value(label, field_name):
    """Resolve rule-dataset field names to the extractor's real output schema."""
    aliases = {
        "consumer_complaint_contact": "consumer_contact",
        "importer_details": "importer",
    }

    if field_name == "quantity_unit":
        quantity = label.get("net_quantity", {})
        return quantity.get("unit") if isinstance(quantity, dict) else None

    if field_name == "manufacturer_packer_importer":
        return {
            "manufacturer": label.get("manufacturer"),
            "packer": label.get("packer"),
            "importer": label.get("importer"),
        }

    return label.get(aliases.get(field_name, field_name))


def _assess_rule(rule, label):
    rule_id = rule.get("id", "UNKNOWN_RULE")
    field_name = rule.get("field")
    requirement = rule.get("requirement", rule_id)
    legal_reference = rule.get("legal_reference", "Legal Metrology / FSSAI")

    # Language detection and conditional legal applicability are not reliably
    # established by the current OCR/extraction pipeline.
    if field_name == "declaration_language":
        return {
            "rule_id": rule_id,
            "title": requirement,
            "status": "NEEDS_REVIEW",
            "reason": "The current OCR pipeline does not verify the legally required declaration language.",
            "legal_reference": legal_reference,
        }

    value = _get_rule_value(label, field_name) if field_name else None

    if value == "Needs visual verification":
        status = "NEEDS_REVIEW"
        reason = "A possible graphic declaration was identified; verify it visually."
    elif not _has_detected_value(value):
        status = "NEEDS_REVIEW"
        reason = (
            "The declaration was not detected by OCR. Its absence from the OCR "
            "output alone is not proof that it is missing from the package."
        )
    else:
        check_type = rule.get("check_type", "presence")
        automation_level = rule.get("automation_level", "LOW")
        if check_type == "presence" and automation_level == "HIGH":
            status = "COMPLIANT"
            reason = "The required declaration was detected. This is a presence check, not a complete legal verification."
        else:
            status = "NEEDS_REVIEW"
            reason = (
                "Relevant text was detected, but the current prototype cannot "
                "fully verify its format, completeness, or legal applicability."
            )

    return {
        "rule_id": rule_id,
        "title": requirement,
        "status": status,
        "reason": reason,
        "legal_reference": legal_reference,
    }


def evaluate_compliance(structured_data, rules_data=None):
    """
    Evaluate the extracted product label against the configured rule dataset.

    OCR non-detection is reported as NEEDS_REVIEW rather than automatically
    treated as a legal violation. Presence-only checks may be marked COMPLIANT
    when a high-automation rule's declaration is detected.
    """
    label = structured_data.get("product_label", {})
    if not isinstance(label, dict):
        label = {}

    rules = load_rules() if rules_data is None else rules_data
    if isinstance(rules, dict):
        rules = rules.get("rules", [])
    if not isinstance(rules, list):
        rules = []

    assessments = []
    seen_ids = set()
    for rule in rules:
        if not isinstance(rule, dict):
            continue
        rule_id = rule.get("id")
        if not rule_id or rule_id in seen_ids:
            continue
        seen_ids.add(rule_id)
        assessments.append(_assess_rule(rule, label))

    counts = {
        "compliant": sum(item["status"] == "COMPLIANT" for item in assessments),
        "needs_review": sum(item["status"] == "NEEDS_REVIEW" for item in assessments),
        "potential_violations": sum(item["status"] == "POTENTIAL_VIOLATION" for item in assessments),
        "not_applicable": sum(item["status"] == "NOT_APPLICABLE" for item in assessments),
    }

    if counts["potential_violations"]:
        overall_status = "POTENTIAL_VIOLATION"
    elif counts["needs_review"]:
        overall_status = "NEEDS_REVIEW"
    else:
        overall_status = "COMPLIANT"

    return {
        "overall_status": overall_status,
        "total_rules_checked": len(assessments),
        "summary": counts,
        "assessments": assessments,
    }
