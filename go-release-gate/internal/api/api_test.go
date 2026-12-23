package api

import (
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"

	"github.com/SriKrishna40007/go-release-gate/internal/gate"
)

func newSrv(token string) http.Handler {
	s := &Server{Policy: gate.DefaultPolicy(), Store: gate.NewStore(), Token: token,
		Now: func() time.Time { return time.Date(2026, 12, 21, 9, 0, 0, 0, time.UTC) }}
	return s.Routes()
}

func do(h http.Handler, method, path, body, token string) *httptest.ResponseRecorder {
	req := httptest.NewRequest(method, path, strings.NewReader(body))
	if token != "" {
		req.Header.Set("Authorization", "Bearer "+token)
	}
	rr := httptest.NewRecorder()
	h.ServeHTTP(rr, req)
	return rr
}

const good = `{"id":"r1","service":"api","version":"1.0.0","environment":"prod","findings":{"high":0},"sbom":true,"signed":true}`
const bad = `{"id":"r2","service":"api","version":"1.0.1","environment":"prod","findings":{"critical":1},"sbom":true,"signed":true}`

func TestFlow(t *testing.T) {
	h := newSrv("s3cret")
	if rr := do(h, "POST", "/v1/releases", good, ""); rr.Code != http.StatusUnauthorized {
		t.Fatalf("want 401, got %d", rr.Code)
	}
	if rr := do(h, "POST", "/v1/releases", good, "s3cret"); rr.Code != http.StatusOK {
		t.Fatalf("want 200, got %d %s", rr.Code, rr.Body)
	}
	if rr := do(h, "POST", "/v1/releases", bad, "s3cret"); rr.Code != http.StatusConflict {
		t.Fatalf("want 409, got %d", rr.Code)
	}
	if rr := do(h, "GET", "/v1/releases/r2", "", "s3cret"); !strings.Contains(rr.Body.String(), "critical") {
		t.Fatalf("decision not stored: %s", rr.Body)
	}
	if rr := do(h, "GET", "/v1/releases/zzz", "", "s3cret"); rr.Code != http.StatusNotFound {
		t.Fatalf("want 404, got %d", rr.Code)
	}
}

func TestRejectsBadInput(t *testing.T) {
	h := newSrv("")
	for _, body := range []string{`{`, `{"id":"x","service":"a","version":"1","environment":"staging"}`, `{"id":"x","unknown":1}`} {
		if rr := do(h, "POST", "/v1/releases", body, ""); rr.Code != http.StatusBadRequest {
			t.Fatalf("%s: want 400, got %d", body, rr.Code)
		}
	}
	if rr := do(h, "GET", "/healthz", "", ""); rr.Code != http.StatusOK {
		t.Fatal("healthz")
	}
}
