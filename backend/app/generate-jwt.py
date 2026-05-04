from jose import jwt

SECRET = "super-secret-key-change-this"
ALGO = "HS256"

token = jwt.encode(
    {"tenant": "client-a"},
    SECRET,
    algorithm=ALGO
)

print(token)