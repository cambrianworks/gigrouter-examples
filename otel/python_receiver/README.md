
# otlpReceiverServer.py

A simple Python service that relays OpenTelemetry (OTLP) metrics from HTTP/Protobuf into WebSocket text frames (JSON).

This example serves both to understand how to read from OpenTelemetry as well as how to convert the protobuf format to JSON. The example is also serves as a baseline that users can customize to their needs.

It:

- **Receives** OTLP metrics over HTTP/Protobuf at **`POST /v1/metrics`**  
- **Parses** the Protobuf `ExportMetricsServiceRequest` into JSON  
- **Broadcasts** the JSON payload to connected WebSocket clients at **`/ws/metrics`**  
- Supports **gzip**‐compressed payloads  

---

## Features

- HTTP ingestion: `POST /v1/metrics`  
- WebSocket broadcast: `ws://<host>:<port>/ws/metrics`  
- Transparent GZIP decompression  
- Pure Python/FastAPI  

---

## Prerequisites

- **Python 3.8+**  
- **protoc** v3.15.0+ (for generating the `.proto` → `_pb2.py` files)  
- A clone of the [OpenTelemetry proto definitions](https://github.com/open-telemetry/opentelemetry-proto)  
- **websocat** (optional) for reading the JSON output to websocket

Note: Protocol Buffers (or protobufs) use a strictly defined binary format for representing data and are defined in `*.proto` files whereas JSON is simply a human readable string representation that can be more appropriate to certain use cases.
### Setup

- `pip` dependencies: fastapi, uvicorn[standard], protobuf, googleapis-common-protos, opentelemetry-proto

install with
```
python3 -m venv env
source env/bin/activate
pip install -r requirements.txt
```

## Run

The receiver takes OTLP over HTTP on port 4445 (set `OTLP_RECEIVER_PORT` to change it) and rebroadcasts the data as JSON (not protobuf). Port 4444 is not used: from the January 2027 release the unit's api-server takes it for its own live telemetry stream.

First point the unit's collector at the receiver. From the January 2027 release the collector reads your export settings from `/etc/cambrian/otel-collector/export.yaml`, which no package installs or overwrites, so it survives upgrades. The same file works whether the unit's services run in k3s or as systemd units. Write:

```yaml
exporters:
  otlphttp/receiver:
    endpoint: http://<receiver address>:4445
service:
  pipelines:
    metrics/export:
      exporters: [otlphttp/receiver]
```

`<receiver address>` is the address of the machine running the receiver. If that is the unit itself: under k3s the collector runs in a pod, so use the unit's own network address, not `127.0.0.1`; with systemd services `127.0.0.1` works. The receiver handles metrics only, so don't add it to `logs/export`.

Then restart the collector:

```bash
kubectl rollout restart deployment/otel-collector   # services in k3s (the default)
sudo systemctl restart otelcol-contrib              # services as systemd units
```

On releases before January 2027 there is no `export.yaml`: the collector configuration is the k3s manifest `/etc/cambrian/k3s/manifests/otel-collector.yaml` (`/etc/gigrouter/k3s/manifests/` on older units), and a package upgrade overwrites any change to it.

Now Run your python receiver
```
python otlpReceiverServer.py
```

- **Connect external websocket client (from another terminal session)**
```bash
websocat ws://localhost:4445/ws/metrics # or specify IP address if from other machine
```

Since `websocat` is only for testing, it's not listed in the prerequisites but you can install (if needed) from a bash shell with:

```bash
(VERSION=1.14.0 ARCH=$(uname -m) URL="https://github.com/vi/websocat/releases/download/v${VERSION}/websocat_max.${ARCH}-unknown-linux-musl"; wget -qO websocat "$URL" && chmod +x websocat && sudo mv websocat /usr/local/bin/ && echo "Installed websocat" || echo "Failed to install websocat")
```
