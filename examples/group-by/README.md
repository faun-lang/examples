# Group by

Groups purchases by who made them, and then the same purchases by how long the item's name is, with one function for both. It takes any list and any way of getting a key from an item, as long as keys can be looked up in a map.

The size is the number of purchases. It is small because Faun copies a group each time it adds to it, which is the compiler's to fix. C has no generics, so it groups the way its own `qsort` sorts: by taking the size of an item and a function that compares two of them.
