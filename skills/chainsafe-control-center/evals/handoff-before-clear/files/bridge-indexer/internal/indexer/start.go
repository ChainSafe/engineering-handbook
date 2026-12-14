package indexer

const finalityMargin = 64

// startBlock returns where to resume after a restart.
func (ix *Indexer) startBlock() (uint64, error) {
	last, err := ix.store.LastFinalized()
	if err != nil {
		return 0, err
	}
	if last < finalityMargin {
		return 0, nil
	}
	return last - finalityMargin, nil
}
