import time
import random


def generate_tags(query_count: int):
    """
    生成 1024个查询对应的 tag
    """
    tags = []
    for i in range(query_count):
        tags.append(f"tag_{i}")
    return tags


def generate_masks(query_count: int):
    """
    为每个查询生成一个随机掩码 m
    """
    masks = []
    for _ in range(query_count):
        masks.append(random.randint(10000, 99999))
    return masks


def generate_values(query_count: int):
    """
    模拟后端数据库真实返回值 value
    """
    values = []
    for _ in range(query_count):
        values.append(random.randint(100000, 999999))
    return values


def build_local_table(tags, masks):
    """
    构造客户端本地表 Local[tag] = m
    """
    local_table = {}
    for tag, m in zip(tags, masks):
        local_table[tag] = m
    return local_table


def mask_values(tags, values, local_table):
    """
    模拟后端返回 masked_value = value + m
    返回结果列表: [(tag, masked_value), ...]
    """
    masked_results = []
    for tag, value in zip(tags, values):
        m = local_table[tag]
        masked_value = value + m
        masked_results.append((tag, masked_value))
    return masked_results


def recover_values(masked_results, local_table):
    """
    客户端恢复:
        value = masked_value - m
    """
    recovered = []
    for tag, masked_value in masked_results:
        m = local_table[tag]
        value = masked_value - m
        recovered.append((tag, value))
    return recovered


def check_correctness(original_values, recovered_results):
    """
    检查恢复结果是否与原始 value 一致
    """
    recovered_values = [value for _, value in recovered_results]
    return original_values == recovered_values


def run_mask_recovery_test():
    query_count = 4096

    print("=== Mask Recovery Test with Timing ===")
    print(f"query_count = {query_count}")

    total_start = time.perf_counter()

    # 1. 生成测试数据
    t0 = time.perf_counter()
    tags = generate_tags(query_count)
    masks = generate_masks(query_count)
    values = generate_values(query_count)
    t1 = time.perf_counter()
    data_gen_time = t1 - t0

    # 2. 构造 Local[tag] = m
    t0 = time.perf_counter()
    local_table = build_local_table(tags, masks)
    t1 = time.perf_counter()
    build_local_time = t1 - t0

    # 3. 构造 masked_value = value + m
    t0 = time.perf_counter()
    masked_results = mask_values(tags, values, local_table)
    t1 = time.perf_counter()
    mask_time = t1 - t0

    # 4. 恢复 value = masked_value - m
    t0 = time.perf_counter()
    recovered_results = recover_values(masked_results, local_table)
    t1 = time.perf_counter()
    recover_time = t1 - t0

    total_end = time.perf_counter()
    total_time = total_end - total_start

    # 5. 正确性检查
    is_correct = check_correctness(values, recovered_results)

    print("\n[1] 前 5 条原始数据")
    for i in range(5):
        print(f"tag = {tags[i]}, m = {masks[i]}, value = {values[i]}")

    print("\n[2] 前 5 条掩码结果")
    for i in range(5):
        tag, masked_value = masked_results[i]
        print(f"tag = {tag}, masked_value = {masked_value}")

    print("\n[3] 前 5 条恢复结果")
    for i in range(5):
        tag, value = recovered_results[i]
        print(f"tag = {tag}, recovered_value = {value}")

    print("\n[4] Correctness Check")
    print("all correct? =", is_correct)

    print("\n[5] Timing Results")
    print(f"Data generation time   : {data_gen_time:.6f} s")
    print(f"Build Local time       : {build_local_time:.6f} s")
    print(f"Masking time           : {mask_time:.6f} s")
    print(f"Recovery time          : {recover_time:.6f} s")
    print(f"Total runtime          : {total_time:.6f} s")


if __name__ == "__main__":
    run_mask_recovery_test()