import hashlib
import secrets
import time
from collections import defaultdict


def hash_to_bucket(key: str, salt: str, bucket_count: int) -> int:
    """
    将 key 和 salt 拼接后做 SHA-256，再映射到 [0, bucket_count-1]
    """
    data = (salt + key).encode("utf-8")
    digest = hashlib.sha256(data).digest()
    value = int.from_bytes(digest, byteorder="big")
    return value % bucket_count


def build_bucket_map(keys, bucket_count: int, salt: str):
    """
    根据给定 salt 构造 Map[h]
    """
    bucket_map = defaultdict(list)

    for key in keys:
        h = hash_to_bucket(key, salt, bucket_count)
        bucket_map[h].append(key)

    full_bucket_map = {}
    for h in range(bucket_count):
        full_bucket_map[h] = bucket_map[h]

    return full_bucket_map


def get_bucket_stats(bucket_map):
    """
    返回每个桶大小，以及最小/最大/平均桶大小
    """
    sizes = {h: len(v) for h, v in bucket_map.items()}
    min_size = min(sizes.values())
    max_size = max(sizes.values())
    avg_size = sum(sizes.values()) / len(sizes)
    return sizes, min_size, max_size, avg_size


def all_buckets_meet_threshold(bucket_map, min_bucket_size: int) -> bool:
    """
    判断是否所有桶都至少包含 min_bucket_size 个 key
    """
    for h in bucket_map:
        if len(bucket_map[h]) < min_bucket_size:
            return False
    return True


def build_bucket_map_with_resalt(
    keys,
    bucket_count: int,
    min_bucket_size: int = 10,
    max_trials: int = 10000,
):
    """
    通过换盐重分桶，直到每个桶至少有 min_bucket_size 个 key
    """
    if len(keys) < bucket_count * min_bucket_size:
        raise ValueError(
            f"键数量不足，无法满足“每个桶至少 {min_bucket_size} 个 key”。"
            f" 当前 key 数 = {len(keys)}，桶数 = {bucket_count}，"
            f" 至少需要 {bucket_count * min_bucket_size} 个 key。"
        )

    total_start = time.perf_counter()

    for trial in range(1, max_trials + 1):
        salt = secrets.token_hex(8)

        trial_start = time.perf_counter()
        bucket_map = build_bucket_map(keys, bucket_count, salt)
        trial_end = time.perf_counter()
        trial_time = trial_end - trial_start

        if all_buckets_meet_threshold(bucket_map, min_bucket_size):
            total_end = time.perf_counter()
            total_time = total_end - total_start

            sizes, min_size, max_size, avg_size = get_bucket_stats(bucket_map)

            return {
                "success": True,
                "salt": salt,
                "bucket_map": bucket_map,
                "bucket_sizes": sizes,
                "min_size": min_size,
                "max_size": max_size,
                "avg_size": avg_size,
                "trials": trial,
                "last_trial_time": trial_time,
                "total_time": total_time,
            }

    total_end = time.perf_counter()
    total_time = total_end - total_start

    return {
        "success": False,
        "salt": None,
        "bucket_map": None,
        "bucket_sizes": None,
        "min_size": None,
        "max_size": None,
        "avg_size": None,
        "trials": max_trials,
        "last_trial_time": None,
        "total_time": total_time,
    }


def generate_test_keys(key_count: int):
    """
    生成测试键集合
    """
    keys = []
    for i in range(key_count):
        keys.append(f"feature_key_{i}")
    return keys


def print_bucket_summary(result, show_all_buckets: bool = True):
    print("=== Hash Bucket Test with Timing ===")

    print("\n[1] 分桶结果")
    print("success =", result["success"])

    if not result["success"]:
        print("未能在最大尝试次数内找到满足条件的 salt")
        print(f"trials     = {result['trials']}")
        print(f"total time = {result['total_time']:.6f} s")
        return

    print("salt   =", result["salt"])
    print("trials =", result["trials"])

    print("\n[2] 统计信息")
    print("min bucket size =", result["min_size"])
    print("max bucket size =", result["max_size"])
    print(f"avg bucket size = {result['avg_size']:.3f}")

    print("\n[3] 运行时间")
    print(f"last trial time = {result['last_trial_time']:.6f} s")
    print(f"total time      = {result['total_time']:.6f} s")

    print("\n[4] 各桶大小")
    bucket_ids = sorted(result["bucket_sizes"].keys())
    for h in bucket_ids:
        print(f"bucket[{h}] size = {result['bucket_sizes'][h]}")

    if show_all_buckets:
        print("\n[5] 各桶样例内容（每桶前 5 个）")
        for h in bucket_ids:
            print(f"bucket[{h}] sample = {result['bucket_map'][h][:5]}")


def run_bucket_test():
    # =========================
    # 总查询量固定为 1024
    # =========================
    query_count = 65536

    bucket_count = 64
    min_bucket_size = 10

    keys = generate_test_keys(query_count)

    result = build_bucket_map_with_resalt(
        keys=keys,
        bucket_count=bucket_count,
        min_bucket_size=min_bucket_size,
        max_trials=10000,
    )

    print("总查询量 =", query_count)
    print("桶数 =", bucket_count)
    print("每桶最少 key 数 =", min_bucket_size)

    print_bucket_summary(result, show_all_buckets=True)


if __name__ == "__main__":
    run_bucket_test()