import json


class ManifestError(ValueError):
    pass


def _first_value_wins(pairs):
    """Validation parser: retain the first occurrence of each key."""
    result = {}
    for key, value in pairs:
        if key not in result:
            result[key] = value
    return result


def preview_manifest(raw):
    if len(raw) > 8000:
        raise ManifestError("Manifest is too large.")

    try:
        validated = json.loads(raw, object_pairs_hook=_first_value_wins)
        processed = json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        raise ManifestError("Invalid JSON manifest.")

    if not isinstance(validated, dict) or not isinstance(processed, dict):
        raise ManifestError("Manifest must be a JSON object.")

    if validated.get("classification") != "public":
        raise ManifestError("Only public evidence can be previewed.")

    if not isinstance(validated.get("case_ref"), str):
        raise ManifestError("Missing case reference.")

    if validated.get("purpose") != "routine-review":
        raise ManifestError("Unsupported review purpose.")

    result = {
        "status": "Preview accepted",
        "message": "Manifest passed validation. No additional workflow metadata found."
    }

    # Deliberate parser differential for this local CTF challenge.
    if (
        processed.get("classification") == "restricted"
        and processed.get("case_ref") == "CF-1042"
    ):
        result["message"] = (
            "Processing metadata: approval_queue=CF-1042; "
            "workflow=review-token; scope=case-review"
        )

    return result
