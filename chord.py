#!/usr/bin/env python3
"""Chord DHT lookup simulation."""
import sys, hashlib
class ChordNode:
    def __init__(self,id,m=8): self.id=id; self.m=m; self.finger=[None]*m; self.data={}; self.succ=None
def hash_key(k,m=8): return int(hashlib.sha1(str(k).encode()).hexdigest(),16)%(2**m)
def build_ring(ids,m=8):
    nodes={i:ChordNode(i,m) for i in sorted(ids)}
    sorted_ids=sorted(ids)
    for i,nid in enumerate(sorted_ids):
        nodes[nid].succ=nodes[sorted_ids[(i+1)%len(sorted_ids)]]
        for k in range(m):
            target=(nid+2**k)%(2**m)
            nodes[nid].finger[k]=nodes[min(sorted_ids,key=lambda x:(x-target)%(2**m))]
    return nodes
def lookup(node,key,hops=0):
    if node.succ and (key-node.id)%(2**node.m)<=(node.succ.id-node.id)%(2**node.m):
        return node.succ,hops+1
    for i in range(node.m-1,-1,-1):
        if node.finger[i] and (node.finger[i].id-node.id)%(2**node.m)<(key-node.id)%(2**node.m):
            return lookup(node.finger[i],key,hops+1)
    return node.succ,hops+1
m=8; ids=[10,30,65,110,160,200]
nodes=build_ring(ids,m)
print(f"Chord ring (m={m}): nodes={ids}")
for key in ['apple','banana','cherry','date','elderberry']:
    h=hash_key(key,m); responsible,hops=lookup(nodes[ids[0]],h)
    print(f"  '{key}' hash={h:3d} → node {responsible.id} ({hops} hops)")
