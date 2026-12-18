fn main() {
    let args: Vec<_> = std::env::args().collect();
    let retries: usize = args[2].parse().unwrap();
    let mut count = 0;
    for outcome in args[1].chars() {
        count += 1;
        if outcome != 'T' || count > retries {
            break;
        }
    }
    println!("{count}");
}
