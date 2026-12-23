FROM golang:1.24 AS build
WORKDIR /src
COPY . .
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /gate ./cmd/server

FROM gcr.io/distroless/static:nonroot
COPY --from=build /gate /gate
USER nonroot
EXPOSE 8080
ENTRYPOINT ["/gate"]
