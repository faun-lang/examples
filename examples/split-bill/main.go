// Split a bill: divide bills in cents between people, losing none.
package main

import (
	"bufio"
	"fmt"
	"log"
	"os"
	"strconv"
	"strings"
)

func money(cents uint64) string {
	return fmt.Sprintf("%d.%02d", cents/100, cents%100)
}

func split(cents, people uint64) string {
	if people == 0 {
		return "nobody to pay"
	}
	share, more := cents/people, cents%people
	if more == 0 {
		return fmt.Sprintf("%d x %s", people, money(share))
	}
	return fmt.Sprintf("%d x %s, %d x %s", more, money(share+1), people-more, money(share))
}

func answer(line string) string {
	first, second, _ := strings.Cut(line, " ")
	cents, err := strconv.ParseUint(first, 10, 64)
	if err != nil {
		return "not a bill"
	}
	people, err := strconv.ParseUint(second, 10, 64)
	if err != nil {
		return "not a bill"
	}
	return money(cents) + ": " + split(cents, people)
}

func main() {
	output := bufio.NewWriter(os.Stdout)
	lines := bufio.NewScanner(os.Stdin)
	for lines.Scan() {
		fmt.Fprintln(output, answer(lines.Text()))
	}
	if err := lines.Err(); err != nil {
		log.Fatal(err)
	}
	if err := output.Flush(); err != nil {
		log.Fatal(err)
	}
}
