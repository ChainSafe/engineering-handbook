package main

import (
	"log"
	"time"

	"github.com/example/relayer-watch/internal/watch"
)

func main() {
	w := watch.New("http://relayer:9102/metrics", 30*time.Second)
	log.Fatal(w.Run())
}
