Hashing (Hash Tables/Maps/Sets) is the "efficiency cheat code" of DSA. It’s what allows us to turn $O(n)$ searches into $O(1)$ lookups. In interviews, hashing is often the secondary data structure used to optimize a primary one (like an array or string).

---

## 🔑 Hashing Interview Roadmap (150 Questions)

### 🟢 Easy (The Frequency & Map Basics) - 50 Questions

*Focus: Frequency counting, tracking unique elements, and simple mapping.*

1. Two Sum
2. Contains Duplicate
3. Contains Duplicate II
4. Valid Anagram
5. Intersection of Two Arrays
6. Intersection of Two Arrays II
7. Unique Number of Occurrences
8. First Unique Character in a String
9. Find the Difference
10. Isomorphic Strings
11. Word Pattern
12. Happy Number
13. Distribute Candies
14. Keyboard Row
15. Set Mismatch
16. Uncommon Words from Two Sentences
17. Verifying an Alien Dictionary
18. N-Repeated Element in Size 2N Array
19. Occurrences After Bigram
20. Find Words That Can Be Formed by Characters
21. Rank Transform of an Array
22. How Many Numbers Are Smaller Than the Current Number
23. Find Lucky Integer in an Array
24. Destination City
25. Path Crossing
26. Make Two Arrays Equal by Reversing Sub-arrays
27. Number of Good Pairs
28. Count Items Matching a Rule
29. Rings and Rods
30. Count Common Words With One Occurrence
31. Find All Numbers Disappeared in an Array (Hash approach)
32. Find the Duplicate Number (Hash approach)
33. Check if All Characters Have Equal Number of Occurrences
34. Find Smallest Letter Greater Than Target
35. Largest Positive Integer That Exists With Its Negative
36. Sum of Unique Elements
37. Find Players With Zero or One Losses
38. Minimum Number of Pushes to Type Word I
39. Divide Array Into Equal Pairs
40. Sort Array by Increasing Frequency
41. Find result of an array after removing Anagrams
42. Intersection of Multiple Arrays
43. Counting Elements
44. Largest Substring Between Two Equal Characters
45. Redistribute Characters to Make All Strings Equal
46. Most Frequent Number Following Key In an Array
47. Percentage of Letter in String
48. Decode the Message
49. First Letter to Appear Twice
50. Repeated Character Match

---

### 🟡 Medium (The Logic Optimizers) - 70 Questions

*Focus: Subarray sums, Sliding Windows with Maps, and Custom Object Hashing.*

51. Group Anagrams
52. 4Sum
53. 4Sum II
54. Top K Frequent Elements
55. Longest Substring Without Repeating Characters
56. Longest Consecutive Sequence
57. Subarray Sum Equals K
58. Subarray Sums Divisible by K
59. Continuous Subarray Sum
60. Count Number of Nice Subarrays
61. Binary Subarrays With Sum
62. Sort Characters By Frequency
63. Find All Anagrams in a String
64. Permutation in String
65. Fruit Into Baskets
66. Minimum Window Substring (Intermediate logic)
67. Longest Substring with At Most K Distinct Characters
68. Custom Sort String
69. Repeated DNA Sequences
70. Brick Wall
71. Least Number of Unique Integers after K Removals
72. Find All Duplicates in an Array (Hash approach)
73. H-Index
74. Valid Sudoku
75. Insert Delete GetRandom O(1)
76. Insert Delete GetRandom O(1) - Duplicates allowed
77. Map Sum Pairs
78. Replace Words (Trie/Hash)
79. Encode and Decode TinyURL
80. Design Twitter (Complex Hashing)
81. Design Authentication Manager
82. Hand of Straights
83. Rabbit in Forest
84. Maximum Erasure Value
85. Find All Lonely Numbers in the Array
86. Minimum Operations to Reduce X to Zero
87. Frequency of the Most Frequent Element
88. Tuple with Same Product
89. Pairs of Songs With Total Durations Divisible by 60
90. Bulls and Cows
91. Fraction to Recurring Decimal
92. Sparse Matrix Multiplication
93. Group Shifted Strings
94. Maximum Number of Occurrences of a Substring
95. Number of Pairs of Interchangeable Rectangles
96. Smallest Subsequence of Distinct Characters
97. Find the Student that Will Replace the Chalk
98. Find and Replace Pattern
99. My Calendar I (TreeMap/HashMap)
100. Range Sum Query 2D - Mutable (Hashing approach)
101. Grid Illumination
102. Alphabet Board Path
103. Sentence Similarity II
104. Linked List Components (Hash Set for O(1) lookup)
105. Copy List with Random Pointer (Hashing for node mapping)
106. Flatten a Multilevel Doubly Linked List (Hash approach)
107. All Elements in Two Binary Search Trees
108. Binary Tree Vertical Order Traversal
109. Find Duplicate Subtrees
110. Subtree of Another Tree
111. Construct Binary Tree from String
112. Smallest Common Region
113. Analyze User Website Visit Pattern
114. Time Based Key-Value Store
115. Snapshot Array
116. LRU Cache (Hash Map + DLL)
117. LFU Cache
118. Detect Squares
119. Number of Distant Indices in an Array
120. Optimal Partition of String

---

### 🔴 Hard (Collision & Advanced Systems) - 30 Questions

*Focus: Rolling hashes, Hard Sliding Windows, and Optimization.*

121. Longest Duplicate Substring (Rolling Hash / Rabin-Karp)
122. Longest Chunked Palindrome Decomposition
123. Minimum Window Substring
124. Subarrays with K Different Integers
125. Palindrome Pairs
126. Max Points on a Line
127. First Missing Positive (In-place Hashing)
128. Word Ladder
129. Word Ladder II
130. Concatenated Words
131. Prefix and Suffix Search
132. All-O`one Data Structure
133. Design Search Autocomplete System
134. Number of Valid Words for Each Puzzle
135. Text Justification (Hashing for spacing optimization)
136. Maximize Grid Happiness
137. Smallest Range Covering Elements from K Lists
138. Distinct Echo Substrings
139. Minimum Possible Integer After at Most K Adjacent Swaps On Digits
140. Count Different Palindromic Subsequences
141. String Compression II
142. Minimum Window Subsequence
143. Substring with Concatenation of All Words
144. Number of Distinct Substrings in a String
145. Distinct Subsequences II
146. K-Empty Slots
147. Data Stream as Disjoint Intervals
148. Range Module
149. Falling Squares
150. Recover the Array From Shortest Subarrays

---

### 💡 The Hashing Trade-off

The most important thing to remember in interviews is **Space-Time Complexity**. Hashing almost always buys you **Time** ($O(1)$) by spending **Space** ($O(n)$). When an interviewer asks "Can you do this in $O(1)$ extra space?", they are usually asking you to find a way to avoid using a Hash Map!

**Would you like to explore Trees and Heaps next, or should we dive into Recursion and Backtracking?**
