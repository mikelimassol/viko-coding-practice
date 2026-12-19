A shop keeps its product catalog as a tree, so that it can find a product quickly: at each node, it goes left for lower product numbers and right for the others. After a crash, the shop wants to know whether the catalog can still be trusted.

## Your task

`catalog` is the root of the tree. Return `True` if the whole tree follows these rules, and `False` if not. For **every node**:

- all numbers in its **left part**, at any depth, must be **lower** than its own number;
- all numbers in its **right part**, at any depth, must be **equal to it or higher**.

An empty catalog is `None`, and nothing is wrong with it.
