"""Serial demand accesses with blocking, exclusive, full-page swaps."""
from collections import Counter
from math import ceil

POLICIES = ('static', 'count', 'adaptive')

def swap_cost(c):
    # Decimal GB/s = bytes/ns. Two serialized page transfers per swap.
    return 2 * (c['fixed_ns'] + c['page_bytes'] / c['bandwidth_GBs'])

def choose_swaps(local, counts, last_move, epoch_id, c, policy):
    if policy == 'static':
        return []
    if policy not in POLICIES:
        raise ValueError(policy)
    eligible = lambda p: policy == 'count' or epoch_id - last_move.get(p, -10**9) >= c['cooldown']
    cold = sorted((p for p in local if eligible(p)), key=lambda p: (counts[p], p))
    hot = sorted((p for p in counts if p not in local and eligible(p)), key=lambda p: (-counts[p], p))
    pairs = []
    for incoming, outgoing in zip(hot, cold):
        gap = counts[incoming] - counts[outgoing]
        if gap <= 0:
            break
        if policy == 'adaptive':
            gain = c['horizon'] * gap * (c['remote_ns'] - c['local_ns'])
            if gap < c['min_gap'] or gain < c['margin'] * swap_cost(c):
                break
        pairs.append((incoming, outgoing))
    return pairs

def simulate(trace, c, policy, pages=256):
    if policy not in POLICIES or not 0 < c['capacity'] <= pages or c['epoch'] <= 0 or c['bandwidth_GBs'] <= 0 or c['remote_ns'] < c['local_ns']:
        raise ValueError('Invalid configuration')
    local = set(range(c['capacity']))
    counts, last_move = Counter(), {}
    hist, epoch_rows = Counter(), []
    hits = swaps = 0
    epoch_hits = epoch_swaps = 0
    total = stall = epoch_time = 0.0
    n = len(trace)
    if n == 0:
        raise ValueError('empty trace')
    for i, p in enumerate(trace):
        if not 0 <= p < pages:
            raise ValueError('invalid page')
        hit = p in local
        hits += hit
        epoch_hits += hit
        latency = c['local_ns'] if hit else c['remote_ns']
        counts[p] += 1
        if (i+1) % c['epoch'] == 0 and i+1 < n:
            e = i // c['epoch']
            pairs = choose_swaps(local, counts, last_move, e, c, policy)
            for incoming, outgoing in pairs:
                assert outgoing in local and incoming not in local
                local.remove(outgoing)
                local.add(incoming)
                last_move[incoming] = last_move[outgoing] = e
            assert len(local) == c['capacity']
            epoch_swaps = len(pairs)
            swaps += epoch_swaps
            cost = epoch_swaps * swap_cost(c)
            stall += cost
            latency += cost  # charge synchronous batch to epoch's last demand access
        hist[latency] += 1
        total += latency
        epoch_time += latency
        if (i+1) % c['epoch'] == 0 or i+1 == n:
            epoch_rows.append({'epoch': i//c['epoch'], 'accesses': sum(counts.values()), 'local_hits': epoch_hits, 'swaps': epoch_swaps, 'time_ns': epoch_time})
            counts.clear()
            epoch_hits = epoch_swaps = 0
            epoch_time = 0.0
    assert sum(hist.values()) == n
    assert abs(total - (hits*c['local_ns'] + (n-hits)*c['remote_ns'] + stall)) < max(1e-6, total*1e-10)
    def percentile(q):
        k = ceil(q*n)
        running = 0
        for x, count in sorted(hist.items()):
            running += count
            if running >= k:
                return x
    return {'accesses': n, 'local_hits': hits, 'remote_hits': n-hits, 'local_fraction': hits/n,
            'remote_fraction': (n-hits)/n, 'swaps': swaps, 'page_moves': 2*swaps,
            'migration_bytes': 2*swaps*c['page_bytes'], 'migration_stall_ns': stall,
            'total_ns': total, 'throughput_Maccess_s': n*1000/total,
            'mean_ns': total/n, 'p95_ns': percentile(.95), 'p99_ns': percentile(.99), 'max_ns': max(hist),
            'stall_fraction': stall/total}, epoch_rows, sorted(hist.items())
