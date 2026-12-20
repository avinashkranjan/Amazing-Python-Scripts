# -*- coding: utf-8 -*-
"""
Author: Himanshu Agarwal
Github: himanshu-03 (http://github.com/himanshu-03)
LinkedIn: agarwal-himanshu (https://linkedin.com/in/agarwal-himanshu)

# Quick Sort
"""


def quicksort(a, start, end):
    if start >= end:
        return

    i = start
    j = end
    pivot = start
    pivot_value = a[pivot]

    while i <= j:
        while i <= j and a[i] < pivot_value:
            i += 1

        while i <= j and a[j] > pivot_value:
            j -= 1

        if i <= j:
            a[i], a[j] = a[j], a[i]
            i += 1
            j -= 1

    if i < end:
        quicksort(a, i, end)

    if j > start:
        quicksort(a, start, j)

a = []
size = int(input('Enter size of array: '))
print('')
for i in range(size):
    data = int(input('Enter element: '))
    a.append(data)
print('')
print('Elements are: ', a)

quicksort(a, 0, len(a)-1)
print('After sorting elements are: ', a)