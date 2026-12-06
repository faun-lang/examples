// JSON: parse an array of users, keep the active ones, give each the total of
// its scores, and print them.
package main

import (
	"bufio"
	"errors"
	"io"
	"log"
	"os"
	"strconv"
	"strings"
)

// A value is nil, a bool, an int64, a string, an Array or an Object.
type (
	Value  any
	Array  []Value
	Object []Member
	Member struct {
		name  string
		value Value
	}
)

func (o Object) get(name string) Value {
	for _, member := range o {
		if member.name == name {
			return member.value
		}
	}
	return nil
}

var errToken = errors.New("unexpected token")

type parser struct {
	text string
	at   int
}

// peek returns the next byte, or 0 at the end.
func (p *parser) peek() byte {
	if p.at == len(p.text) {
		return 0
	}
	return p.text[p.at]
}

func (p *parser) skipSpace() {
	for p.at < len(p.text) {
		switch p.text[p.at] {
		case ' ', '\n', '\r', '\t':
			p.at++
		default:
			return
		}
	}
}

func (p *parser) accept(c byte) bool {
	p.skipSpace()
	if p.peek() != c {
		return false
	}
	p.at++
	return true
}

func (p *parser) word(word string, value Value) (Value, error) {
	if !strings.HasPrefix(p.text[p.at:], word) {
		return nil, errToken
	}
	p.at += len(word)
	return value, nil
}

func (p *parser) value() (Value, error) {
	p.skipSpace()
	switch p.peek() {
	case 'n':
		return p.word("null", nil)
	case 't':
		return p.word("true", true)
	case 'f':
		return p.word("false", false)
	case '"':
		return p.string()
	case '[':
		return p.array()
	case '{':
		return p.object()
	}
	return p.integer()
}

func (p *parser) array() (Value, error) {
	p.at++
	array := Array{}
	if p.accept(']') {
		return array, nil
	}
	for {
		value, err := p.value()
		if err != nil {
			return nil, err
		}
		array = append(array, value)
		if p.accept(']') {
			return array, nil
		}
		if !p.accept(',') {
			return nil, errToken
		}
	}
}

func (p *parser) object() (Value, error) {
	p.at++
	object := Object{}
	if p.accept('}') {
		return object, nil
	}
	for {
		name, err := p.string()
		if err != nil {
			return nil, err
		}
		if !p.accept(':') {
			return nil, errToken
		}
		value, err := p.value()
		if err != nil {
			return nil, err
		}
		object = append(object, Member{name, value})
		if p.accept('}') {
			return object, nil
		}
		if !p.accept(',') {
			return nil, errToken
		}
	}
}

func (p *parser) string() (string, error) {
	if !p.accept('"') {
		return "", errToken
	}
	var escaped strings.Builder
	for {
		rest := p.text[p.at:]
		plain := strings.IndexAny(rest, `"\`)
		if plain < 0 || rest[plain] == '\\' && plain+1 == len(rest) {
			return "", errors.New("unexpected end")
		}
		p.at += plain + 1
		if rest[plain] == '"' {
			if escaped.Len() == 0 {
				return strings.Clone(rest[:plain]), nil
			}
			escaped.WriteString(rest[:plain])
			return escaped.String(), nil
		}
		escaped.WriteString(rest[:plain])
		switch c := p.peek(); c {
		case '"', '\\', '/':
			escaped.WriteByte(c)
		case 'b':
			escaped.WriteByte('\b')
		case 'f':
			escaped.WriteByte('\f')
		case 'n':
			escaped.WriteByte('\n')
		case 'r':
			escaped.WriteByte('\r')
		case 't':
			escaped.WriteByte('\t')
		default:
			return "", errors.New("invalid escape")
		}
		p.at++
	}
}

func (p *parser) integer() (Value, error) {
	start := p.at
	for c := p.peek(); c == '-' || '0' <= c && c <= '9'; c = p.peek() {
		p.at++
	}
	integer, err := strconv.ParseInt(p.text[start:p.at], 10, 64)
	if err != nil {
		return nil, err
	}
	return integer, nil
}

func parse(text string) (Value, error) {
	p := parser{text: text}
	value, err := p.value()
	if err != nil {
		return nil, err
	}
	p.skipSpace()
	if p.at != len(text) {
		return nil, errToken
	}
	return value, nil
}

func writeString(w *bufio.Writer, s string) {
	w.WriteByte('"')
	for i := range len(s) {
		switch c := s[i]; c {
		case '"':
			w.WriteString(`\"`)
		case '\\':
			w.WriteString(`\\`)
		case '\b':
			w.WriteString(`\b`)
		case '\f':
			w.WriteString(`\f`)
		case '\n':
			w.WriteString(`\n`)
		case '\r':
			w.WriteString(`\r`)
		case '\t':
			w.WriteString(`\t`)
		default:
			w.WriteByte(c)
		}
	}
	w.WriteByte('"')
}

func write(w *bufio.Writer, value Value) {
	switch value := value.(type) {
	case nil:
		w.WriteString("null")
	case bool:
		w.WriteString(strconv.FormatBool(value))
	case int64:
		w.WriteString(strconv.FormatInt(value, 10))
	case string:
		writeString(w, value)
	case Array:
		w.WriteByte('[')
		for i, item := range value {
			if i > 0 {
				w.WriteByte(',')
			}
			write(w, item)
		}
		w.WriteByte(']')
	case Object:
		w.WriteByte('{')
		for i, member := range value {
			if i > 0 {
				w.WriteByte(',')
			}
			writeString(w, member.name)
			w.WriteByte(':')
			write(w, member.value)
		}
		w.WriteByte('}')
	}
}

func total(user Object) int64 {
	var total int64
	scores, _ := user.get("scores").(Array)
	for _, score := range scores {
		if score, ok := score.(int64); ok {
			total += score
		}
	}
	return total
}

func main() {
	text, err := io.ReadAll(os.Stdin)
	if err != nil {
		log.Fatal(err)
	}
	value, err := parse(string(text))
	if err != nil {
		log.Fatal(err)
	}
	users, ok := value.(Array)
	if !ok {
		log.Fatal("expected an array")
	}

	kept := Array{}
	for _, user := range users {
		if user, ok := user.(Object); ok && user.get("active") == true {
			kept = append(kept, append(user, Member{"total", total(user)}))
		}
	}
	w := bufio.NewWriter(os.Stdout)
	write(w, kept)
	w.WriteByte('\n')
	if err := w.Flush(); err != nil {
		log.Fatal(err)
	}
}
