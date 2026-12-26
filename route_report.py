"""Build multiple candidate depot routes, calculate per-leg distance and improvement ratios, and validate that each route covers every stop exactly once."""
import math
from route_geometry import optimize, length

def base_run(data):
    cases = []
    for item in data['routes']:
        points = item['points']
        depot = item['depot']
        r = optimize(points, depot)
        route = r['route']
        legs = [{'from': a, 'to': b, 'distance': round(math.dist(points[a], points[b]), 4)} for a, b in zip(route, route[1:])]
        verified = route[0] == route[-1] == depot and len(set(route[:-1])) == len(points) and (len(route) == len(points) + 1)
        gain = round(100 * (r['initial_distance'] - r['optimized_distance']) / r['initial_distance'], 2) if r['initial_distance'] else 0
        cases.append({'id': item['id'], **r, 'legs': legs, 'improvement_percent': gain, 'verified': verified})
    return {'routes': cases, 'all_verified': all((r['verified'] for r in cases))}


from exact_tour import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
