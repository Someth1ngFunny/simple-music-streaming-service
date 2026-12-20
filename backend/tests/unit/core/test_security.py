from app.core.security import (
    DUMMY_PASSWORD_HASH,
    hash_password,
    password_needs_rehash,
    verify_password,
)


async def test_hash_is_argon2id_and_not_the_password():
    password_hash = await hash_password("password1")

    assert password_hash.startswith("$argon2id$")
    assert "password1" not in password_hash


async def test_same_password_gets_different_hashes():
    assert await hash_password("password1") != await hash_password("password1")


async def test_verify_accepts_right_and_rejects_wrong_password():
    password_hash = await hash_password("password1")

    assert await verify_password(password_hash, "password1") is True
    assert await verify_password(password_hash, "password2") is False


async def test_dummy_hash_never_matches_user_input():
    assert await verify_password(DUMMY_PASSWORD_HASH, "password1") is False


async def test_fresh_hash_needs_no_rehash():
    assert password_needs_rehash(await hash_password("password1")) is False
