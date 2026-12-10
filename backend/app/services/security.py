import base64
import hashlib
import hmac
import os
import secrets
import time
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone

from app.config import MIN_PASSWORD_LENGTH, STORAGE_DIR

try:
    from argon2 import PasswordHasher
    from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError

    _hasher = PasswordHasher()
except ImportError:
    _hasher = None

COMMON_PASSWORDS = {
    "password", "password1", "password12", "password123", "1234567890", "12345678910", "123456789012",
    "qwertyuiop", "qwerty12345", "qwerty123456", "iloveyou123", "admin12345", "administrator", "welcome12345",
    "letmein1234", "changeme123", "pakistan123", "medilens123", "medilens1234", "abc1234567", "abcd123456",
    "0987654321", "1q2w3e4r5t", "1qaz2wsx3edc", "passw0rd123", "p@ssw0rd123", "admin123456", "user1234567",
    "111111111111", "000000000000", "aaaaaaaaaa", "1234512345", "9876543210", "football123", "monkey12345",
}

USERNAME_MIN = 3
USERNAME_MAX = 60


def utcnow():
    return datetime.now(timezone.utc)


def stamp(moment=None):
    return (moment or utcnow()).replace(microsecond=0).strftime("%Y-%m-%dT%H:%M:%SZ")


def later(minutes=0, hours=0, moment=None):
    return stamp((moment or utcnow()) + timedelta(minutes=minutes, hours=hours))


def hash_password(password):
    if _hasher is not None:
        return _hasher.hash(password)
    salt = os.urandom(16)
    digest = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1, dklen=32)
    return "scrypt$" + base64.b64encode(salt).decode() + "$" + base64.b64encode(digest).decode()


def verify_password(password, stored):
    if stored.startswith("scrypt$"):
        try:
            _, salt_text, digest_text = stored.split("$")
            salt = base64.b64decode(salt_text)
            expected = base64.b64decode(digest_text)
        except ValueError:
            return False
        actual = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1, dklen=32)
        return hmac.compare_digest(actual, expected)
    if _hasher is None:
        return False
    try:
        return _hasher.verify(stored, password)
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        return False


def hash_scheme():
    return "argon2" if _hasher is not None else "scrypt"


def check_username(username):
    text = " ".join(str(username).split())
    if len(text) < USERNAME_MIN or len(text) > USERNAME_MAX:
        raise ValueError(f"Username must be {USERNAME_MIN} to {USERNAME_MAX} characters")
    if " " in text:
        raise ValueError("Username cannot contain spaces")
    return text


def password_rules(password):
    text = password if isinstance(password, str) else ""
    return [
        (len(text) >= MIN_PASSWORD_LENGTH, f"Password must be at least {MIN_PASSWORD_LENGTH} characters"),
        (any(c.isupper() for c in text), "Password needs at least one capital letter"),
        (any(c.islower() for c in text), "Password needs at least one small letter"),
        (any(c.isdigit() for c in text), "Password needs at least one digit"),
        (any(not c.isalnum() and not c.isspace() for c in text), "Password needs at least one special character"),
        (not any(c.isspace() for c in text), "Password cannot contain spaces"),
    ]


def check_password(password, username=""):
    if not isinstance(password, str) or len(password) < MIN_PASSWORD_LENGTH:
        raise ValueError(f"Password must be at least {MIN_PASSWORD_LENGTH} characters")
    if len(password) > 128:
        raise ValueError("Password must be at most 128 characters")
    for ok, message in password_rules(password):
        if not ok:
            raise ValueError(message)
    lowered = password.lower()
    if lowered in COMMON_PASSWORDS:
        raise ValueError("That password is too common. Choose another one")
    if username and lowered == username.lower():
        raise ValueError("Password cannot be the same as the username")
    if len(set(password)) < 4:
        raise ValueError("Password is too repetitive")
    return password


def load_secret():
    env = os.getenv("MEDILENS_SECRET")
    if env:
        return env.encode("utf-8")
    path = STORAGE_DIR / "secret.key"
    if path.exists():
        return path.read_bytes()
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)
    key = secrets.token_bytes(48)
    path.write_bytes(key)
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass
    return key


_secret_cache = {}


def _secret():
    if "value" not in _secret_cache:
        _secret_cache["value"] = load_secret()
    return _secret_cache["value"]


def new_session_id():
    return secrets.token_urlsafe(32)


def sign(session_id):
    mac = hmac.new(_secret(), session_id.encode("utf-8"), hashlib.sha256).hexdigest()[:40]
    return f"{session_id}.{mac}"


def unsign(token):
    if not token or "." not in token:
        return None
    session_id, _, mac = token.rpartition(".")
    expected = hmac.new(_secret(), session_id.encode("utf-8"), hashlib.sha256).hexdigest()[:40]
    if not hmac.compare_digest(mac, expected):
        return None
    return session_id


def new_reset_code():
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    return "".join(secrets.choice(alphabet) for _ in range(8))


def hash_code(code):
    return hashlib.sha256(code.strip().upper().encode("utf-8")).hexdigest()


class RateLimiter:
    def __init__(self, limit, window_seconds, clock=time.monotonic):
        self.limit = limit
        self.window = window_seconds
        self.clock = clock
        self.hits = defaultdict(deque)

    def allow(self, key):
        now = self.clock()
        queue = self.hits[key]
        while queue and now - queue[0] > self.window:
            queue.popleft()
        if len(queue) >= self.limit:
            return False
        queue.append(now)
        return True

    def reset(self):
        self.hits.clear()


login_limiter = RateLimiter(limit=20, window_seconds=60)
register_limiter = RateLimiter(limit=10, window_seconds=60)
username_limiter = RateLimiter(limit=60, window_seconds=60)
