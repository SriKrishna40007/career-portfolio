// Package gate decides whether a release may be deployed, based on its scan results and change window.
package gate

import (
	"errors"
	"fmt"
	"sort"
	"sync"
	"time"
)

type Severity string

const (
	Critical Severity = "critical"
	High     Severity = "high"
	Medium   Severity = "medium"
	Low      Severity = "low"
)

// Release is what a CI pipeline submits before deploying.
type Release struct {
	ID          string           `json:"id"`
	Service     string           `json:"service"`
	Version     string           `json:"version"`
	Environment string           `json:"environment"`
	Findings    map[Severity]int `json:"findings"`
	SBOM        bool             `json:"sbom"`
	Signed      bool             `json:"signed"`
	SubmittedAt time.Time        `json:"submitted_at"`
}

// Decision is the gate's answer, with every reason it blocked.
type Decision struct {
	ReleaseID string    `json:"release_id"`
	Allowed   bool      `json:"allowed"`
	Reasons   []string  `json:"reasons"`
	DecidedAt time.Time `json:"decided_at"`
}

// Policy holds per-environment thresholds.
type Policy struct {
	MaxHigh        map[string]int // environment -> allowed high findings
	RequireSigned  map[string]bool
	FreezeWeekdays []time.Weekday // no prod deploys on these days
}

func DefaultPolicy() Policy {
	return Policy{
		MaxHigh:        map[string]int{"dev": 10, "test": 5, "prod": 0},
		RequireSigned:  map[string]bool{"prod": true},
		FreezeWeekdays: []time.Weekday{time.Friday},
	}
}

var ErrInvalid = errors.New("invalid release")

func Validate(r Release) error {
	switch {
	case r.ID == "", r.Service == "", r.Version == "":
		return fmt.Errorf("%w: id, service and version are required", ErrInvalid)
	case r.Environment != "dev" && r.Environment != "test" && r.Environment != "prod":
		return fmt.Errorf("%w: unknown environment %q", ErrInvalid, r.Environment)
	}
	for sev, n := range r.Findings {
		if n < 0 {
			return fmt.Errorf("%w: negative count for %s", ErrInvalid, sev)
		}
	}
	return nil
}

// Evaluate applies the policy. It never returns early so the caller sees every reason.
func (p Policy) Evaluate(r Release, now time.Time) Decision {
	var reasons []string
	if r.Findings[Critical] > 0 {
		reasons = append(reasons, fmt.Sprintf("%d critical finding(s): critical is never allowed", r.Findings[Critical]))
	}
	if max, ok := p.MaxHigh[r.Environment]; ok && r.Findings[High] > max {
		reasons = append(reasons, fmt.Sprintf("%d high finding(s) exceeds %s limit of %d", r.Findings[High], r.Environment, max))
	}
	if !r.SBOM {
		reasons = append(reasons, "no SBOM attached")
	}
	if p.RequireSigned[r.Environment] && !r.Signed {
		reasons = append(reasons, "image is not signed")
	}
	if r.Environment == "prod" {
		for _, d := range p.FreezeWeekdays {
			if now.Weekday() == d {
				reasons = append(reasons, fmt.Sprintf("change freeze on %s for prod", d))
			}
		}
	}
	return Decision{ReleaseID: r.ID, Allowed: len(reasons) == 0, Reasons: reasons, DecidedAt: now}
}

// Store keeps decisions in memory (swap for PostgreSQL in a real deployment).
type Store struct {
	mu        sync.RWMutex
	decisions map[string]Decision
}

func NewStore() *Store { return &Store{decisions: map[string]Decision{}} }

func (s *Store) Put(d Decision) {
	s.mu.Lock()
	defer s.mu.Unlock()
	s.decisions[d.ReleaseID] = d
}

func (s *Store) Get(id string) (Decision, bool) {
	s.mu.RLock()
	defer s.mu.RUnlock()
	d, ok := s.decisions[id]
	return d, ok
}

func (s *Store) List() []Decision {
	s.mu.RLock()
	defer s.mu.RUnlock()
	out := make([]Decision, 0, len(s.decisions))
	for _, d := range s.decisions {
		out = append(out, d)
	}
	sort.Slice(out, func(i, j int) bool { return out[i].ReleaseID < out[j].ReleaseID })
	return out
}
