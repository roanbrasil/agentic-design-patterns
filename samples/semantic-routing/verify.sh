#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
go build -o "$out/go-routing" routing.go
rustc routing.rs -o "$out/rust-routing"
javac -d "$out" Routing.java
tsc --target es2020 --outDir "$out" routing.ts
dotnet build Routing.csproj --artifacts-path "$out/build" -o "$out/csharp"
verify() {
    while read -r tenant status distance subscriptions evidence expected; do
        actual=$("$@" "$tenant" "$status" "$distance" "$subscriptions" "$evidence")
        if [[ $actual != "$expected" ]]; then
            echo "$* $tenant $status $distance expected $expected, got $actual" >&2
            exit 1
        fi
    done < cases.txt
    echo "Passed $1"
}
verify python3 routing.py
verify "$out/go-routing"
verify "$out/rust-routing"
verify java -cp "$out" Routing
verify node "$out/routing.js"
verify dotnet "$out/csharp/Routing.dll"
