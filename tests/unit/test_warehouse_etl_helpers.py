from src.load.warehouse_etl import clean_key, parse_br_date, sanitize_map_value


def test_clean_key_normalizes_accents_spaces_and_colons():
    assert clean_key("Razão Social:") == "razao_social"
    assert clean_key("  Nome   Completo ") == "nome_completo"


def test_parse_br_date_accepts_multiple_formats():
    assert str(parse_br_date("01/12/2025")) == "2025-12-01"
    assert str(parse_br_date("01/12/2025 10:11:12")) == "2025-12-01"
    assert str(parse_br_date("2025-12-01")) == "2025-12-01"
    assert parse_br_date("") is None
    assert parse_br_date(None) is None


def test_sanitize_map_value_handles_none_and_strips():
    assert sanitize_map_value(None) == ""
    assert sanitize_map_value("  x  ") == "x"
    assert sanitize_map_value(123) == "123"
