// Word frequency: count the words of a text, and print the most frequent.
package main

import (
	"bytes"
	"cmp"
	"fmt"
	"io"
	"log"
	"os"
	"slices"
	"strings"
)

func notLetter(r rune) bool {
	return (r < 'a' || r > 'z') && (r < 'A' || r > 'Z')
}

func main() {
	text, err := io.ReadAll(os.Stdin)
	if err != nil {
		log.Fatal(err)
	}

	counts := make(map[string]uint32)
	for word := range bytes.FieldsFuncSeq(text, notLetter) {
		counts[strings.ToLower(string(word))]++
	}

	type entry struct {
		word  string
		count uint32
	}
	entries := make([]entry, 0, len(counts))
	for word, count := range counts {
		entries = append(entries, entry{word, count})
	}
	slices.SortFunc(entries, func(a, b entry) int {
		return cmp.Or(cmp.Compare(b.count, a.count), cmp.Compare(a.word, b.word))
	})
	fmt.Printf("%d words\n", len(entries))
	for _, e := range entries[:min(20, len(entries))] {
		fmt.Printf("%d\t%s\n", e.count, e.word)
	}
}
