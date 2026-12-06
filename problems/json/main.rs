// JSON: parse an array of users, keep the active ones, give each the total of
// its scores, and print them.

use std::error::Error;
use std::fmt::{self, Display, Formatter, Write};
use std::io;

enum Json {
    Null,
    Bool(bool),
    Int(i64),
    String(String),
    Array(Vec<Json>),
    Object(Vec<(String, Json)>),
}

impl Json {
    fn get(&self, name: &str) -> Option<&Json> {
        match self {
            Json::Object(members) => members
                .iter()
                .find(|(key, _)| key == name)
                .map(|(_, value)| value),
            _ => None,
        }
    }
}

struct Parser<'a> {
    text: &'a str,
    at: usize,
}

type Parsed<T> = Result<T, &'static str>;

impl Parser<'_> {
    fn peek(&self) -> Option<u8> {
        self.text.as_bytes().get(self.at).copied()
    }

    fn skip_space(&mut self) {
        while matches!(self.peek(), Some(b' ' | b'\n' | b'\r' | b'\t')) {
            self.at += 1;
        }
    }

    fn accept(&mut self, byte: u8) -> bool {
        self.skip_space();
        let found = self.peek() == Some(byte);
        self.at += usize::from(found);
        found
    }

    fn expect(&mut self, byte: u8) -> Parsed<()> {
        if self.accept(byte) {
            Ok(())
        } else {
            Err("unexpected token")
        }
    }

    fn word(&mut self, word: &str, value: Json) -> Parsed<Json> {
        if !self.text[self.at..].starts_with(word) {
            return Err("unexpected token");
        }
        self.at += word.len();
        Ok(value)
    }

    fn value(&mut self) -> Parsed<Json> {
        self.skip_space();
        match self.peek().ok_or("unexpected end")? {
            b'n' => self.word("null", Json::Null),
            b't' => self.word("true", Json::Bool(true)),
            b'f' => self.word("false", Json::Bool(false)),
            b'"' => Ok(Json::String(self.string()?)),
            b'[' => Ok(Json::Array(self.items(b'[', b']', Parser::value)?)),
            b'{' => Ok(Json::Object(self.items(b'{', b'}', Parser::member)?)),
            _ => self.integer(),
        }
    }

    /// What `item` parses, between `open` and `close` with commas between.
    fn items<T>(
        &mut self,
        open: u8,
        close: u8,
        item: impl Fn(&mut Self) -> Parsed<T>,
    ) -> Parsed<Vec<T>> {
        self.expect(open)?;
        let mut items = Vec::new();
        if self.accept(close) {
            return Ok(items);
        }
        loop {
            items.push(item(self)?);
            if !self.accept(b',') {
                self.expect(close)?;
                return Ok(items);
            }
        }
    }

    fn member(&mut self) -> Parsed<(String, Json)> {
        let name = self.string()?;
        self.expect(b':')?;
        Ok((name, self.value()?))
    }

    fn string(&mut self) -> Parsed<String> {
        self.expect(b'"')?;
        let mut string = String::new();
        loop {
            let rest = &self.text[self.at..];
            let plain = rest.find(['"', '\\']).ok_or("unexpected end")?;
            string.push_str(&rest[..plain]);
            self.at += plain + 1;
            if rest.as_bytes()[plain] == b'"' {
                return Ok(string);
            }
            string.push(match self.peek() {
                Some(c @ (b'"' | b'\\' | b'/')) => c.into(),
                Some(b'b') => '\x08',
                Some(b'f') => '\x0c',
                Some(b'n') => '\n',
                Some(b'r') => '\r',
                Some(b't') => '\t',
                _ => return Err("invalid escape"),
            });
            self.at += 1;
        }
    }

    fn integer(&mut self) -> Parsed<Json> {
        let rest = &self.text[self.at..];
        let end = rest
            .find(|c: char| c != '-' && !c.is_ascii_digit())
            .unwrap_or(rest.len());
        self.at += end;
        rest[..end]
            .parse()
            .map(Json::Int)
            .map_err(|_| "unexpected token")
    }
}

fn parse(text: &str) -> Parsed<Json> {
    let mut parser = Parser { text, at: 0 };
    let value = parser.value()?;
    parser.skip_space();
    match parser.peek() {
        None => Ok(value),
        Some(_) => Err("unexpected input after the value"),
    }
}

fn write_string(f: &mut Formatter, string: &str) -> fmt::Result {
    f.write_char('"')?;
    for c in string.chars() {
        match c {
            '"' => f.write_str("\\\"")?,
            '\\' => f.write_str("\\\\")?,
            '\x08' => f.write_str("\\b")?,
            '\x0c' => f.write_str("\\f")?,
            '\n' => f.write_str("\\n")?,
            '\r' => f.write_str("\\r")?,
            '\t' => f.write_str("\\t")?,
            c => f.write_char(c)?,
        }
    }
    f.write_char('"')
}

impl Display for Json {
    fn fmt(&self, f: &mut Formatter) -> fmt::Result {
        match self {
            Json::Null => f.write_str("null"),
            Json::Bool(boolean) => write!(f, "{boolean}"),
            Json::Int(integer) => write!(f, "{integer}"),
            Json::String(string) => write_string(f, string),
            Json::Array(values) => {
                f.write_char('[')?;
                for (i, value) in values.iter().enumerate() {
                    if i > 0 {
                        f.write_char(',')?;
                    }
                    value.fmt(f)?;
                }
                f.write_char(']')
            }
            Json::Object(members) => {
                f.write_char('{')?;
                for (i, (name, value)) in members.iter().enumerate() {
                    if i > 0 {
                        f.write_char(',')?;
                    }
                    write_string(f, name)?;
                    f.write_char(':')?;
                    value.fmt(f)?;
                }
                f.write_char('}')
            }
        }
    }
}

/// The user with a total of its scores, if it is active.
fn totalled(mut user: Json) -> Option<Json> {
    let Some(Json::Bool(true)) = user.get("active") else {
        return None;
    };
    let total = match user.get("scores") {
        Some(Json::Array(scores)) => scores
            .iter()
            .map(|score| match score {
                Json::Int(score) => *score,
                _ => 0,
            })
            .sum(),
        _ => 0,
    };
    if let Json::Object(members) = &mut user {
        members.push(("total".to_string(), Json::Int(total)));
    }
    Some(user)
}

fn main() -> Result<(), Box<dyn Error>> {
    let text = io::read_to_string(io::stdin())?;
    let Json::Array(users) = parse(&text)? else {
        return Err("expected an array".into());
    };
    let kept = users.into_iter().filter_map(totalled).collect();
    println!("{}", Json::Array(kept).to_string());
    Ok(())
}
