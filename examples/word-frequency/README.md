# Word frequency

Counts the words of a text, ignoring case, and prints the twenty most frequent. It measures strings, a map keyed by them, and a sort.

The size is the number of words in the generated text, where a few words are very common and most are rare, as in real writing. C reads a character at a time and keeps only the words it has counted. The others read the whole text first, which shows in their memory.
