# Exercise a shared retry contract in six languages and CI

## Operation

The retry contract is documented in [Retry Budget](patterns/integration/resilience/retry-budget.md). Each row in cases.txt describes outcomes, permitted retries and expected calls. The checker compiles and executes Python, Java, TypeScript, C#, Go and Rust. Install tsc on PATH and the .NET 9 SDK. The CI job runs on pull requests targeting main and pushes to main.

## Verification

```sh
python3 -m pytest samples/python/tests samples/retry-budget/test_budget.py
bash samples/retry-budget/verify.sh
```

The targeted local suites passed 111 tests.

## Recovery and scope

Eight traces per language cover this pattern. Add traces to cases.txt to extend coverage. The examples are sequential. This repository contains runnable samples and documentation and has no permanent server to deploy.
