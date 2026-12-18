fn main() {
    let args: Vec<_> = std::env::args().skip(1).collect();
    if args[0] != "blue" {
        println!("denied");
        return;
    }
    let targets = if args[1] == "closed" {
        &args[3]
    } else {
        "audit"
    };
    let invalidate = args[1] == "open" && args[2].parse::<u32>().unwrap() <= 3;
    let action = if invalidate { "invalidate" } else { "keep" };
    println!("{targets}:{action}:{}", args[4]);
}
