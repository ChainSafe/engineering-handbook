package watch

import (
	"net/http"
	"time"
)

// Watcher polls the relayer's metrics endpoint.
type Watcher struct {
	url      string
	interval time.Duration
	client   *http.Client
}

func New(url string, interval time.Duration) *Watcher {
	return &Watcher{url: url, interval: interval, client: &http.Client{Timeout: 5 * time.Second}}
}

func (w *Watcher) Run() error {
	t := time.NewTicker(w.interval)
	defer t.Stop()
	for range t.C {
		resp, err := w.client.Get(w.url)
		if err != nil {
			return err
		}
		resp.Body.Close()
	}
	return nil
}
