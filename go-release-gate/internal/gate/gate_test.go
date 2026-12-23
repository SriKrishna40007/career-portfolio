package gate

import (
	"errors"
	"sync"
	"testing"
	"time"
)

var monday = time.Date(2026, 12, 21, 10, 0, 0, 0, time.UTC)
var friday = time.Date(2026, 12, 25, 10, 0, 0, 0, time.UTC)

func rel(env string) Release {
	return Release{ID: "r1", Service: "api", Version: "1.2.0", Environment: env, Findings: map[Severity]int{}, SBOM: true, Signed: true}
}

func TestEvaluateTable(t *testing.T) {
	p := DefaultPolicy()
	cases := []struct {
		name    string
		mutate  func(*Release)
		now     time.Time
		allowed bool
		reasons int
	}{
		{"clean prod release", func(r *Release) {}, monday, true, 0},
		{"critical always blocks", func(r *Release) { r.Environment = "dev"; r.Findings[Critical] = 1 }, monday, false, 1},
		{"high over prod limit", func(r *Release) { r.Findings[High] = 1 }, monday, false, 1},
		{"high within dev limit", func(r *Release) { r.Environment = "dev"; r.Findings[High] = 3 }, monday, true, 0},
		{"unsigned prod", func(r *Release) { r.Signed = false }, monday, false, 1},
		{"unsigned dev is fine", func(r *Release) { r.Environment = "dev"; r.Signed = false }, monday, true, 0},
		{"friday freeze", func(r *Release) {}, friday, false, 1},
		{"all reasons reported", func(r *Release) { r.Findings[Critical] = 2; r.Findings[High] = 4; r.SBOM = false; r.Signed = false }, friday, false, 5},
	}
	for _, c := range cases {
		t.Run(c.name, func(t *testing.T) {
			r := rel("prod")
			c.mutate(&r)
			d := p.Evaluate(r, c.now)
			if d.Allowed != c.allowed || len(d.Reasons) != c.reasons {
				t.Fatalf("got allowed=%v reasons=%v", d.Allowed, d.Reasons)
			}
		})
	}
}

func TestValidate(t *testing.T) {
	r := rel("staging")
	if err := Validate(r); !errors.Is(err, ErrInvalid) {
		t.Fatalf("expected ErrInvalid, got %v", err)
	}
	r = rel("prod")
	r.Findings[High] = -1
	if err := Validate(r); err == nil {
		t.Fatal("negative counts must fail")
	}
	if err := Validate(rel("prod")); err != nil {
		t.Fatal(err)
	}
}

func TestStoreConcurrent(t *testing.T) {
	s := NewStore()
	var wg sync.WaitGroup
	for i := 0; i < 100; i++ {
		wg.Add(1)
		go func(i int) {
			defer wg.Done()
			s.Put(Decision{ReleaseID: string(rune('a' + i%26))})
		}(i)
	}
	wg.Wait()
	if len(s.List()) != 26 {
		t.Fatalf("want 26, got %d", len(s.List()))
	}
}
