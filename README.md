# gigrouter-examples

This repository provides a collection of examples and tools for the **GigRouter** platform. The examples span various technologies used with GigRouter, including containerized services, telemetry pipelines, and GPU support.

## Getting Started

To use these examples on a GigRouter device with the default Linux configuration:

```bash
ssh gigrouter@GIGROUTER_HOSTNAME
git clone https://github.com/cambrianworks/gigrouter-examples.git
```

On a GigCompute the user is `gigcompute` instead of `gigrouter`.

## Which examples fit your unit

- **BSP 2.x (the Yocto-based image):** Docker and the NVIDIA container runtime are on the image, and CUDA comes with the BSP, so the CUDA 12 page below does not apply. The default user is not in the `docker` group: run `docker` with `sudo`, or add yourself with `sudo usermod -aG docker $USER` and log in again (membership of that group is equivalent to root). Apart from the Cambrian Works repository, no `apt` package source is configured, so steps that `apt install` a tool may not work; use a container or `pip` instead.
- **BSP 1.x (Ubuntu 20.04):** all examples apply, including CUDA 12.
- **k3s or not:** the k3s examples need k3s on the unit. It is there by default. A unit whose core services run as systemd units ("Running the core software without K3S" in the user guide) keeps k3s only if it was installed for your own workloads; `bin/check-k3s` tells you. The Docker and OTLP receiver examples work either way.
- **Internet:** most examples pull images or Python packages, so the unit needs to reach the internet, or you copy images over yourself (`docker save` on another arm64 machine, then `docker load` or `sudo k3s ctr images import` on the unit).

## Examples

This repository includes:

- [Example k3s applications](./K3S-EXAMPLES.md): Python-based examples demonstrating HTTP services, persistent volumes, inter-service communication, and Docker-to-k3s image workflows.
- [Python OTLP Receiver](./otel/python_receiver/README.md): A FastAPI-based server that receives OpenTelemetry metrics, converts them to JSON and streams the output to a websocket.
- [A payload that publishes its own telemetry, run as a service](./payload-service-example/README.md): publish your application's metrics to the unit's collector over OTLP, and run it as a systemd service with restart and resource limits. No k3s needed.
- [CUDA 12 Support](./cuda-12/README.md): Instructions for installing and enabling CUDA 12 support on GigRouters with the Ubuntu-based BSP 1.x (L4T R35.5). BSP 2.x already includes CUDA.

## License

Licensed under either of

 * Apache License, Version 2.0 ([LICENSE-APACHE](LICENSE-APACHE) or
   http://www.apache.org/licenses/LICENSE-2.0)
 * MIT license ([LICENSE-MIT](LICENSE-MIT) or
   http://opensource.org/licenses/MIT)

at your option.

### Contributing

Unless you explicitly state otherwise, any contribution intentionally submitted
for inclusion in the work by you, as defined in the Apache-2.0 license, shall
be dual licensed as above, without any additional terms or conditions.
