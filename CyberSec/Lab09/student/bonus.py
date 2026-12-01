"""Bonus: break ElGamal over Z_p^* when p - 1 is smooth (Pohlig-Hellman).

Run:  python bonus.py challenge.json
"""

import json
import math
import random
import sys

import nacl.bindings as sodium

NONCE: bytes = bytes(sodium.crypto_secretbox_NONCEBYTES)
SMALL_PRIMES: list[int] = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for q in SMALL_PRIMES:
        if n % q == 0:
            return n == q
    r: int = 0
    s: int = n - 1
    while s % 2 == 0:
        r += 1
        s //= 2
    for a in SMALL_PRIMES:
        x: int = pow(a, s, n)
        if x in (1, n - 1):
            continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def pollard_pm1(n: int, bound: int = 200000) -> int | None:
    a: int = 2
    for j in range(2, bound):
        a = pow(a, j, n)
        if j % 1000 == 0:
            g: int = math.gcd(a - 1, n)
            if g == n:
                return None
            if g > 1:
                return g
    g = math.gcd(a - 1, n)
    return g if 1 < g < n else None


def pollard_rho(n: int) -> int:
    if n % 2 == 0:
        return 2
    while True:
        y: int = random.randrange(1, n)
        c: int = random.randrange(1, n)
        m: int = 128
        g: int = 1
        r: int = 1
        q: int = 1
        x: int = y
        ys: int = y
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k: int = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(m, r - k)):
                    y = (y * y + c) % n
                    q = q * abs(x - y) % n
                g = math.gcd(q, n)
                k += m
            r *= 2
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = math.gcd(abs(x - ys), n)
        if g != n:
            return g


def factor(n: int) -> dict[int, int]:
    out: dict[int, int] = {}
    stack: list[int] = [n]
    while stack:
        m: int = stack.pop()
        if m == 1:
            continue
        if is_prime(m):
            out[m] = out.get(m, 0) + 1
            continue
        f: int | None = pollard_pm1(m)
        if f is None:
            f = pollard_rho(m)
        stack += [f, m // f]
    return out


def bsgs(g: int, h: int, q: int, p: int) -> int:
    m: int = math.isqrt(q) + 1
    table: dict[int, int] = {}
    e: int = 1
    for j in range(m):
        table.setdefault(e, j)
        e = e * g % p
    step: int = pow(g, -m, p)
    y: int = h
    for i in range(m):
        if y in table:
            return i * m + table[y]
        y = y * step % p
    raise ValueError("no discrete log found")


def pohlig_hellman(g: int, h: int, p: int, fac: dict[int, int]) -> int:
    order: int = p - 1
    residues: list[tuple[int, int]] = []
    for q, e in fac.items():
        qe: int = q ** e
        g_q: int = pow(g, order // q, p)         
        x: int = 0
        for i in range(e):
            hi: int = pow(h * pow(g, -x, p) % p, order // q ** (i + 1), p)
            d: int = bsgs(g_q, hi, q, p)
            x += d * q ** i
        residues.append((x, qe))
    a: int = 0
    mod: int = 1
    for x, qe in residues:
        t: int = (x - a) * pow(mod, -1, qe) % qe
        a += mod * t
        mod *= qe
    return a % order


def main() -> None:
    d: dict[str, str] = json.load(open(sys.argv[1]))
    p: int = int(d["p"], 16)
    g: int = int(d["g"], 16)
    h: int = int(d["h"], 16)
    u: int = int(d["u"], 16)
    c: bytes = bytes.fromhex(d["c"])
    L: int = (p.bit_length() + 7) // 8

    fac: dict[int, int] = factor(p - 1)
    print("p - 1 =", " * ".join(f"{q}^{e}" if e > 1 else str(q)
                                for q, e in sorted(fac.items())))
    print("largest prime factor:", max(fac).bit_length(), "bits")

    a: int = pohlig_hellman(g, h, p, fac)
    assert pow(g, a, p) == h
    print("a =", hex(a))

    v: int = pow(u, a, p)
    k: bytes = sodium.crypto_hash_sha256(u.to_bytes(L, "big") + v.to_bytes(L, "big"))
    m: bytes = sodium.crypto_secretbox_open_easy(c, NONCE, k)
    print("plaintext:", m.decode())


if __name__ == "__main__":
    main()
