import secrets
import time
from dataclasses import dataclass


# =========================
# 1. 固定一个较大的素数群参数
# =========================
P_HEX = """
FFFFFFFFFFFFFFFFC90FDAA22168C234C4C6628B80DC1CD129024E08
8A67CC74020BBEA63B139B22514A08798E3404DDEF9519B3CD
3A431B302B0A6DF25F14374FE1356D6D51C245E485B576625E
7EC6F44C42E9A63A3620FFFFFFFFFFFFFFFF
""".replace("\n", "").replace(" ", "")

P = int(P_HEX, 16)
G = 2


@dataclass
class PublicKey:
    p: int
    g: int
    h: int


@dataclass
class PrivateKey:
    p: int
    g: int
    x: int


@dataclass
class Ciphertext:
    c1: int
    c2: int


def bytes_to_int(data: bytes) -> int:
    return int.from_bytes(data, byteorder="big")


def int_to_bytes(value: int) -> bytes:
    if value == 0:
        return b"\x00"
    length = (value.bit_length() + 7) // 8
    return value.to_bytes(length, byteorder="big")


def keygen(p: int = P, g: int = G):
    x = secrets.randbelow(p - 3) + 2
    h = pow(g, x, p)
    pk = PublicKey(p=p, g=g, h=h)
    sk = PrivateKey(p=p, g=g, x=x)
    return pk, sk


def encrypt_int(m: int, pk: PublicKey) -> Ciphertext:
    if not (0 < m < pk.p):
        raise ValueError(f"消息整数必须满足 0 < m < p，当前 m={m}")

    y = secrets.randbelow(pk.p - 3) + 2
    c1 = pow(pk.g, y, pk.p)
    s = pow(pk.h, y, pk.p)
    c2 = (m * s) % pk.p
    return Ciphertext(c1=c1, c2=c2)


def decrypt_int(ct: Ciphertext, sk: PrivateKey) -> int:
    s = pow(ct.c1, sk.x, sk.p)
    s_inv = pow(s, -1, sk.p)
    m = (ct.c2 * s_inv) % sk.p
    return m


def encrypt_string(text: str, pk: PublicKey) -> Ciphertext:
    data = text.encode("utf-8")
    m = bytes_to_int(data)

    if m >= pk.p:
        raise ValueError("字符串太长，转成整数后超出群模数范围，请缩短字符串。")

    return encrypt_int(m, pk)


def decrypt_string(ct: Ciphertext, sk: PrivateKey) -> str:
    m = decrypt_int(ct, sk)
    data = int_to_bytes(m)
    return data.decode("utf-8")


def short_int(x: int, width: int = 24) -> str:
    s = str(x)
    if len(s) <= width:
        return s
    return s[:width] + " ... " + s[-width:]


def run_elgamal_test(repetitions: int = 300):
    print("=== ElGamal Test with Timing ===")

    total_start = time.perf_counter()

    key = "user_feature_12345"
    mask_m = 123456789

    # 1. KeyGen
    t0 = time.perf_counter()
    pk, sk = keygen()
    t1 = time.perf_counter()
    keygen_time = t1 - t0

    print("\n[1] KeyGen 完成")
    print("PublicKey.h =", short_int(pk.h))
    print("PrivateKey.x =", short_int(sk.x))

    print("\n[2] 原始消息")
    print("key =", key)
    print("m   =", mask_m)

    # 2. 多次加密 key，只展示最后一次结果
    t0 = time.perf_counter()
    E_key = None
    for _ in range(repetitions):
        E_key = encrypt_string(key, pk)
    t1 = time.perf_counter()
    encrypt_key_time = t1 - t0

    # 3. 多次加密 m，只展示最后一次结果
    t0 = time.perf_counter()
    E_m = None
    for _ in range(repetitions):
        E_m = encrypt_int(mask_m, pk)
    t1 = time.perf_counter()
    encrypt_m_time = t1 - t0

    print("\n[3] 加密结果")
    print("E_key.c1 =", short_int(E_key.c1))
    print("E_key.c2 =", short_int(E_key.c2))
    print("E_m.c1   =", short_int(E_m.c1))
    print("E_m.c2   =", short_int(E_m.c2))

    # 4. 多次解密 key，只展示最后一次结果
    t0 = time.perf_counter()
    recovered_key = None
    for _ in range(repetitions):
        recovered_key = decrypt_string(E_key, sk)
    t1 = time.perf_counter()
    decrypt_key_time = t1 - t0

    # 5. 多次解密 m，只展示最后一次结果
    t0 = time.perf_counter()
    recovered_m = None
    for _ in range(repetitions):
        recovered_m = decrypt_int(E_m, sk)
    t1 = time.perf_counter()
    decrypt_m_time = t1 - t0

    total_end = time.perf_counter()
    total_time = total_end - total_start

    print("\n[4] 解密结果")
    print("recovered_key =", recovered_key)
    print("recovered_m   =", recovered_m)

    print("\n[5] Correctness Check")
    print("key correct? ", recovered_key == key)
    print("m correct?   ", recovered_m == mask_m)

    print("\n[6] Timing Results")
    print(f"KeyGen time      : {keygen_time:.6f} s")
    print(f"E_key enc time   : {encrypt_key_time:.6f} s")
    print(f"E_m   enc time   : {encrypt_m_time:.6f} s")
    print(f"E_key dec time   : {decrypt_key_time:.6f} s")
    print(f"E_m   dec time   : {decrypt_m_time:.6f} s")
    print(f"Total runtime    : {total_time:.6f} s")


if __name__ == "__main__":
    run_elgamal_test(repetitions=1024)