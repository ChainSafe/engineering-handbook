package watch

import (
	"net/http"
	"time"
)

// Watcher polls the relayer's metrics endpoint and records the last relay time.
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
		if err := w.poll(); err != nil {
			return err
		}
	}
	return nil
}

func (w *Watcher) poll() error {
	resp, err := w.client.Get(w.url)
	if err != nil {
		return err
	}
	return resp.Body.Close()
}
