"""Held-Karp dynamic programming optimal tour with heuristic gap."""

from itertools import combinations
from math import dist

def exact(points,depot):
    nodes=sorted(k for k in points if k!=depot)
    if len(nodes)>12: raise ValueError("Exact solver limited to 12 stops")
    if not nodes: return 0,[depot,depot]
    dp={}
    for i,name in enumerate(nodes): dp[(1<<i,i)]=(dist(points[depot],points[name]),[depot,name])
    for size in range(2,len(nodes)+1):
        for group in combinations(range(len(nodes)),size):
            mask=sum(1<<i for i in group)
            for end in group:
                old=mask^(1<<end)
                cost,path=min((dp[(old,start)][0]+dist(points[nodes[start]],points[nodes[end]]),dp[(old,start)][1])
                              for start in group if start!=end)
                dp[(mask,end)]=(cost,path+[nodes[end]])
    mask=(1<<len(nodes))-1
    cost,path=min((dp[(mask,i)][0]+dist(points[node],points[depot]),dp[(mask,i)][1]) for i,node in enumerate(nodes))
    return cost,path+[depot]

def analyze(data):
    rows=[]
    for item in data["routes"]:
        cost,path=exact(item["points"],item["depot"])
        rows.append({"id":item["id"],"distance":round(cost,6),"tour":path})
    return {"optimal_tours":rows}
