// Calculator: work out a sum a line, such as `2 * (3 + 4)`.
package main

import (
	"bufio"
	"errors"
	"fmt"
	"log"
	"os"
	"strings"
)

var errMalformed = errors.New("malformed sum")

type parser struct {
	text string
}

func (p *parser) accept(c byte) bool {
	p.text = strings.TrimLeft(p.text, " ")
	if p.text == "" || p.text[0] != c {
		return false
	}
	p.text = p.text[1:]
	return true
}

func (p *parser) sum() (int64, error) {
	total, err := p.product()
	for err == nil {
		var next int64
		switch {
		case p.accept('+'):
			next, err = p.product()
			total += next
		case p.accept('-'):
			next, err = p.product()
			total -= next
		default:
			return total, nil
		}
	}
	return 0, err
}

func (p *parser) product() (int64, error) {
	total, err := p.atom()
	for err == nil && p.accept('*') {
		var next int64
		next, err = p.atom()
		total *= next
	}
	return total, err
}

func (p *parser) atom() (int64, error) {
	if p.accept('(') {
		value, err := p.sum()
		if err == nil && !p.accept(')') {
			err = errMalformed
		}
		return value, err
	}
	var number int64
	digits := 0
	for digits < len(p.text) && '0' <= p.text[digits] && p.text[digits] <= '9' {
		number = number*10 + int64(p.text[digits]-'0')
		digits++
	}
	if digits == 0 {
		return 0, errMalformed
	}
	p.text = p.text[digits:]
	return number, nil
}

func calculate(line string) (int64, error) {
	p := parser{line}
	value, err := p.sum()
	if err == nil && p.text != "" {
		err = errMalformed
	}
	return value, err
}

func main() {
	output := bufio.NewWriter(os.Stdout)
	lines := bufio.NewScanner(os.Stdin)
	for lines.Scan() {
		if value, err := calculate(lines.Text()); err != nil {
			fmt.Fprintln(output, "error")
		} else {
			fmt.Fprintln(output, value)
		}
	}
	if err := lines.Err(); err != nil {
		log.Fatal(err)
	}
	if err := output.Flush(); err != nil {
		log.Fatal(err)
	}
}
