from cimos_control.atomic_key_ledger import AtomicKeyLedger


def test_claim_is_atomic_and_idempotent(tmp_path):
    ledger = AtomicKeyLedger(tmp_path / "keys")
    assert ledger.claim("CONTENT-1") is True
    assert ledger.claim("CONTENT-1") is False
    assert ledger.claim("CONTENT-2") is True
    assert ledger.exists("CONTENT-1") is True
    assert ledger.exists("missing") is False


def test_invalid_key_fails_closed(tmp_path):
    ledger = AtomicKeyLedger(tmp_path / "keys")
    for value in ("", "   ", "../escape", "a/b"):
        try:
            ledger.claim(value)
        except ValueError:
            pass
        else:
            raise AssertionError(f"expected invalid key rejection for {value!r}")
