"""ElGamal public-key encryption, modern view.

Implement the slide "ElGamal system (a modern view)":

    G()            a <- Z_n,  h = g^a,  sk = a,  pk = h
    E(pk, m)       b <- Z_n,  u = g^b,  v = h^b,  k = H(u, v),
                   c = E_s(k, m),  return (u, c)
    D(sk, (u, c))  v = u^a,  k = H(u, v),  return D_s(k, c)

The group G is the prime-order subgroup of edwards25519 (see group.py).
libsodium provides the group, H = SHA-256 and the symmetric cipher
(E_s, D_s) = secretbox.

Fill in every function marked TODO.  Do not change the function signatures:
the tests in test_elgamal.py rely on them.
"""

import nacl.bindings as sodium
from nacl.exceptions import CryptoError

from group import ELEMENT_BYTES, exp, exp_g, is_valid_element, random_exponent

KEY_BYTES = sodium.crypto_secretbox_KEYBYTES      # 32
NONCE = bytes(sodium.crypto_secretbox_NONCEBYTES)  # 24 zero bytes
MAC_BYTES = sodium.crypto_secretbox_MACBYTES      # 16


def keygen() -> tuple[bytes, bytes]:
    """Return (pk, sk) with sk = a random and pk = h = g^a."""
    a: bytes = random_exponent()
    h: bytes = exp_g(a)
    return h, a


def H(u: bytes, v: bytes) -> bytes:
    """Hash function H: G^2 -> K, namely SHA-256(u || v).

    Use sodium.crypto_hash_sha256.
    """
    return sodium.crypto_hash_sha256(u + v)


def E_s(k: bytes, m: bytes) -> bytes:
    """Symmetric encryption of m under the one-time key k.

    Use sodium.crypto_secretbox_easy with the constant NONCE.
    """
    return sodium.crypto_secretbox_easy(m, NONCE, k)


def D_s(k: bytes, c: bytes) -> bytes:
    """Symmetric decryption of c under the key k.

    Use sodium.crypto_secretbox_open_easy with the constant NONCE.
    Raise ValueError if libsodium rejects c (it raises CryptoError).
    """
    try:
        return sodium.crypto_secretbox_open_easy(c, NONCE, k)
    except CryptoError as e:
        raise ValueError("sym decryp failed") from e


def encrypt(pk: bytes, m: bytes, b: bytes | None = None) -> bytes:
    """Return the ciphertext u || c  (32 bytes of u followed by c).

    If b is None, choose the ephemeral exponent b at random.  The parameter
    b exists only for the experiments and the known-answer tests: real code
    must never let the caller choose it.

    Raise ValueError if pk is not a valid group element.
    """
    if not is_valid_element(pk):
        raise ValueError("invalid public key")
    if b is None:
        b = random_exponent()
    u: bytes = exp_g(b)
    v: bytes = exp(pk, b)
    k: bytes = H(u, v)
    c: bytes = E_s(k, m)
    return u + c


def decrypt(sk: bytes, ct: bytes) -> bytes:
    """Return the plaintext of ct = u || c.

    Raise ValueError if ct is too short, if u is not a valid group element,
    or if the symmetric decryption fails.
    """
    if len(ct) < ELEMENT_BYTES + MAC_BYTES:
        raise ValueError("ciphertext too short")
    u: bytes = ct[:ELEMENT_BYTES]
    c: bytes = ct[ELEMENT_BYTES:]
    if not is_valid_element(u):
        raise ValueError("invalid u")
    v: bytes = exp(u, sk)
    k: bytes = H(u, v)
    return D_s(k, c)
