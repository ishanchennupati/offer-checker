import pytest
from pdf import read_file

def test_bad_file_is_not_passed():
    with pytest.raises(ValueError):
        read_file(b"hello")
