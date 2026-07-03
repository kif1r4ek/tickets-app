"""Юнит-тесты хеширования паролей."""

from app.core.password import hash_password, verify_password


def test_hash_and_verify_roundtrip():
    encoded = hash_password("s3cret")
    assert verify_password("s3cret", encoded)
    assert not verify_password("wrong", encoded)


def test_hash_is_salted_and_differs_each_time():
    assert hash_password("same") != hash_password("same")


def test_encoded_format():
    encoded = hash_password("x")
    algorithm, iterations, salt_hex, hash_hex = encoded.split("$")
    assert algorithm == "pbkdf2_sha256"
    assert int(iterations) > 0
    assert salt_hex and hash_hex


def test_verify_rejects_malformed_hash():
    assert not verify_password("x", "garbage")
    assert not verify_password("x", "unknown$1$aa$bb")
