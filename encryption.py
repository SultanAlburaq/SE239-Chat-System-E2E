"""Client-only encryption using X25519 and authenticated ChaCha20-Poly1305."""
import base64, hashlib, os
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305

def encode(data): return base64.b64encode(data).decode('ascii')
def decode(data): return base64.b64decode(data, validate=True)
def fingerprint(key): return hashlib.sha256(decode(key)).hexdigest()
class Identity:
    def __init__(self):
        self.private = X25519PrivateKey.generate()
        self.public = encode(self.private.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw))
    def cipher(self, peer):
        shared = self.private.exchange(X25519PublicKey.from_public_bytes(decode(peer)))
        key = HKDF(algorithm=hashes.SHA256(), length=32, salt=None, info=b'SE239 private chat v1').derive(shared)
        return ChaCha20Poly1305(key)
    def encrypt(self, peer, text, sender, recipient):
        nonce = os.urandom(12)
        return encode(nonce + self.cipher(peer).encrypt(nonce, text.encode(), (sender+'\0'+recipient).encode()))
    def decrypt(self, peer, payload, sender, recipient):
        raw = decode(payload)
        return self.cipher(peer).decrypt(raw[:12], raw[12:], (sender+'\0'+recipient).encode()).decode()
