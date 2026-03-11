#!/usr/bin/env python3
"""Chord DHT — distributed hash table with consistent hashing ring."""
import sys, hashlib, json

class ChordNode:
    def __init__(self, id, m=8):
        self.id = id; self.m = m; self.finger = [None]*m
        self.predecessor = None; self.data = {}
    def in_range(self, x, a, b):
        if a < b: return a < x <= b
        return x > a or x <= b
    def find_successor(self, id):
        if self.predecessor and self.in_range(id, self.predecessor.id, self.id):
            return self
        for i in range(self.m-1, -1, -1):
            if self.finger[i] and self.in_range(self.finger[i].id, self.id, id):
                return self.finger[i].find_successor(id)
        return self.finger[0] if self.finger[0] else self

class ChordRing:
    def __init__(self, m=8):
        self.m = m; self.nodes = []
    def hash_key(self, key):
        return int(hashlib.sha1(key.encode()).hexdigest(), 16) % (2**self.m)
    def add_node(self, id):
        n = ChordNode(id % (2**self.m), self.m)
        self.nodes.append(n)
        self.nodes.sort(key=lambda x: x.id)
        self._fix()
        return n
    def _fix(self):
        for i, n in enumerate(self.nodes):
            n.predecessor = self.nodes[(i-1) % len(self.nodes)]
            for j in range(self.m):
                target = (n.id + 2**j) % (2**self.m)
                n.finger[j] = min(self.nodes, key=lambda x: (x.id - target) % (2**self.m))
    def put(self, key, value):
        node = self.nodes[0].find_successor(self.hash_key(key))
        node.data[key] = value
        return node.id
    def get(self, key):
        node = self.nodes[0].find_successor(self.hash_key(key))
        return node.data.get(key), node.id

if __name__ == "__main__":
    ring = ChordRing(m=8)
    for i in [0, 32, 64, 128, 192]:
        ring.add_node(i)
    for k in ["hello", "world", "foo", "bar", "test", "chord", "dht"]:
        nid = ring.put(k, f"value_{k}")
        print(f"PUT {k!r} -> node {nid}")
    for k in ["hello", "world", "missing"]:
        v, nid = ring.get(k)
        print(f"GET {k!r} -> {v} (node {nid})")
    print(f"\nRing: {len(ring.nodes)} nodes, {sum(len(n.data) for n in ring.nodes)} keys")
    for n in ring.nodes:
        print(f"  Node {n.id}: {len(n.data)} keys {list(n.data.keys())}")
