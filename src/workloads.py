"""Deterministic synthetic page references; each phase has a disjoint hot set."""
import random

def generate(cfg, workload, seed):
    rng = random.Random(seed)
    n, h = cfg['pages'], cfg['hot_pages']
    starts = [128, 160, 192, 224]  # all default hot sets start remote
    length = {'stable': cfg['accesses'], 'phase': cfg['phase_length'],
              'rapid': cfg['rapid_length']}[workload]
    for i in range(cfg['accesses']):
        phase = (i // length) % len(starts)
        start = starts[phase]
        hot = rng.random() < cfg['hot_probability']
        if hot:
            page = start + rng.randrange(h)
        else:
            page = rng.randrange(n-h)
            if page >= start:
                page += h
        yield page
