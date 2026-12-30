from pathlib import Path
from cryptography.fernet import Fernet, InvalidToken

DEFAULT_KEY_FILE = Path(__file__).with_name("secret.key")

def generate_key(key_path: Path = DEFAULT_KEY_FILE) -> Path:
    key = Fernet.generate_key()
    key_path.write_bytes(key)
    return key_path

def load_fernet(key_path: Path = DEFAULT_KEY_FILE) -> Fernet:
    if not key_path.is_file():
        raise FileNotFoundError(f"Encryption key not found: '{key_path}'. Generate a key first.")
    try:
        return Fernet(key_path.read_bytes().strip())
    except (ValueError, TypeError) as err:
        raise ValueError(f"Invalid Fernet key in '{key_path}'.") from err

def _transform_file(
    input_path: Path,
    output_path: Path,
    key_path: Path,
    encrypt: bool,
) -> Path:
    if not input_path.is_file():
        raise FileNotFoundError(f"Input file not found: '{input_path}'.")
    fernet = load_fernet(key_path)
    raw = input_path.read_bytes()
    transformed = fernet.encrypt(raw) if encrypt else fernet.decrypt(raw)
    output_path.write_bytes(transformed)
    return output_path

def encrypt_file(
    input_path: Path,
    key_path: Path = DEFAULT_KEY_FILE,
    output_path: Path | None = None,
) -> Path:
    target = output_path or input_path.with_suffix(".enc")
    return _transform_file(input_path, target, key_path, encrypt=True)

def decrypt_file(
    input_path: Path,
    key_path: Path = DEFAULT_KEY_FILE,
    output_path: Path | None = None,
) -> Path:
    target = output_path or input_path.with_name(f"{input_path.stem}_decrypted.txt")
    return _transform_file(input_path, target, key_path, encrypt=False)
