from route_geometry import optimize
points = {'depot': [0, 0], 'A': [0, 2], 'B': [2, 2], 'C': [2, 0]}
r = optimize(points, 'depot')
assert r['route'][0] == r['route'][-1] == 'depot'
assert set(r['route']) == set(points)
assert r['optimized_distance'] == 8
assert r['optimized_distance'] <= r['initial_distance']
print('4 checks passed')
