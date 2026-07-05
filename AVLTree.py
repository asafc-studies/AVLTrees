# id1: 325115079
# name1: Maya Carmon
# username1: mayacarmon
# id2: 209276344
# name2: Asaf Chasid
# username2: asafchasid


def track_rebalance_steps(method):
    def wrapper(self, *args, **kwargs):
        self.last_rebalance_steps = 0
        return method(self, *args, **kwargs)

    return wrapper


"""A class representing a node in an AVL tree"""


class AVLNode(object):
    """Constructor, you are allowed to add more fields.

    @type key: int
    @param key: key of your node
    @type value: string
    @param value: data of your node
    """

    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.left = None
        self.right = None
        self.parent = None
        self.height = -1  # Default for virtual node. Real nodes will have height >= 0

    """returns whether self is not a virtual node 

    @rtype: bool
    @returns: False if self is a virtual node, True otherwise.
    """

    def is_real_node(self):
        return self.height > -1


"""
A class implementing an AVL tree.
"""


class AVLTree(object):
    """
    Constructor, you are allowed to add more fields.

    @type is_avl: boolean
    @param is_avl: If True then tree is AVL, otherwise it is just a "regular" binary search tree.
    """

    def __init__(self, is_avl):
        self.is_avl = is_avl

        # Single shared virtual node to save space as requested
        self.virtual = AVLNode(None, None)
        self.virtual.height = -1  # mkaing sure that a change in class init still makes sure that the virtural node returns a known value.

        self.root = self.virtual
        self.tree_size = 0
        self.last_rebalance_steps = 0

    """searches for a node in the dictionary corresponding to the key

    @type key: int
    @param key: a key to be searched
    @rtype: (AVLNode,int)
    @returns: a tuple (x, search_time) where x is the node corresponding to key (or None if not found)
    and search_time is the search time, as defined and explained in the assignment.
    """

    def search(self, key):
        if self.root is self.virtual:
            return None, 1

        curr = self.root
        search_time = 1

        while curr.is_real_node():
            if key == curr.key:
                return curr, search_time
            elif key < curr.key:
                curr = curr.left
            else:
                curr = curr.right
            search_time += 1

        return None, search_time  # Unsuccessful search

    """inserts a new node into the dictionary with corresponding key and value

    @type key: int
    @pre: key currently does not appear in the dictionary
    @param key: key of item that is to be inserted to self
    @type val: string
    @param val: the value of the item
    @rtype: (AVLNode,int,int,int)
    @returns: a 4-tuple (x, search_time, rotations, height_changes), where x is the new node
    """

    @track_rebalance_steps
    def insert(self, key, val):
        new_node = AVLNode(key, val)
        new_node.height = 0
        new_node.left = self.virtual
        new_node.right = self.virtual

        if self.root is self.virtual:
            self.root = new_node
            self.tree_size += 1
            return new_node, 1, 0, 0

        # 1. Standard BST Insertion
        parent = None
        curr = self.root
        search_time = 1

        while curr.is_real_node():
            parent = curr
            search_time += 1
            if key < curr.key:
                curr = curr.left
            else:
                curr = curr.right

        new_node.parent = parent
        if key < parent.key:
            parent.left = new_node
        else:
            parent.right = new_node

        self.tree_size += 1

        # 3. AVL Rebalancing
        rotations = 0
        height_changes = 0

        if self.is_avl:
            curr = parent
            while curr is not None and curr.is_real_node():
                self.last_rebalance_steps += 1
                old_height = curr.height
                self._update_height(curr)
                bf = self._get_balance_factor(curr)

                # Case 3.2
                if abs(bf) < 2 and curr.height == old_height:
                    break
                # Case 3.3
                elif abs(bf) < 2 and curr.height != old_height:
                    height_changes += 1
                    curr = curr.parent
                # Case 3.4
                else:
                    rotations += self._rebalance(curr)
                    break

        return new_node, search_time, rotations, height_changes

    """deletes node from the dictionary

    @type node: AVLNode
    @pre: node is a real pointer to a node in self
    """

    def delete(self, node):
        if not node or not node.is_real_node():
            return

        # Physical removal point tracker for AVL retracing
        removed_node_parent = None

        # Node has 0 or 1 real child
        if not node.left.is_real_node() or not node.right.is_real_node():
            child = node.left if node.left.is_real_node() else node.right
            removed_node_parent = node.parent
            self._replace_node(node, child)

        # Node has 2 real children
        else:
            # Find successor (leftmost child of the right subtree)
            successor = node.right
            while successor.left.is_real_node():
                successor = successor.left

            removed_node_parent = successor.parent
            if removed_node_parent == node:
                removed_node_parent = successor  # we move the immidiate child up and therefore we will rebalance and update height from the child itself

            succ_child = successor.right
            self._replace_node(
                successor, succ_child
            )  # there are no more left child for the successor, and right is virtual child

            # move successor into the node position
            successor.left = node.left
            if successor.left.is_real_node():
                successor.left.parent = successor

            successor.right = node.right
            if successor.right.is_real_node():
                successor.right.parent = successor

            self._replace_node(node, successor)
            self._update_height(successor)

        self.tree_size -= 1

        # rebalance for AVL
        if self.is_avl:
            curr = removed_node_parent
            while curr is not None and curr.is_real_node():
                self._update_height(curr)
                bf = self._get_balance_factor(curr)
                if abs(bf) > 1:
                    self._rebalance(curr)
                curr = curr.parent

    """returns a list representing dictionary 

    @rtype: list
    @returns: a list of (key, value) tuples sorted by key
    """

    def avl_to_list(self):
        result = []
        self._in_order(self.root, result)
        return result

    """returns the number of items in dictionary 

    @rtype: int
    @returns: the number of items in dictionary 
    """

    def size(self):
        return self.tree_size

    """returns the root of the tree representing the dictionary

    @rtype: AVLNode
    @returns: the root, None if the dictionary is empty
    """

    def get_root(self):
        if self.root is self.virtual:
            return None
        return self.root

    """returns the height of the tree

    @rtype: int
    @returns: the height of the tree
    """

    def get_height(self):
        if self.root is self.virtual:
            return -1
        if self.is_avl:
            return self.root.height
        else:
            return self._calc_height_iterative()

    # ==========================================
    # Helper Methods
    # ==========================================

    def _calc_height_iterative(self):
        max_h = -1
        stack = [
            (self.root, 0)
        ]  # Stack of (node, depth) pairs, because recursive calls pass python limit :(

        while stack:
            node, depth = stack.pop()
            if depth > max_h:
                max_h = depth

            if node.left.is_real_node():
                stack.append((node.left, depth + 1))
            if node.right.is_real_node():
                stack.append((node.right, depth + 1))

        return max_h

    def _replace_node(self, node_to_replace, new_node):
        """Helper to replace a node with another in the tree's structure"""
        if node_to_replace.parent is None:
            self.root = new_node
        elif (
                node_to_replace == node_to_replace.parent.left
        ):  # The old node was the left node of the parent
            node_to_replace.parent.left = new_node
        else:
            node_to_replace.parent.right = new_node
        if (
                new_node is not None and new_node.is_real_node()
        ):  # Set the parent to the new node
            new_node.parent = node_to_replace.parent

    def _update_height(self, node):
        """Updates the height of a specific node"""
        if node.is_real_node():
            node.height = max(node.left.height, node.right.height) + 1

    def _get_balance_factor(self, node):
        """Returns the balance factor (Left Height - Right Height)"""
        if not node.is_real_node():
            return 0
        return node.left.height - node.right.height

    def _rebalance(self, node):
        """Rebalances a node and returns the number of rotations"""
        bf = self._get_balance_factor(node)

        # Left-Heavy
        if bf > 1:
            left_bf = self._get_balance_factor(node.left)
            if left_bf >= 0:
                self._right_rotate(node)
                return 1  # LL: 1 rotation
            else:
                self._left_rotate(node.left)
                self._right_rotate(node)
                return 2  # LR: 2 rotations

        # Right-Heavy
        elif bf < -1:
            right_bf = self._get_balance_factor(node.right)
            if right_bf <= 0:
                self._left_rotate(node)
                return 1  # RR: 1 rotation
            else:
                self._right_rotate(node.right)
                self._left_rotate(node)
                return 2  # RL: 2 rotations

        return 0

    def _right_rotate(self, y):
        """Performs a right rotation on node y"""
        x = y.left
        y.left = x.right

        if x.right.is_real_node():
            x.right.parent = y

        x.parent = y.parent
        if y.parent is None:
            self.root = x
        elif y == y.parent.right:
            y.parent.right = x
        else:
            y.parent.left = x

        x.right = y
        y.parent = x

        self._update_height(y)
        self._update_height(x)

    def _left_rotate(self, x):
        """Performs a left rotation on node x"""
        y = x.right
        x.right = y.left

        if y.left.is_real_node():
            y.left.parent = x

        y.parent = x.parent
        if x.parent is None:
            self.root = y
        elif x == x.parent.left:
            x.parent.left = y
        else:
            x.parent.right = y

        y.left = x
        x.parent = y

        self._update_height(x)
        self._update_height(y)

    def _in_order(self, node, result):
        """Helper for In-Order walk"""
        if node.is_real_node():
            self._in_order(node.left, result)
            result.append((node.key, node.value))
            self._in_order(node.right, result)
