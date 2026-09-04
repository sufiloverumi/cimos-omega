import pytest

from cimos_control.asset_provenance import AssetProvenanceError, validate_asset_provenance


def test_owned_generated_licensed_public_domain_and_permission_are_allowed():
    for basis in ("OWNED","GENERATED","LICENSED","PUBLIC_DOMAIN","PERMISSION"):
        item=validate_asset_provenance({"asset_id":"a1","rights_basis":basis,"source":"internal" if basis in {"OWNED","GENERATED"} else "https://example.com/license","commercial_use":True})
        assert item.rights_basis==basis


def test_unknown_rights_fail_closed():
    with pytest.raises(AssetProvenanceError, match="rights basis"):
        validate_asset_provenance({"asset_id":"a1","rights_basis":"UNKNOWN","source":"web","commercial_use":True})


def test_noncommercial_asset_is_blocked():
    with pytest.raises(AssetProvenanceError, match="commercial use"):
        validate_asset_provenance({"asset_id":"a1","rights_basis":"LICENSED","source":"https://example.com","commercial_use":False})


def test_unlicensed_brand_or_fictional_character_is_blocked():
    with pytest.raises(AssetProvenanceError, match="brand"):
        validate_asset_provenance({"asset_id":"a1","rights_basis":"GENERATED","source":"internal","commercial_use":True,"unlicensed_brand_asset":True})
    with pytest.raises(AssetProvenanceError, match="fictional character"):
        validate_asset_provenance({"asset_id":"a2","rights_basis":"GENERATED","source":"internal","commercial_use":True,"recognizable_fictional_character_ip":True})
