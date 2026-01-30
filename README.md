This README provides a comprehensive guide for setting up and using the **Livepeer Trickle Feed Reader**, a Python-based utility designed to capture and segment live AI video streams from a `go-livepeer` gateway.

---

# Livepeer Trickle Feed Reader

This project is a Python implementation of a trickle stream subscriber. It connects to a Livepeer Orchestrator/Gateway, retrieves binary video segments using sequence-based polling, and generates a local HLS manifest (`.m3u8`) for real-time viewing in media players like VLC or FFplay.

## Features

* **Sequence Polling**: Implements the `go-livepeer` logic for requesting specific segment indices (starting at `-1` for the next available segment).
* **Automatic Segmentation**: Parses 4-byte big-endian length headers to extract MPEG-TS payloads.
* **HLS Manifest Generation**: Automatically maintains a sliding-window `.m3u8` playlist for live playback.
* **Robust Reconnection**: Handles HTTP `470` (Segment Not Ready) and `404` (Stream Not Found) statuses with intelligent retry logic.

---

## Prerequisites

* **Python 3.12+**
* **uv** (Recommended for dependency management)
* **VLC Media Player** or **FFplay** (for viewing the output)

---

## Installation & Building

1. **Clone the Repository**:
```bash
git clone <your-repo-url>
cd livepeer-trickle-feed-reader

```


2. **Install Dependencies**:
This project uses `requests` for streaming. Using `uv`, run:
```bash
uv sync

```


3. **Project Structure**:
The project uses a flat layout with the core logic in `capture.py` and the entry point in `main.py`.



---

## Configuration

Before running, ensure the `url` in `main.py` points to your active Livepeer gateway trickle endpoint:

```python
# main.py
url = "https://rtav-orch.xodeapp.xyz:28935/ai/trickle/48d49b55-out"

```

The script is configured to ignore SSL warnings, which is common when working with self-signed certificates on local Orchestrator rigs.

---

## Running the Reader

You can start the capture process using the `uv` script defined in `pyproject.toml`:

```bash
uv run start

```

### What happens during execution:

1. The script connects to the gateway and requests the next available segment (`-1`).
2. Segments are saved as `seg_XXXX.ts` in the `output_hls/` directory.
3. A `playlist.m3u8` is created/updated in real-time.

---

## How to View the Stream

Once segments start appearing in `output_hls/`, you can stream the feed.

### Using VLC:

```bash
vlc output_hls/playlist.m3u8

```

*Note: If you encounter demux errors in VLC, ensure you have `vlc-plugin-access-extra` installed on Linux.*

### Using FFplay:

```bash
ffplay -i output_hls/playlist.m3u8

```

---

## Technical Details

### The Trickle Protocol

The reader follows the sequence-based polling pattern required by the `go-livepeer` gateway.

* **Initial Request**: `GET {url}/-1`.
* **Subsequent Requests**: The script reads the `Lp-Trickle-Seq` header from the server response and increments it for the next request (`current_seq = actual_seq + 1`).
* **Binary Framing**: Each segment is preceded by a 4-byte integer indicating the size of the following MPEG-TS data.

## Troubleshooting

* **Empty Segments**: If you see `Content-Length: 0`, the Orchestrator endpoint is active but the source stream (e.g., WHIP) is not currently pushing data.
* **405 Errors**: Ensure you are using the correct HTTP method. While initial handshakes might use `POST`, segment retrieval in this version uses `GET` as seen in `trickle_subscriber.go`.

Would you like me to add a **Docker-compose** file to this project to make it easier to run alongside your Orchestrator rig?