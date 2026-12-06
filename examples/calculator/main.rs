// Calculator: work out a sum a line, such as `2 * (3 + 4)`.

use std::io::{self, BufWriter, Write};
use std::iter::Peekable;
use std::str::Bytes;

struct Parser<'a>(Peekable<Bytes<'a>>);

impl Parser<'_> {
    fn accept(&mut self, byte: u8) -> bool {
        while self.0.next_if_eq(&b' ').is_some() {}
        self.0.next_if_eq(&byte).is_some()
    }

    fn sum(&mut self) -> Option<i64> {
        let mut total = self.product()?;
        loop {
            if self.accept(b'+') {
                total += self.product()?;
            } else if self.accept(b'-') {
                total -= self.product()?;
            } else {
                return Some(total);
            }
        }
    }

    fn product(&mut self) -> Option<i64> {
        let mut total = self.atom()?;
        while self.accept(b'*') {
            total *= self.atom()?;
        }
        Some(total)
    }

    fn atom(&mut self) -> Option<i64> {
        if self.accept(b'(') {
            let value = self.sum()?;
            return self.accept(b')').then_some(value);
        }
        let mut number = None;
        while let Some(digit) = self.0.next_if(u8::is_ascii_digit) {
            number = Some(number.unwrap_or(0) * 10 + i64::from(digit - b'0'));
        }
        number
    }
}

fn calculate(line: &str) -> Option<i64> {
    let mut parser = Parser(line.bytes().peekable());
    let value = parser.sum()?;
    parser.0.next().is_none().then_some(value)
}

fn main() -> io::Result<()> {
    let mut output = BufWriter::new(io::stdout().lock());
    for line in io::stdin().lines() {
        match calculate(&line?) {
            Some(value) => writeln!(output, "{value}")?,
            None => writeln!(output, "error")?,
        }
    }
    output.flush()
}
