import argparse
import json
import math
from pathlib import Path

def length(route, points):
    return sum((math.dist(points[a], points[b]) for a, b in zip(route, route[1:])))

def optimize(points, depot):
    if depot not in points:
        raise ValueError('Unknown depot')
    remaining = set(points) - {depot}
    route = [depot]
    while remaining:
        nxt = min(remaining, key=lambda k: (math.dist(points[route[-1]], points[k]), k))
        route.append(nxt)
        remaining.remove(nxt)
    route.append(depot)
    before = length(route, points)
    improved = True
    while improved:
        improved = False
        for i in range(1, len(route) - 2):
            for j in range(i + 1, len(route) - 1):
                trial = route[:i] + route[i:j + 1][::-1] + route[j + 1:]
                if length(trial, points) + 1e-09 < length(route, points):
                    route = trial
                    improved = True
    return {'route': route, 'initial_distance': round(before, 4), 'optimized_distance': round(length(route, points), 4)}
if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('stops', type=Path)
    p.add_argument('--depot', default='depot')
    a = p.parse_args()
    print(json.dumps(optimize(json.loads(a.stops.read_text()), a.depot), indent=2))
