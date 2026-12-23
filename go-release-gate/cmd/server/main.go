package main

import (
	"log/slog"
	"net/http"
	"os"
	"time"

	"github.com/SriKrishna40007/go-release-gate/internal/api"
	"github.com/SriKrishna40007/go-release-gate/internal/gate"
)

func main() {
	addr := getenv("ADDR", ":8080")
	s := &api.Server{Policy: gate.DefaultPolicy(), Store: gate.NewStore(), Now: time.Now, Token: os.Getenv("GATE_TOKEN")}
	if s.Token == "" {
		slog.Warn("GATE_TOKEN not set: API is unauthenticated (local development only)")
	}
	srv := &http.Server{Addr: addr, Handler: s.Routes(), ReadHeaderTimeout: 5 * time.Second}
	slog.Info("release gate listening", "addr", addr)
	if err := srv.ListenAndServe(); err != nil {
		slog.Error("server stopped", "err", err)
		os.Exit(1)
	}
}

func getenv(k, d string) string {
	if v := os.Getenv(k); v != "" {
		return v
	}
	return d
}
