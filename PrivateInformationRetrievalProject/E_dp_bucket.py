import math
import random
import time
from collections import Counter


def sample_laplace(scale: float) -> float:
    """
    采样 Laplace(0, scale)
    """
    u = random.random() - 0.5
    if u >= 0:
        return -scale * math.log(1 - 2 * u)
    else:
        return scale * math.log(1 + 2 * u)


def randomized_round(x: float):
    """
    对非负实数 x 做随机化取整
    """
    a = math.floor(x)
    p = x - a
    b = 1 if random.random() < p else 0
    c_hat = a + b
    return a, p, b, c_hat


def generate_bucket_counts(query_count: int, bucket_count: int):
    """
    模拟 query_count 条查询落到 bucket_count 个桶里，
    得到真实桶计数 c_t(h)
    """
    bucket_ids = [random.randint(0, bucket_count - 1) for _ in range(query_count)]
    counter = Counter(bucket_ids)

    real_counts = {}
    for h in range(bucket_count):
        real_counts[h] = counter.get(h, 0)

    return real_counts


def dp_noise_and_round(real_counts, epsilon: float):
    """
    对每个桶做：
    1. Laplace 加噪
    2. 非负截断
    3. 随机化取整
    4. 计算补齐量 d_t^(1)(h)
    """
    sensitivity = 1.0
    scale = sensitivity / epsilon

    results = {}

    for h, c in real_counts.items():
        eta = sample_laplace(scale)
        c_prime = c + eta
        c_clip = max(0.0, c_prime)

        a_t, p_t, bernoulli_bit, c_hat = randomized_round(c_clip)
        d1 = max(0, c_hat - c)

        results[h] = {
            "c_t": c,
            "eta": eta,
            "c_prime": c_prime,
            "c_clip": c_clip,
            "a_t": a_t,
            "p_t": p_t,
            "B": bernoulli_bit,
            "c_hat": c_hat,
            "d1": d1,
        }

    return results, scale


def print_dp_results(results, scale, epsilon, total_time, show_first_n=10):
    print("=== DP Noise + Randomized Rounding Test ===")

    print("\n[1] 参数信息")
    print(f"epsilon = {epsilon}")
    print(f"Laplace scale = {scale}")

    print("\n[2] 前若干个桶的结果")
    bucket_ids = sorted(results.keys())[:show_first_n]

    for h in bucket_ids:
        item = results[h]
        print(f"\nBucket {h}:")
        print(f"  c_t        = {item['c_t']}")
        print(f"  eta        = {item['eta']:.6f}")
        print(f"  c_prime    = {item['c_prime']:.6f}")
        print(f"  c_clip     = {item['c_clip']:.6f}")
        print(f"  a_t        = {item['a_t']}")
        print(f"  p_t        = {item['p_t']:.6f}")
        print(f"  B          = {item['B']}")
        print(f"  c_hat      = {item['c_hat']}")
        print(f"  d1         = {item['d1']}")

    total_real = sum(item["c_t"] for item in results.values())
    total_hat = sum(item["c_hat"] for item in results.values())
    total_d1 = sum(item["d1"] for item in results.values())
    avg_abs_noise = sum(abs(item["eta"]) for item in results.values()) / len(results)
    negative_count = sum(1 for item in results.values() if item["c_prime"] < 0)

    print("\n[3] 汇总统计")
    print(f"真实总计数              = {total_real}")
    print(f"取整后总计数            = {total_hat}")
    print(f"总补齐量                = {total_d1}")
    print(f"平均噪声绝对值          = {avg_abs_noise:.6f}")
    print(f"加噪后为负的桶个数      = {negative_count}")

    print("\n[4] Timing Results")
    print(f"Total runtime           = {total_time:.6f} s")


def run_dp_bucket_test():
    query_count = 65536
    bucket_count = 64
    epsilon = 1.0

    print(f"query_count = {query_count}")
    print(f"bucket_count = {bucket_count}")
    print(f"epsilon = {epsilon}")

    total_start = time.perf_counter()

    real_counts = generate_bucket_counts(query_count, bucket_count)
    results, scale = dp_noise_and_round(real_counts, epsilon)

    total_end = time.perf_counter()
    total_time = total_end - total_start

    print_dp_results(results, scale, epsilon, total_time, show_first_n=10)


if __name__ == "__main__":
    run_dp_bucket_test()