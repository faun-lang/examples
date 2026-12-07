// Errors that add up: price orders, and explain each that can't be.

use std::fmt::{self, Display, Formatter};
use std::io::{self, BufWriter, Write};

enum OrderError {
    Malformed,
    NotANumber(String),
    OutOfStock(String),
    UnknownItem(String),
}

impl Display for OrderError {
    fn fmt(&self, f: &mut Formatter) -> fmt::Result {
        match self {
            OrderError::Malformed => write!(f, "not an order"),
            OrderError::NotANumber(text) => write!(f, "{text} is not a number"),
            OrderError::OutOfStock(item) => write!(f, "not enough of {item}"),
            OrderError::UnknownItem(item) => write!(f, "no such item as {item}"),
        }
    }
}

fn in_stock(item: &str) -> Result<u64, OrderError> {
    match item {
        "apple" => Ok(50),
        "banana" => Ok(80),
        "cherry" => Ok(100),
        _ => Err(OrderError::UnknownItem(item.to_string())),
    }
}

fn number(text: &str) -> Result<u64, OrderError> {
    text.parse()
        .map_err(|_| OrderError::NotANumber(text.to_string()))
}

fn price(order: &str) -> Result<u64, OrderError> {
    let words: Vec<&str> = order.split(' ').collect();
    let [item, quantity, each] = words[..] else {
        return Err(OrderError::Malformed);
    };
    let stock = in_stock(item)?;
    let quantity = number(quantity)?;
    let each = number(each)?;
    if quantity > stock {
        return Err(OrderError::OutOfStock(item.to_string()));
    }
    Ok(quantity * each)
}

fn main() -> io::Result<()> {
    let mut output = BufWriter::new(io::stdout().lock());
    let mut total = 0;
    for (at, order) in io::stdin().lines().enumerate() {
        match price(&order?) {
            Ok(price) => total += price,
            Err(error) => writeln!(output, "order {}: {error}", at + 1)?,
        }
    }
    writeln!(output, "total {total}")?;
    output.flush()
}
