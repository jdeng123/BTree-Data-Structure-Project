from __future__ import annotations
import json
from typing import List

# Node Class.
# You may make minor modifications.
class Node():
    def  __init__(self,
                  keys     : List[int]  = None,
                  children : List[Node] = None,
                  parent   : Node = None):
        self.keys     = keys if keys is not None else []
        self.children = children if children is not None else []
        self.parent   = parent

# DO NOT MODIFY THIS CLASS DEFINITION.
class Btree():
    def  __init__(self,
                  m    : int  = None,
                  root : Node = None):
        self.m    = m   
        self.root = None

    # DO NOT MODIFY THIS CLASS METHOD.
    def dump(self) -> str:
        def _to_dict(node) -> dict:
            return {
                "k": node.keys,
                "c": [(_to_dict(child) if child is not None else None) for child in node.children]
            }
        if self.root == None:
            dict_repr = {}
        else:
            dict_repr = _to_dict(self.root)
        return json.dumps(dict_repr,indent=2)

    # Insert.
    def insert(self, key: int):
        if self.root is None:
            self.root = Node(keys = [key], children=[None] * 1)
            return
                
        leaf = self._find_leaf(self.root, key)

        self._insert_into_node(leaf, key)

        if len(leaf.keys) >= self.m:
            self._fix_overflow(leaf) 

    def _find_leaf(self, node: Node, key: int) -> Node:
        if node is None:
            return None
        
        if len(node.children) == 0 or all(c is None for c in node.children):
            return node
        
        for i, k in enumerate(node.keys):
            if key < k:
                if i < len(node.children) and node.children[i] is not None:
                    return self._find_leaf(node.children[i], key)
                else:
                    return node

        if len(node.children) > 0 and node.children[-1] is not None:
            return self._find_leaf(node.children[-1], key)
        
        return node
    
    
    def _insert_into_node(self, node: Node, key: int) -> None:        
        node.keys.append(key)
        node.keys.sort()
        
        if len(node.children) == 0 or all(c is None for c in node.children):
            node.children = [None] * (len(node.keys) + 1)
        else:
            while len(node.children) < len(node.keys) + 1:
               node.children.append(None)


    def _fix_overflow(self, node: Node) -> None:
        while len(node.keys) >= self.m:
            parent = node.parent
       
            if parent is None:
                self._split_root(node)
                return
        
            idx = parent.children.index(node)

            left_idx = self._find_left_sibling_with_space_index(parent, idx)
            if left_idx is not None:
                for k in range(idx, left_idx, -1):               # sequence of left rotations
                    self._rotate_left_index(parent, k)
                if len(node.keys) < self.m:
                    return
                else:
                    continue            

            right_idx = self._find_right_sibling_with_space_index(parent, idx)

            if right_idx is not None:
                for k in range(idx + 1, right_idx + 1):          # sequence of right rotations
                  self._rotate_right_index(parent, k)
                if len(node.keys) < self.m:
                    return
                else:
                    continue          

            self._split(node)
            node = parent


    def _find_left_sibling_with_space_index(self, parent: Node, start_idx: int): 
        for i in range(start_idx - 1, -1, -1):
            if len(parent.children[i].keys) < (self.m - 1):
                return i
        return None


    def _find_right_sibling_with_space_index(self, parent: Node, start_idx: int): 
        for i in range(start_idx + 1, len(parent.children)):
            if len(parent.children[i].keys) < (self.m - 1):
                return i
        return None
    

    def _rotate_left_index(self, parent: Node, k: int) -> None: 
        L = parent.children[k - 1]
        R = parent.children[k]
        sep = parent.keys[k - 1]
        L.keys.append(sep)
        L.keys.sort()
        moved_key = R.keys.pop(0)
        parent.keys[k - 1] = moved_key
        if len(R.children) > 0:
            moved_child = R.children.pop(0)
            L.children.append(moved_child)
            if moved_child is not None:
                moved_child.parent = L


    def _rotate_right_index(self, parent: Node, k: int) -> None: 
        L = parent.children[k - 1]
        R = parent.children[k]
        sep = parent.keys[k - 1]
        R.keys.insert(0, sep)
        R.keys.sort()
        moved_key = L.keys.pop()
        parent.keys[k - 1] = moved_key
        if len(L.children) > 0:
            moved_child = L.children.pop()
            R.children.insert(0, moved_child)
            if moved_child is not None:
                moved_child.parent = R

    def _split(self, node: Node) -> None:                       
        parent = node.parent
        mid = (len(node.keys) - 1) // 2
        median = node.keys[mid]

        left_keys = node.keys[:mid]
        right_keys = node.keys[mid + 1:]

        left = Node(keys=left_keys, parent=parent)
        right = Node(keys=right_keys, parent=parent)      


        if len(node.children) > 0:                          
            left.children = node.children[:mid + 1]
            right.children = node.children[mid + 1:]
            for c in left.children:
                if c is not None:
                    c.parent = left
            for c in right.children:
                if c is not None:
                    c.parent = right
        else:
            left.children = [None] * (len(left.keys) + 1)
            right.children = [None] * (len(right.keys) + 1)

        if parent is None:                                   
            self.root = Node(keys=[median], children=[left, right])
            left.parent = self.root
            right.parent = self.root
            return

        idx = parent.children.index(node)
        parent.children.pop(idx)

        parent.children.insert(idx, left)
        parent.children.insert(idx + 1, right)
        left.parent = parent
        right.parent = parent

        parent.keys.insert(idx, median)

        for child in [left, right]:
            while len(child.children) < len(child.keys) + 1:
                child.children.append(None)


    def _split_root(self, node: Node) -> None:                  
        mid = (len(node.keys) - 1)// 2
        median = node.keys[mid]

        left = Node(keys=node.keys[:mid], parent=None)
        right = Node(keys=node.keys[mid + 1:], parent=None)

     

        if len(node.children) > 0:                              
            left.children = node.children[:mid + 1]
            right.children = node.children[mid + 1:]
            for c in left.children:
                if c is not None:
                    c.parent = left
            for c in right.children:
                if c is not None:
                    c.parent = right
        else:
            left.children = [None] * (len(left.keys) + 1)
            right.children = [None] * (len(right.keys) + 1)

        self.root = Node(keys=[median], children=[left, right])
        left.parent = self.root
        right.parent = self.root

        for child in [left, right]:
            while len(child.children) < len(child.keys) + 1:
                child.children.append(None)

  

    # Delete.
    def delete(self, key: int):
        node = self.root

        while node is not None:
            if key in node.keys:
              break
            i = 0
            while i < len(node.keys) and key >= node.keys[i]:
                 i += 1
            node = node.children[i]

        if node is None:
           return
        
        if len(node.children) > 0 and any(c is not None for c in node.children):
             idx = node.keys.index(key)
       
             succ_node = node.children[idx + 1]
             while succ_node is not None and any(c is not None for c in succ_node.children):
                succ_node = succ_node.children[0]
             successor = succ_node.keys[0]
             node.keys[idx] = successor
           
             node = succ_node
             key = successor

        node.keys.remove(key)

        self._fix_underflow(node)

#------ fix the null of the children ----------
        stack = [self.root]
        while stack:
            node = stack.pop()
            if node is None:
                continue
            
            while len(node.children) < len(node.keys) + 1:
                node.children.append(None)
            while len(node.children) > len(node.keys) + 1:
                node.children.pop()
            
            for child in node.children:
                if child is not None:
                    stack.append(child)



    def _fix_underflow(self, node: Node):
        while node is not None and len(node.keys) < (self.m - 1)//2:
            parent = node.parent
            if parent is None:
                
                if len(node.keys) == 0 and len(node.children) > 0:
                    self.root = node.children[0]
                    self.root.parent = None
                return

            idx = parent.children.index(node)

            for i in range(idx - 1, -1, -1):
                left = parent.children[i]
                if len(left.keys) > (self.m - 1)//2:
                    
                    for k in range(i, idx):
                        self._rotate_right_index(parent, k + 1)
                    node = parent.children[idx]
                    break
            else:
                for i in range(idx + 1, len(parent.children)):
                    right = parent.children[i]
                    if len(right.keys) > (self.m - 1)//2:
                        
                        for k in range(i, idx, -1):
                            self._rotate_left_index(parent, k)
                        node = parent.children[idx] 
                        break
                else:
                    if idx > 0:
                        left = parent.children[idx - 1]
                        self._merge_nodes(left, node)
                        node = parent
                        continue
                
                    if idx < len(parent.children) - 1:
                        right = parent.children[idx + 1]
                        self._merge_nodes(node, right)
                        node = parent
                        continue
            break


    def _merge_nodes(self, left: Node, right: Node):
        parent = left.parent
        idx = parent.children.index(right)
        sep_key = parent.keys.pop(idx - 1 if idx > 0 else 0)
        left.keys.append(sep_key)
        left.keys.extend(right.keys)
        left.children = [c for c in left.children if c is not None] + \
                        [c for c in right.children if c is not None]  


        parent.children.remove(right)

        for c in left.children:
            if c is not None:
                c.parent = left


    # Search
    def search(self,key) -> str:
        indices = []
        node = self.root

        while node is not None:
            if key in node.keys:
                return indices       
       
            i = 0
            while i < len(node.keys) and key >= node.keys[i]:
                i += 1
        
            indices.append(i)
            node = node.children[i]  
