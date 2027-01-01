# A payload that publishes its own telemetry, run as a service

This example is a small stand-in for your own application ("payload"). It does two things most payloads need:

1. **Publishes its own metrics** to the unit's telemetry collector over OpenTelemetry (OTLP). The unit then treats them like its own telemetry: they are stored with it, streamed live, and exported wherever the unit's export settings send telemetry.
2. **Runs as a supervised systemd service:** it starts at boot, restarts if it crashes, logs to the journal, and has memory and CPU limits so it can't starve the unit's own services.

It needs no k3s, and works the same whether the unit's core services run in k3s (the default) or as systemd units.

## What you need

- A GigRouter or GigCompute whose collector takes OTLP on port 4318 of the unit itself, as on the January 2027 release. Earlier releases were not checked.
- Python 3 with `venv`, which is on the BSP 2.x image.
- Internet access from the unit for `pip install`, or the two packages in `requirements.txt` copied over as wheels.

On a GigCompute, replace the user `gigrouter` with `gigcompute` below and in `payload-example.service`.

## 1. Run it by hand

On the unit, from this directory:

```bash
python3 -m venv venv
venv/bin/pip install -r requirements.txt
venv/bin/python payload.py
```

It prints where it is sending metrics and then runs until you press Ctrl-C. Every 10 seconds it sends two metrics:

| Metric | Type | Meaning |
|---|---|---|
| `payload.items_processed` | counter | items the payload has processed since it started |
| `payload.queue_depth` | up/down counter | items waiting |

Each carries `service.name=payload-example`, and the collector adds the unit's ID.

In a second terminal, check that the unit stored them (give it up to a minute for the collector to write the file):

```bash
grep -c payload.items_processed /mnt/telemetry/metrics/current/metrics.json
```

A number above 0 means the metrics are stored with the unit's own telemetry. They also appear in the live telemetry stream, and if the unit exports telemetry (`/etc/cambrian/otel-collector/export.yaml`), they go wherever that sends.

Settings, as environment variables:

| Variable | Default | Meaning |
|---|---|---|
| `OTLP_ENDPOINT` | `http://localhost:4318/v1/metrics` | where to send metrics |
| `EXPORT_INTERVAL_S` | `10` | seconds between sends |

## 2. Run it as a service

Install it under `/opt` and enable the unit:

```bash
sudo mkdir -p /opt/payload-example
sudo cp payload.py requirements.txt /opt/payload-example/
sudo python3 -m venv /opt/payload-example/venv
sudo /opt/payload-example/venv/bin/pip install -r /opt/payload-example/requirements.txt
sudo cp payload-example.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now payload-example
```

Check it:

```bash
systemctl status payload-example      # running, with its memory and CPU use
journalctl -u payload-example -f      # its output
```

What the service file sets, and why:

- `Restart=on-failure` and `RestartSec=5`: if the payload crashes, systemd starts it again after 5 seconds. A clean stop (`systemctl stop`) is not restarted.
- `MemoryMax=256M`: the payload is stopped if it uses more than 256 MB, rather than pushing the unit's services out of memory.
- `CPUQuota=50%`: at most half of one CPU core.
- `User=gigrouter`: the payload does not run as root.

Change the limits to suit your payload. To see the restart work, kill it and watch it come back:

```bash
sudo systemctl kill --signal=KILL payload-example
journalctl -u payload-example -n 5
```

To remove it:

```bash
sudo systemctl disable --now payload-example
sudo rm /etc/systemd/system/payload-example.service
sudo rm -r /opt/payload-example
sudo systemctl daemon-reload
```

## Things to know

- **Each side has its own root file system.** A service installed on Side A is not on Side B; install it on both if the unit should run it whichever side boots.
- **Keep data off the eMMC.** Write your payload's own data under `/ssd0` (the data SSD, the same from either side), not under `/opt` or your home directory on the eMMC.
- **Choosing metric names:** prefix them with your payload's name, as here, so they don't collide with the unit's own metrics. Don't start them with `process.`: those are left out of the live stream.
- **In k3s instead:** a pod can send to the same collector at the unit's own address, port 4318 (the collector listens on the host network), so the Python part is unchanged.
