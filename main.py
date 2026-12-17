"""Divisor Sum Sprint: sigma(X) for up to 128 integers below 2^62.

Reads /input/<id>.in (N, then N integers) and writes one divisor sum
per line to /output/<id>.out.  With explicit file arguments it reads
and writes those instead, which is how the public examples are run
locally; with no /input directory it falls back to stdin/stdout.

One Factoriser serves the whole run, so its primality cache and its
sigma cache are shared across every number in the test.
"""

import os
import sys
from math import gcd, isqrt

# Primes up to 47 and their product: one gcd against the product
# tells whether any of them divides a number, before any division.
SMALL_PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47)
SMALL_PRODUCT = 614889782588491410

# Deterministic Miller-Rabin bases.  2, 7, 61 settle every integer
# below 4,759,123,141; Jim Sinclair's seven bases settle every
# 64-bit integer, strong pseudoprimes and Carmichael numbers alike.
BASES_SMALL = (2, 7, 61)
BASES_LARGE = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
SMALL_LIMIT = 4759123141

# Brent rho accumulates this many differences between gcd calls.
RHO_BATCH = 128


class Factoriser:
    """Exact factorisation and divisor sums for integers < 2^62."""

    def __init__(self):
        self._prime_cache = {}
        self._sigma_cache = {}

    # -- primality -------------------------------------------------

    def is_prime(self, n):
        cached = self._prime_cache.get(n)
        if cached is None:
            cached = self._prove_prime(n)
            self._prime_cache[n] = cached
        return cached

    @staticmethod
    def _prove_prime(n):
        if n < 2:
            return False
        if n % 2 == 0:
            return n == 2
        d = n - 1
        s = (d & -d).bit_length() - 1  # exponent of 2 in n - 1
        d >>= s
        bases = BASES_SMALL if n < SMALL_LIMIT else BASES_LARGE
        for a in bases:
            a %= n
            if a == 0:
                continue
            x = pow(a, d, n)
            if x == 1 or x == n - 1:
                continue
            for _ in range(s - 1):
                x = (x * x) % n
                if x == n - 1:
                    break
            else:
                return False
        return True

    # -- splitting composites --------------------------------------

    @staticmethod
    def _rho_factor(n):
        """A nontrivial factor of composite n, by Brent's rho.

        The polynomial x^2 + c is retried with the next constant
        whenever a run cycles without splitting n, which some
        hidden numbers are chosen to force for c = 1.
        """
        if n % 2 == 0:
            return 2
        c = 1
        while True:
            y = 2
            r = 1
            q = 1
            g = 1
            x = ys = 0
            while g == 1:
                x = y
                for _ in range(r):
                    y = (y * y + c) % n
                k = 0
                while k < r and g == 1:
                    ys = y
                    step = r - k
                    if step > RHO_BATCH:
                        step = RHO_BATCH
                    for _ in range(step):
                        y = (y * y + c) % n
                        q = q * (x - y) % n
                    g = gcd(q, n)
                    k += RHO_BATCH
                r <<= 1
            if g == n:
                # The batch caught both factors at once; walk the
                # last batch again one step at a time to separate.
                g = 1
                while g == 1:
                    ys = (ys * ys + c) % n
                    g = gcd(x - ys, n)
            if g != n:
                return g
            c += 1

    def _strip_small(self, n, factors):
        """Divide out primes up to 47; return what remains."""
        if gcd(n, SMALL_PRODUCT) == 1:
            return n
        for p in SMALL_PRIMES:
            if n % p == 0:
                e = 0
                while n % p == 0:
                    n //= p
                    e += 1
                factors[p] = factors.get(p, 0) + e
                if n == 1:
                    break
        return n

    def factorise(self, n):
        """Prime factorisation of n as a {prime: exponent} dict."""
        factors = {}
        rest = self._strip_small(n, factors)
        stack = [rest] if rest > 1 else []
        while stack:
            m = stack.pop()
            if m == 1:
                continue
            if self.is_prime(m):
                factors[m] = factors.get(m, 0) + 1
                continue
            root = isqrt(m)
            if root * root == m:
                if self.is_prime(root):
                    factors[root] = factors.get(root, 0) + 2
                else:
                    stack.append(root)
                    stack.append(root)
                continue
            d = self._rho_factor(m)
            stack.append(d)
            stack.append(m // d)
        return factors

    # -- divisor sum ------------------------------------------------

    def sigma(self, n):
        """Sum of all positive divisors of n, exact (may pass 2^64)."""
        cached = self._sigma_cache.get(n)
        if cached is not None:
            return cached
        total = 1
        for p, e in self.factorise(n).items():
            term = 1
            power = 1
            for _ in range(e):
                power *= p
                term += power
            total *= term
        self._sigma_cache[n] = total
        return total


def solve(data):
    """Input bytes -> output bytes, one sigma per line, input order."""
    numbers = list(map(int, data.split()))
    if not numbers:
        return b""
    factoriser = Factoriser()
    lines = [str(factoriser.sigma(x)) for x in numbers[1:1 + numbers[0]]]
    return ("\n".join(lines) + "\n").encode()


def write_output(path, payload):
    """Write via a staging file in the output directory, mode 0644.

    The staging file lives beside the target (never deleting the
    output directory itself) and is renamed over it, so a reader
    only ever sees the complete answer.
    """
    directory = os.path.dirname(path) or "."
    staging = os.path.join(directory, ".staging-" + os.path.basename(path))
    fd = os.open(staging, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    try:
        os.write(fd, payload)
    finally:
        os.close(fd)
    os.chmod(staging, 0o644)
    os.replace(staging, path)


def main(argv):
    if len(argv) > 2:
        with open(argv[1], "rb") as handle:
            data = handle.read()
        write_output(argv[2], solve(data))
        return 0
    try:
        names = sorted(name for name in os.listdir("/input")
                       if name.endswith(".in"))
    except OSError:
        names = []
    if not names:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))
        return 0
    for name in names:
        with open(os.path.join("/input", name), "rb") as handle:
            data = handle.read()
        write_output(os.path.join("/output", name[:-3] + ".out"),
                     solve(data))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
