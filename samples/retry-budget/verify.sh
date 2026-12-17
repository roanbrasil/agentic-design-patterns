#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
go build -o "$out/go-budget" budget.go
rustc budget.rs -o "$out/rust-budget"
javac -d "$out" Budget.java
tsc --target es2020 --outDir "$out" budget.ts
dotnet build Budget.csproj --artifacts-path "$out/build" -o "$out/csharp"
verify() {
    while read -r trace retries expected; do
        actual=$("$@" "$trace" "$retries")
        if [[ $actual != "$expected" ]]; then
            echo "$* $trace $retries expected $expected, got $actual" >&2
            exit 1
        fi
    done < cases.txt
    echo "Passed $1"
}
verify python3 retry_budget.py
verify "$out/go-budget"
verify "$out/rust-budget"
verify java -cp "$out" Budget
verify node "$out/budget.js"
verify dotnet "$out/csharp/Budget.dll"
