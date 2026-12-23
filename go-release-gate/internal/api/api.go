// Package api exposes the gate over HTTP.
package api

import (
	"encoding/json"
	"errors"
	"net/http"
	"time"

	"github.com/SriKrishna40007/go-release-gate/internal/gate"
)

type Server struct {
	Policy gate.Policy
	Store  *gate.Store
	Now    func() time.Time
	Token  string // shared secret for CI callers; empty disables auth (local dev only)
}

func (s *Server) Routes() http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /healthz", func(w http.ResponseWriter, _ *http.Request) { w.WriteHeader(http.StatusOK) })
	mux.HandleFunc("POST /v1/releases", s.auth(s.submit))
	mux.HandleFunc("GET /v1/releases/{id}", s.auth(s.get))
	mux.HandleFunc("GET /v1/releases", s.auth(s.list))
	return mux
}

func (s *Server) auth(next http.HandlerFunc) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		if s.Token != "" && r.Header.Get("Authorization") != "Bearer "+s.Token {
			writeJSON(w, http.StatusUnauthorized, map[string]string{"error": "unauthorized"})
			return
		}
		next(w, r)
	}
}

func (s *Server) submit(w http.ResponseWriter, r *http.Request) {
	r.Body = http.MaxBytesReader(w, r.Body, 1<<20)
	var rel gate.Release
	dec := json.NewDecoder(r.Body)
	dec.DisallowUnknownFields()
	if err := dec.Decode(&rel); err != nil {
		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "bad json: " + err.Error()})
		return
	}
	if rel.Findings == nil {
		rel.Findings = map[gate.Severity]int{}
	}
	if err := gate.Validate(rel); err != nil {
		status := http.StatusBadRequest
		if !errors.Is(err, gate.ErrInvalid) {
			status = http.StatusInternalServerError
		}
		writeJSON(w, status, map[string]string{"error": err.Error()})
		return
	}
	now := s.Now()
	rel.SubmittedAt = now
	d := s.Policy.Evaluate(rel, now)
	s.Store.Put(d)
	code := http.StatusOK
	if !d.Allowed {
		code = http.StatusConflict
	}
	writeJSON(w, code, d)
}

func (s *Server) get(w http.ResponseWriter, r *http.Request) {
	d, ok := s.Store.Get(r.PathValue("id"))
	if !ok {
		writeJSON(w, http.StatusNotFound, map[string]string{"error": "not found"})
		return
	}
	writeJSON(w, http.StatusOK, d)
}

func (s *Server) list(w http.ResponseWriter, _ *http.Request) {
	writeJSON(w, http.StatusOK, s.Store.List())
}

func writeJSON(w http.ResponseWriter, code int, v any) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(code)
	_ = json.NewEncoder(w).Encode(v)
}
