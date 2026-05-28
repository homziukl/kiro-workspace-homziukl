# Algorithm Complexity — Big-O Reference

## Common Complexities (best → worst)
| Notation | Name | Example | 1K items | 1M items |
|----------|------|---------|----------|----------|
| O(1) | Constant | Hash lookup, array index | 1 | 1 |
| O(log n) | Logarithmic | Binary search | 10 | 20 |
| O(n) | Linear | Linear search, iteration | 1,000 | 1,000,000 |
| O(n log n) | Linearithmic | Merge sort, heap sort | 10,000 | 20,000,000 |
| O(n²) | Quadratic | Bubble sort, nested loops | 1,000,000 | 10¹² ⚠️ |
| O(n³) | Cubic | Matrix multiplication | 10⁹ ⚠️ | 10¹⁸ ❌ |
| O(2ⁿ) | Exponential | Recursive Fibonacci | 10³⁰⁰ ❌ | ∞ ❌ |
| O(n!) | Factorial | Permutations | ∞ ❌ | ∞ ❌ |

## Sorting Algorithms
| Algorithm | Best | Average | Worst | Space | Stable |
|-----------|------|---------|-------|-------|--------|
| Bubble Sort | O(n) | O(n²) | O(n²) | O(1) | ✅ |
| Insertion Sort | O(n) | O(n²) | O(n²) | O(1) | ✅ |
| Merge Sort | O(n log n) | O(n log n) | O(n log n) | O(n) | ✅ |
| Quick Sort | O(n log n) | O(n log n) | O(n²) | O(log n) | ❌ |
| Heap Sort | O(n log n) | O(n log n) | O(n log n) | O(1) | ❌ |
| Tim Sort | O(n) | O(n log n) | O(n log n) | O(n) | ✅ |
| Counting Sort | O(n+k) | O(n+k) | O(n+k) | O(k) | ✅ |

## Data Structure Operations
| Structure | Access | Search | Insert | Delete | Space |
|-----------|--------|--------|--------|--------|-------|
| Array | O(1) | O(n) | O(n) | O(n) | O(n) |
| Linked List | O(n) | O(n) | O(1) | O(1) | O(n) |
| Stack | O(n) | O(n) | O(1) | O(1) | O(n) |
| Queue | O(n) | O(n) | O(1) | O(1) | O(n) |
| Hash Table | — | O(1)* | O(1)* | O(1)* | O(n) |
| BST | O(log n)* | O(log n)* | O(log n)* | O(log n)* | O(n) |
| Red-Black Tree | O(log n) | O(log n) | O(log n) | O(log n) | O(n) |
| B-Tree | O(log n) | O(log n) | O(log n) | O(log n) | O(n) |
| Heap | — | O(n) | O(log n) | O(log n) | O(n) |

*Average case; worst case may differ.

## Graph Algorithms
| Algorithm | Time | Space | Use |
|-----------|------|-------|-----|
| BFS | O(V+E) | O(V) | Shortest path (unweighted) |
| DFS | O(V+E) | O(V) | Cycle detection, topological sort |
| Dijkstra | O((V+E) log V) | O(V) | Shortest path (weighted, non-negative) |
| Bellman-Ford | O(VE) | O(V) | Shortest path (negative weights) |
| Floyd-Warshall | O(V³) | O(V²) | All-pairs shortest path |
| Kruskal | O(E log E) | O(V) | Minimum spanning tree |
| Prim | O((V+E) log V) | O(V) | Minimum spanning tree |

## Tips
- O(n log n) is the theoretical lower bound for comparison-based sorting
- Hash tables: O(1) average but O(n) worst case — use good hash functions
- For n < 50, O(n²) algorithms often outperform O(n log n) due to lower constants
- Space complexity matters — O(1) space algorithms preferred for large datasets
