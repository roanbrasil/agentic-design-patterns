package main

import (
	"fmt"
	"os"
	"strconv"
)

func main() {
	a := os.Args[1:]
	if a[0] != "blue" {
		fmt.Println("denied")
		return
	}
	targets, action := "audit", "keep"
	if a[1] == "closed" {
		targets = a[3]
	}
	distance, err := strconv.Atoi(a[2])
	if err != nil {
		panic(err)
	}
	if a[1] == "open" && distance <= 3 {
		action = "invalidate"
	}
	fmt.Printf("%s:%s:%s\n", targets, action, a[4])
}
