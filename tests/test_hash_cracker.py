import hashlib

from src.brute_force import generate_candidates, brute_force
from src.hash_cracker import check_password


def test_md5_check():
    target = hashlib.md5(b"123456").hexdigest()
    assert check_password("MD5", "123456", target)


def test_sha1_check():
    target = hashlib.sha1(b"123456").hexdigest()
    assert check_password("SHA1", "123456", target)


def test_generate_candidates():
    candidates = list(generate_candidates("01", 2))
    assert candidates == ["0", "1", "00", "01", "10", "11"]


def test_brute_force_finds_password():
    target = hashlib.md5(b"12").hexdigest()

    result = brute_force(
        algorithm="MD5",
        target_hash=target,
        alphabet="012",
        max_length=2,
        time_limit=5,
    )

    assert result["found"]
    assert result["password"] == "12"
    assert result["status"] == "found"


def test_brute_force_exhausts_space():
    target = hashlib.md5(b"not-in-space").hexdigest()

    result = brute_force(
        algorithm="MD5",
        target_hash=target,
        alphabet="01",
        max_length=2,
        time_limit=5,
    )

    assert not result["found"]
    assert result["status"] == "exhausted"
    assert result["attempts"] == 6
