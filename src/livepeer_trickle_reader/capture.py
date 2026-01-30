import requests
import struct
import os
import urllib3
import time

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def update_playlist(output_dir, segments, window_size=10):
    """Generates a valid HLS .m3u8 manifest that VLC can parse."""
    playlist_path = os.path.join(output_dir, "playlist.m3u8")

    # Livepeer segments are typically 2-6 seconds
    target_duration = 6

    # We use a sliding window for the live stream
    active_segments = segments[-window_size:]
    media_sequence = max(0, len(segments) - window_size)

    with open(playlist_path, "w") as f:
        f.write("#EXTM3U\n")
        f.write("#EXT-X-VERSION:3\n")
        f.write(f"#EXT-X-TARGETDURATION:{target_duration}\n")
        f.write(f"#EXT-X-MEDIA-SEQUENCE:{media_sequence}\n")
        f.write("#EXT-X-PLAYLIST-TYPE:EVENT\n")  # Tells VLC this is a live event

        for seg in active_segments:
            # The duration (2.0) must be less than or equal to TARGETDURATION
            f.write("#EXTINF:2.0,\n")
            f.write(f"{seg}\n")


def stream_to_segments(url, output_dir):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    current_seq = -1
    seg_count = 0
    captured_files = []  # Track files for the manifest

    session = requests.Session()
    session.verify = False

    while True:
        request_url = f"{url.rstrip('/')}/{current_seq}"
        try:
            with session.get(request_url, stream=True, timeout=10) as r:
                if r.status_code == 470:
                    time.sleep(0.5)
                    continue
                if r.status_code == 404:
                    time.sleep(2)
                    continue

                r.raise_for_status()

                server_seq = r.headers.get("Lp-Trickle-Seq")
                if server_seq is not None:
                    current_seq = int(server_seq) + 1

                raw_stream = r.raw
                header = raw_stream.read(4)

                if header and len(header) == 4:
                    payload_len = struct.unpack('>I', header)[0]
                    payload = raw_stream.read(payload_len)

                    if payload:
                        filename = f"seg_{seg_count:04d}.ts"
                        file_path = os.path.join(output_dir, filename)

                        with open(file_path, "wb") as f:
                            f.write(payload)

                        captured_files.append(filename)
                        # Update the manifest every time a new segment arrives
                        update_playlist(output_dir, captured_files)

                        yield seg_count
                        seg_count += 1
                else:
                    time.sleep(0.2)
        except Exception as e:
            time.sleep(2)