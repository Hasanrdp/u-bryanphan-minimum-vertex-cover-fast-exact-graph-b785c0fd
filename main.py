#!/usr/bin/env python3
"""Exact minimum vertex cover sizes for a batch of small graphs.

The batch is the single file under /input; answers go to the matching
file under /output, one integer per graph, in input order.  Vertices
live as bits in Python integers, so neighbourhoods and deletions are
single machine-word style operations even at forty vertices.

A minimum cover is what remains after removing a maximum independent
set, and an independent set here is a clique in the complement graph.
So each connected part that is not bipartite is settled by a bitset
maximum-clique search on the complement: candidates are coloured
greedily (each colour class can add at most one vertex to a clique),
the search branches on the highest-coloured candidate first, and a
branch dies as soon as its colour bound cannot beat the best clique
already found.  A bipartite part needs no search at all: by Koenig's
theorem its minimum cover equals its maximum matching, found with
plain augmenting paths.
"""

import os


def matching_size(adj, left):
    """Maximum matching size in a bipartite part.

    ``left`` masks one colour class and ``adj`` holds every vertex's
    neighbourhood mask.  Augmenting paths are plenty at this size.
    """
    partner = {}

    def augment(v, seen):
        nbrs = adj[v]
        while nbrs:
            bit = nbrs & -nbrs
            nbrs ^= bit
            u = bit.bit_length() - 1
            if u in seen:
                continue
            seen.add(u)
            if u not in partner or augment(partner[u], seen):
                partner[u] = v
                return True
        return False

    total = 0
    rest = left
    while rest:
        bit = rest & -rest
        rest ^= bit
        if augment(bit.bit_length() - 1, set()):
            total += 1
    return total


def bipartite_left(adj, mask):
    """One colour class of the part, or None when it has an odd cycle."""
    colour = [0] * len(adj)
    left = 0
    frontier = mask & -mask
    colour[frontier.bit_length() - 1] = 1
    seen = frontier
    while frontier:
        nxt = 0
        rest = frontier
        while rest:
            bit = rest & -rest
            rest ^= bit
            v = bit.bit_length() - 1
            if colour[v] == 1:
                left |= bit
            nbrs = adj[v] & mask
            if nbrs & frontier:
                return None
            fresh = nbrs & ~seen
            f = fresh
            while f:
                b = f & -f
                f ^= b
                colour[b.bit_length() - 1] = 3 - colour[v]
            nxt |= fresh
            seen |= fresh
        frontier = nxt
    return left


def clique_cover_answer(adj, verts):
    """Minimum cover of one part, via a maximum clique of its complement.

    ``verts`` lists the part's vertices in the original numbering; the
    search renumbers them densely so masks stay small.
    """
    n = len(verts)
    if verts[-1] == n - 1:
        # The common case: one connected part spanning every vertex,
        # already numbered densely, so no renumbering is needed.
        local = adj
    else:
        pos = {v: i for i, v in enumerate(verts)}
        local = [0] * n
        for v in verts:
            mask = 0
            nbrs = adj[v]
            while nbrs:
                bit = nbrs & -nbrs
                nbrs ^= bit
                u = bit.bit_length() - 1
                if u in pos:
                    mask |= 1 << pos[u]
            local[pos[v]] = mask
    full = (1 << n) - 1
    comp = tuple(full & ~local[v] & ~(1 << v) for v in range(n))

    # A greedy independent set (sparsest vertex first) seeds the bound.
    rest = full
    best = 0
    while rest:
        pick = -1
        pick_deg = n + 1
        scan = rest
        while scan:
            bit = scan & -scan
            scan ^= bit
            v = bit.bit_length() - 1
            deg = (local[v] & rest).bit_count()
            if deg < pick_deg:
                pick_deg = deg
                pick = v
        best += 1
        rest &= ~(local[pick] | (1 << pick))
    bound = [best]

    def expand(cands, depth):
        # Greedy colouring of the complement candidates: vertices that
        # share a colour are pairwise non-adjacent there, so a clique
        # takes at most one of them and the colour number bounds what
        # this branch can still add.
        coloured = []
        uncoloured = cands
        colour = 0
        while uncoloured:
            colour += 1
            avail = uncoloured
            while avail:
                bit = avail & -avail
                v = bit.bit_length() - 1
                coloured.append((colour, v))
                uncoloured &= ~bit
                avail &= ~bit
                avail &= ~comp[v]
        for colour, v in reversed(coloured):
            if depth + colour <= bound[0]:
                return
            nxt = cands & comp[v]
            if nxt:
                expand(nxt, depth + 1)
            elif depth + 1 > bound[0]:
                bound[0] = depth + 1
            cands &= ~(1 << v)

    expand(full, 0)
    return n - bound[0]


def graph_answer(adj):
    active = 0
    for v, nbrs in enumerate(adj):
        if nbrs:
            active |= 1 << v
    answer = 0
    while active:
        seed = active & -active
        part = seed
        frontier = seed
        while frontier:
            nxt = 0
            rest = frontier
            while rest:
                bit = rest & -rest
                rest ^= bit
                nxt |= adj[bit.bit_length() - 1]
            frontier = nxt & active & ~part
            part |= frontier
        active &= ~part
        left = bipartite_left(adj, part)
        if left is not None:
            answer += matching_size(adj, left)
        else:
            verts = []
            rest = part
            while rest:
                bit = rest & -rest
                rest ^= bit
                verts.append(bit.bit_length() - 1)
            answer += clique_cover_answer(adj, verts)
    return answer


def main():
    source = None
    for name in os.listdir("/input"):
        if name.endswith(".in"):
            source = name
            break
    with open("/input/" + source, "rb") as handle:
        numbers = list(map(int, handle.read().split()))
    pos = 1
    lines = []
    for _ in range(numbers[0]):
        n = numbers[pos]
        m = numbers[pos + 1]
        pos += 2
        adj = [0] * n
        for _ in range(m):
            u = numbers[pos]
            v = numbers[pos + 1]
            pos += 2
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        lines.append(str(graph_answer(adj)))
    os.makedirs("/output", exist_ok=True)
    with open("/output/" + source[:-3] + ".out", "w", encoding="ascii",
              newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
