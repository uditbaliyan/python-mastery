Recursion is more of a **mindset** than a data structure. It is the foundation for Trees, Graphs, and Dynamic Programming. The secret to mastering recursion is understanding the **Base Case**, the **Recursive Step**, and how the **Call Stack** behaves.

---

## 🔄 Recursion Interview Roadmap (150 Questions)

### 🟢 Easy (The Call Stack Basics) - 50 Questions

*Focus: Understanding the base case and basic mathematical induction.*

1. Factorial of a Number
2. Fibonacci Number
3. Sum of Natural Numbers
4. Power of Two / Three / Four
5. Reverse a String using Recursion
6. Palindrome String Check
7. Binary Search (Recursive)
8. Sum of Digits of a Number
9. Count Zeros in a Number
10. Find Maximum/Minimum in an Array
11. Length of a String (Recursive)
12. Check if Array is Sorted
13. Linear Search (Recursive)
14. Print 1 to N and N to 1
15. Decimal to Binary Conversion
16. GCD of Two Numbers (Euclidean)
17. Tower of Hanoi (Basics)
18. Reverse a Stack using Recursion
19. Delete Middle Element of a Stack
20. Sort a Stack using Recursion
21. Sort an Array using Recursion
22. Power Function ($a^b$)
23. Product of two numbers using recursion
24. First Uppercase Letter in a String
25. Balanced Parentheses Check
26. Remove all Adjacent Duplicates
27. Count Consonants in a String
28. Binary Tree Inorder/Preorder/Postorder
29. Range Sum of BST
30. Merge Two Sorted Lists (Recursive)
31. Reverse Linked List (Recursive)
32. Search in a BST
33. Leaf-Similar Trees
34. Find the K-th Character in String Game I
35. Calculate length of a linked list
36. Print a linked list in reverse order
37. Find the value of $nCr$
38. Recursive Selection Sort
39. Recursive Bubble Sort
40. Find the middle of a linked list (Recursive)
41. Count leaf nodes in a tree
42. Minimum depth of a binary tree
43. Path Sum (Basic)
44. Same Tree
45. Invert Binary Tree
46. Flatten a multilevel doubly linked list
47. Remove Linked List Elements (Recursive)
48. Swap Nodes in Pairs (Recursive)
49. Find the winner of a circular game (Josephus)
50. Generate all valid subsets (Basic)

---

### 🟡 Medium (Backtracking & Decision Trees) - 70 Questions

*Focus: Exploration of state space, "Choice, Constraint, and Goal".*

51. Letter Combinations of a Phone Number
52. Generate Parentheses
53. Permutations I & II
54. Subsets I & II
55. Combination Sum I, II, & III
56. Word Search
57. Palindrome Partitioning
58. Restore IP Addresses
59. Beautiful Arrangement
60. Binary Watch
61. Target Sum
62. Partition to K Equal Sum Subsets
63. Path Sum II
64. Unique Paths I & II
65. Decode String
66. Different Ways to Add Parentheses
67. Find Kth Bit in Nth Binary String
68. Count Good Numbers
69. Elimination Game
70. Predict the Winner (Minimax)
71. Flood Fill
72. Number of Islands (DFS)
73. All Paths From Source to Target
74. Pacific Atlantic Water Flow
75. Minesweeper (Recursive reveal)
76. Flatten Nested List Iterator
77. Construct Binary Tree from Preorder/Inorder
78. Path with Maximum Gold
79. Maximum Length of a Concatenated String with Unique Characters
80. Split a String Into the Max Number of Unique Substrings
81. Non-decreasing Subsequences
82. Matchsticks to Square
83. Word Break
84. Partition equal subset sum
85. Josephus Problem (General)
86. Gray Code Generation
87. K-th Symbol in Grammar
88. Lexicographical Numbers (DFS)
89. Longest Univalue Path
90. Distributed Coins in Binary Tree
91. Count Nodes with Highest Score
92. Find all possible recipes from supplies
93. Find Eventual Safe States
94. Number of Enclaves
95. Smallest String With Swaps (DFS)
96. Reconstruct Itinerary
97. Sum of All Subset XOR Totals
98. Letter Case Permutation
99. Coloring A Border
100. Expression Add Operators (Medium variants)
101. Nested List Weight Sum
102. Find elements in a contaminated binary tree
103. Binary Tree Tilt (Recursive state update)
104. Maximum Difference Between Node and Ancestor
105. Pseudo-Palindromic Paths in a Binary Tree
106. Closest Leaf in a Binary Tree
107. Construct Quad Tree
108. All Nodes Distance K in Binary Tree
109. Most Frequent Subtree Sum
110. Delete Nodes And Return Forest
111. Smallest Subtree with all the Deepest Nodes
112. Flip Equivalent Binary Trees
113. Binary Tree Pruning
114. Longest ZigZag Path in a Binary Tree
115. Minimum Distance Between BST Nodes
116. Count Univalue Subtrees
117. Find Distance in a Binary Tree
118. Check if a string is a valid sequence from root to leaves
119. Range Sum of Sorted Subarray Sums
120. Sequential Digits

---

### 🔴 Hard (Advanced Backtracking & DP) - 30 Questions

*Focus: Pruning, Memoization, and Hard Constraints.*

121. N-Queens I & II
122. Sudoku Solver
123. Word Search II
124. Basic Calculator (Recursive parsing)
125. Wildcard Matching
126. Regular Expression Matching
127. Scramble String
128. Optimal Account Settlement
129. Robot Room Cleaner
130. 24 Game
131. Remove Invalid Parentheses
132. Number of Squareful Arrays
133. Verbal Arithmetic Puzzle
134. Unique Paths III
135. Find Minimum Time to Finish All Jobs
136. Distribute Repeating Integers
137. Stickers to Spell Word
138. Smallest Sufficient Team
139. Word Ladder II
140. Palindrome Partitioning IV
141. K-th Smallest Instructions
142. Maximize Score After N Operations
143. Paths in Matrix Whose Sum is Divisible by K
144. Find All Good Strings
145. Minimum Cost to Hire K Workers
146. Binary Tree Maximum Path Sum
147. Recover a Tree From Preorder Traversal
148. Construct Binary Tree from Preorder and Postorder
149. Tiling a Rectangle with the Fewest Squares
150. Solving Cryptarithmetic Puzzles

---

### 💡 The Backtracking Template

Almost all medium-to-hard recursion problems follow this pattern:

```python
def backtrack(state):
    if is_goal(state):
        add_to_results(state)
        return

    for choice in remaining_choices:
        if is_valid(choice):
            make_choice(choice)      # Choose
            backtrack(state)         # Explore
            undo_choice(choice)      # Backtrack

```

**Would you like to finish the series with Dynamic Programming (DP) or Bit Manipulation?**
