# Calculator

Works out a sum on each line, such as `2 * (3 + 4)`, with the usual order of operations. It is a whole parser in miniature: each rule of the arithmetic is a function that returns a value and the text after it.

The size is the number of sums. One in a hundred is malformed, and prints `error`.
