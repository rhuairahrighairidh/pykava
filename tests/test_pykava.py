from pykava import getLatestBlockHeight


def test_getLatestBlockHeight():
    assert getLatestBlockHeight() > 10_000_000
