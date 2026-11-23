import pytest

from wydatki.bledy import BladAnalizatora, BladDanych, BladFormatu, BladKategoryzacji


@pytest.mark.parametrize("wyjatek", [BladFormatu, BladDanych, BladKategoryzacji])
def test_wyjatki_dziedzicza_po_bazowym(wyjatek):
    with pytest.raises(BladAnalizatora):
        raise wyjatek("test")