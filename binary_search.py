def binary_search_iterative(arr, target):
    """
    Perform binary search on a sorted array using iterative approach.
    
    Args:
        arr (list): A sorted list of elements
        target: The element to search for
        
    Returns:
        int: Index of target element if found, -1 if not found
        
    Time Complexity: O(log n)
    Space Complexity: O(1)
    """
    left = 0
    right = len(arr) - 1
    
    while left <= right:
        # Calculate middle index (avoiding potential overflow)
        mid = left + (right - left) // 2
        
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
            
    return -1  # Target not found


def binary_search_recursive(arr, target, left=0, right=None):
    """
    Perform binary search on a sorted array using recursive approach.
    
    Args:
        arr (list): A sorted list of elements
        target: The element to search for
        left (int): Left boundary of search range
        right (int): Right boundary of search range
        
    Returns:
        int: Index of target element if found, -1 if not found
        
    Time Complexity: O(log n)
    Space Complexity: O(log n) due to recursion stack
    """
    if right is None:
        right = len(arr) - 1
    
    # Base case: element not found
    if left > right:
        return -1
    
    # Calculate middle index
    mid = left + (right - left) // 2
    
    if arr[mid] == target:
        return mid
    elif arr[mid] < target:
        return binary_search_recursive(arr, target, mid + 1, right)
    else:
        return binary_search_recursive(arr, target, left, mid - 1)


def test_binary_search():
    """Test the binary search implementations with various test cases."""
    
    # Test data - sorted arrays
    test_arrays = [
        [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
        [2, 4, 6, 8, 10, 12, 14, 16, 18, 20],
        [1],
        [],
        [5, 10, 15, 20, 25, 30, 35, 40, 45, 50]
    ]
    
    # Test targets
    test_targets = [1, 5, 10, 15, 25, 50, 0, 100, -1]
    
    print("Binary Search Test Results")
    print("=" * 40)
    
    for i, arr in enumerate(test_arrays):
        print(f"\nTest Array {i + 1}: {arr}")
        
        for target in test_targets:
            # Test iterative version
            result_iter = binary_search_iterative(arr, target)
            
            # Test recursive version
            result_rec = binary_search_recursive(arr, target)
            
            # Verify both methods give same result
            assert result_iter == result_rec, f"Inconsistent results for target {target}"
            
            if result_iter != -1:
                print(f"  Target {target}: Found at index {result_iter}")
            else:
                print(f"  Target {target}: Not found")


def main():
    """Main function to demonstrate binary search."""
    
    # Example usage
    sorted_array = [2, 5, 8, 12, 16, 23, 38, 45, 56, 67, 78, 89, 99]
    
    print("Binary Search Implementation")
    print("=" * 30)
    print(f"Array: {sorted_array}")
    print()
    
    # Test searching for various elements
    search_elements = [23, 56, 1, 99, 50]
    
    for element in search_elements:
        # Using iterative approach
        index = binary_search_iterative(sorted_array, element)
        if index != -1:
            print(f"Element {element} found at index {index}")
        else:
            print(f"Element {element} not found in array")
    
    print("\nRunning comprehensive tests...")
    test_binary_search()
    
    print("\n" + "=" * 40)
    print("Binary search implementation complete!")


if __name__ == "__main__":
    main()