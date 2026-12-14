# Minimum Vertex Cover: Fast Exact Graph Kernel

[![make.fun](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/Hasanrdp/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/Hasanrdp/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

Entry for the [Minimum Vertex Cover: Fast Exact Graph Kernel](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
bounty on make.fun: given a batch of undirected graphs of up to forty
vertices, print the size of a smallest set of vertices that touches
every edge, exactly, for each graph, as fast as possible.

## How it works

`main.py` reads the batch file from `/input` and writes one integer
per graph to the matching file in `/output`. Neighbourhoods are held
as bit masks in Python integers.

Each graph is split into connected parts. A bipartite part is settled
by Koenig's theorem: its minimum vertex cover has the same size as a
maximum matching, which plain augmenting paths find quickly. Any
other part goes through a bitset maximum-clique search on the
complement graph, since a maximum independent set of the original
graph is a maximum clique of its complement and the cover is what is
left over. Candidates in that search are coloured greedily, each
colour class contributing at most one clique vertex, so the colour
number bounds every branch and prunes it once it cannot beat the best
clique found so far. A greedy independent set seeds that bound.

## Checking it

Against the kit's three public examples (the brief's sample, 64 edge
cases, and the 38-graph practice batch of random regular graphs) the
program reproduces the reference answers exactly, and it agrees with
brute-force enumeration on thousands of small random graphs.
