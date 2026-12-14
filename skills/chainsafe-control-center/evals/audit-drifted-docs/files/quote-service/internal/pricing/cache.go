package pricing

import (
	"time"

	lru "github.com/hashicorp/golang-lru/v2/expirable"
)

// quoteCache is an in-process LRU; each replica has its own.
var quoteCache = lru.NewLRU[string, Quote](10_000, nil, 15*time.Second)
