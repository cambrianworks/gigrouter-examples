#!/usr/bin/env python3
"""A stand-in payload that publishes its own telemetry to the unit's collector.

It counts "items processed" and reports a heartbeat, and sends both as OpenTelemetry
metrics over OTLP/HTTP. The unit's collector stores them with the unit's own telemetry,
streams them live, and exports them wherever the unit's export settings say.
"""
import os
import random
import signal
import sys
import time

from opentelemetry import metrics
from opentelemetry.exporter.otlp.proto.http.metric_exporter import OTLPMetricExporter
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.sdk.resources import Resource

ENDPOINT = os.environ.get("OTLP_ENDPOINT", "http://localhost:4318/v1/metrics")
INTERVAL_S = float(os.environ.get("EXPORT_INTERVAL_S", "10"))

reader = PeriodicExportingMetricReader(
    OTLPMetricExporter(endpoint=ENDPOINT), export_interval_millis=int(INTERVAL_S * 1000)
)
provider = MeterProvider(
    resource=Resource.create({"service.name": "payload-example"}), metric_readers=[reader]
)
metrics.set_meter_provider(provider)
meter = metrics.get_meter("payload-example")

items = meter.create_counter(
    "payload.items_processed", unit="{item}", description="Items the payload has processed"
)
queue_depth = meter.create_up_down_counter(
    "payload.queue_depth", unit="{item}", description="Items waiting to be processed"
)


def stop(_signum, _frame):
    # Send what is buffered before exiting, so a restart loses nothing.
    provider.shutdown()
    sys.exit(0)


signal.signal(signal.SIGTERM, stop)
signal.signal(signal.SIGINT, stop)

print(f"payload-example: sending metrics to {ENDPOINT} every {INTERVAL_S:g} s", flush=True)
depth = 0
while True:
    arrived = random.randint(0, 5)
    done = min(depth + arrived, random.randint(0, 5))
    depth += arrived - done
    queue_depth.add(arrived - done)
    items.add(done)
    time.sleep(1)
