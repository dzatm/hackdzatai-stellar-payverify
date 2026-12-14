import pytest
from payverify import make_request
def test_request_ok():
    r = make_request("GABC", "1.5", "memo-1")
    assert r["asset"] == "XLM" and r["network"] == "testnet"
def test_memo_too_long():
    with pytest.raises(ValueError):
        make_request("GABC", "1", "x" * 29)
