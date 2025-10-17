# Binary Search Implementation in Python

This repository contains a Python implementation of the binary search algorithm with both iterative and recursive approaches.

## Features

- **Iterative Binary Search**: Uses a while loop to search for elements
- **Recursive Binary Search**: Uses recursion to search for elements  
- **Comprehensive Testing**: Includes test cases for various scenarios
- **Documentation**: Clear docstrings explaining functionality and complexity

## Algorithms

### Iterative Binary Search
- **Time Complexity**: O(log n)
- **Space Complexity**: O(1)
- Uses a loop to narrow down the search range

### Recursive Binary Search  
- **Time Complexity**: O(log n)
- **Space Complexity**: O(log n) due to recursion stack
- Uses function calls to divide the search space

## Usage Examples

```python
# Basic usage
sorted_array = [2, 5, 8, 12, 16, 23, 38, 45, 56, 67, 78, 89, 99]
index = binary_search_iterative(sorted_array, 23)  # Returns 5
index = binary_search_recursive(sorted_array, 56)  # Returns 8
```

## Test Cases

The implementation includes tests for:
- Normal cases with found elements
- Cases with elements not in the array
- Edge cases like empty arrays and single-element arrays
- Various array sizes and element distributions

## Running the Program

To run the binary search implementation:

```bash
python binary_search.py
```

This will execute the demonstration and test cases, showing the search results for various elements.