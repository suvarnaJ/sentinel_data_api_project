from app.features import apply_reason_codes

def enrich_with_rules(features, rules_path=None):
    return apply_reason_codes(features, rules_path)
