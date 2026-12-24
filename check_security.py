import jwt

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)


# 1. Test Password Hashing

print("\n===== PASSWORD HASHING =====")

password = "Ali@2026"
hashed_password = hash_password(password)

print("Original password:", password)
print("Hashed password:", hashed_password)

assert password != hashed_password


# 2. Test Password Verification

print("\n===== PASSWORD VERIFICATION =====")

correct = verify_password("Ali@2026", hashed_password)
incorrect = verify_password("wrong_password", hashed_password)

print("Correct password:", correct)
print("Incorrect password:", incorrect)

assert correct is True
assert incorrect is False


# 3. Test JWT Creation

print("\n===== JWT CREATION =====")

token = create_access_token(
    utilisateur_id=1,
    role="GESTIONNAIRE"
)

print("Access Token:", token)


# 4. Test JWT Decoding

print("\n===== JWT DECODING =====")

payload = decode_access_token(token)

print("Payload:", payload)
print("User ID:", payload["sub"])
print("Role:", payload["role"])
print("Created at:", payload["iat"])
print("Expires at:", payload["exp"])

assert payload["sub"] == "1"
assert payload["role"] == "GESTIONNAIRE"
assert payload["exp"] - payload["iat"] == 3600


# 5. Test Invalid Token

print("\n===== INVALID TOKEN =====")

try:
    decode_access_token("invalid_token")

except jwt.InvalidTokenError:
    print("Invalid token rejected successfully")

else:
    raise AssertionError("Invalid token accepted!")


print("\n===== ALL TESTS PASSED =====")