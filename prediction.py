from pathlib import Path
import joblib


def load_artifact(path, sha256=None):
    artifact = Path(path)
    if not artifact.is_file():
        raise FileNotFoundError(path)
    if sha256:
        import hashlib
        actual = hashlib.sha256(artifact.read_bytes()).hexdigest()
        if actual != sha256:
            raise ValueError("Model artifact SHA-256 mismatch")
    return joblib.load(artifact)
