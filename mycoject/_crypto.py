"""RSA-PSS sign/verify helpers (as in the MYCOJECT article: RSA + PSS + SHA-256)."""
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding


def _pss() -> padding.PSS:
    return padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH)


def sign(private_key, data: bytes) -> bytes:
    return private_key.sign(data, _pss(), hashes.SHA256())


def verify(public_key, signature: bytes, data: bytes) -> None:
    """Raises cryptography.exceptions.InvalidSignature if the signature is not valid."""
    public_key.verify(signature, data, _pss(), hashes.SHA256())
