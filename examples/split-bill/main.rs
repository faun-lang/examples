// Split a bill: divide bills in cents between people, losing none.

use std::io::{self, BufWriter, Write};

fn money(cents: u64) -> String {
    format!("{}.{:02}", cents / 100, cents % 100)
}

fn split(cents: u64, people: u64) -> String {
    if people == 0 {
        return "nobody to pay".to_string();
    }
    let share = cents / people;
    match cents % people {
        0 => format!("{people} x {}", money(share)),
        more => format!(
            "{more} x {}, {} x {}",
            money(share + 1),
            people - more,
            money(share)
        ),
    }
}

fn answer(line: &str) -> Option<String> {
    let (cents, people) = line.split_once(' ')?;
    let (cents, people) = (cents.parse().ok()?, people.parse().ok()?);
    Some(format!("{}: {}", money(cents), split(cents, people)))
}

fn main() -> io::Result<()> {
    let mut output = BufWriter::new(io::stdout().lock());
    for line in io::stdin().lines() {
        let answer = answer(&line?).unwrap_or("not a bill".to_string());
        writeln!(output, "{answer}")?;
    }
    output.flush()
}
