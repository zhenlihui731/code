import random
import time
from collections import defaultdict


def generate_test_requests(query_count: int, bucket_count: int):
    """
    生成一批测试请求:
    每条请求格式为:
        (tag, h, E_key, E_m, client_id)
    """
    requests = []

    for i in range(query_count):
        tag = f"tag_{i}"
        h = random.randint(0, bucket_count - 1)
        e_key = f"E_key_{i}"
        e_m = f"E_m_{i}"
        client_id = f"client_{i % 16}"   # 假设 16 个客户端循环发起请求

        requests.append((tag, h, e_key, e_m, client_id))

    return requests


def process_window_requests(requests):
    """
    A 端处理一个窗口内的请求，维护:
        Route[tag] = client_id
        Count[h] += 1
        real_queries.append((tag, h, E_key, E_m))
        appeared_buckets = 出现过的桶集合
    """
    route = {}
    count = defaultdict(int)
    real_queries = []
    appeared_buckets = set()

    for tag, h, e_key, e_m, client_id in requests:
        route[tag] = client_id
        count[h] += 1
        real_queries.append((tag, h, e_key, e_m))
        appeared_buckets.add(h)

    return route, count, real_queries, appeared_buckets


def print_window_statistics(route, count, real_queries, appeared_buckets, total_time):
    print("=== Window Bucket Statistics Test ===")

    print("\n[1] 基本信息")
    print(f"总请求数 = {len(real_queries)}")
    print(f"出现桶个数 = {len(appeared_buckets)}")

    print("\n[2] Count[h] 统计结果")
    for h in sorted(count.keys()):
        print(f"Count[{h}] = {count[h]}")

    print("\n[3] 出现桶集合")
    print(sorted(appeared_buckets))

    print("\n[4] Route 前 10 项")
    route_items = list(route.items())[:10]
    for tag, client_id in route_items:
        print(f"{tag} -> {client_id}")

    print("\n[5] real_queries 前 10 条")
    for item in real_queries[:10]:
        print(item)

    print("\n[6] Timing Results")
    print(f"Total runtime = {total_time:.6f} s")


def run_window_bucket_test():
    query_count = 65536
    bucket_count = 16

    print(f"query_count = {query_count}")
    print(f"bucket_count = {bucket_count}")

    requests = generate_test_requests(query_count, bucket_count)

    total_start = time.perf_counter()

    route, count, real_queries, appeared_buckets = process_window_requests(requests)

    total_end = time.perf_counter()
    total_time = total_end - total_start

    print_window_statistics(route, count, real_queries, appeared_buckets, total_time)


if __name__ == "__main__":
    run_window_bucket_test()