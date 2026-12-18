package main

import (
	"fmt"
	"os"
	"strconv"
)

func main() {
	retries, err := strconv.Atoi(os.Args[2])
	if err != nil {
		panic(err)
	}
	count := 0
	for _, event := range os.Args[1] {
		count++
		if event != 'T' || count > retries {
			break
		}
	}
	fmt.Println(count)
}
