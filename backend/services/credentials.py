import json
import os
import stat
from cryptography.fernet import Fernet

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data")
ACCOUNTS_FILE = os.path.join(DATA_DIR, "accounts.json")
KEY_FILE = os.path.join(DATA_DIR, ".fernet_key")


def _get_key() -> bytes:
    os.makedirs(DATA_DIR, exist_ok=True)
    if os.path.exists(KEY_FILE):
        with open(KEY_FILE, "rb") as f:
            return f.read()
    key = Fernet.generate_key()
    with open(KEY_FILE, "wb") as f:
        f.write(key)
    try:
        os.chmod(KEY_FILE, stat.S_IRUSR | stat.S_IWUSR)
    except OSError:
        pass
    return key


def _fernet() -> Fernet:
    return Fernet(_get_key())


def save_credentials(account_id: str, creds: dict) -> None:
    os.makedirs(DATA_DIR, exist_ok=True)
    store = {}
    if os.path.exists(ACCOUNTS_FILE):
        with open(ACCOUNTS_FILE, "r") as f:
            store = json.load(f)
    encrypted = _fernet().encrypt(json.dumps(creds).encode()).decode()
    store[account_id] = encrypted
    with open(ACCOUNTS_FILE, "w") as f:
        json.dump(store, f)
    try:
        os.chmod(ACCOUNTS_FILE, stat.S_IRUSR | stat.S_IWUSR)
    except OSError:
        pass


def load_credentials(account_id: str) -> dict | None:
    if not os.path.exists(ACCOUNTS_FILE):
        return None
    with open(ACCOUNTS_FILE, "r") as f:
        store = json.load(f)
    encrypted = store.get(account_id)
    if not encrypted:
        return None
    return json.loads(_fernet().decrypt(encrypted.encode()))


def delete_credentials(account_id: str) -> None:
    if not os.path.exists(ACCOUNTS_FILE):
        return
    with open(ACCOUNTS_FILE, "r") as f:
        store = json.load(f)
    store.pop(account_id, None)
    with open(ACCOUNTS_FILE, "w") as f:
        json.dump(store, f)
