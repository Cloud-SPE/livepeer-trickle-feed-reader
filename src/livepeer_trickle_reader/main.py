import requests
import urllib3
import logging
import http.client

from livepeer_trickle_reader.capture import stream_to_segments

# 1. OPTIONAL: Uncomment these 4 lines if you want to see the RAW HTTP headers in the console
# http.client.HTTPConnection.debuglevel = 1
# logging.basicConfig()
# logging.getLogger().setLevel(logging.DEBUG)
# requests_log = logging.getLogger("requests.packages.urllib3")

# 2. Silence the InsecureRequestWarning for self-signed certificates
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def main():
    # Update this URL to your current target
    url = "https://rtav-orch.xodeapp.xyz:28935/ai/trickle/48d49b55-out"
    output_directory = "output_hls"

    print(f"--- Livepeer Trickle Reader ---")
    print(f"Target: {url}")
    print(f"Output: ./{output_directory}/")
    print(f"Press Ctrl+C to stop.\n")

    try:
        # Start the generator from capture.py
        for seg_num in stream_to_segments(url, output_directory):
            print(f"Successfully captured: segment_{seg_num:04d}.ts", end="\r")

    except requests.exceptions.HTTPError as e:
        print(f"\n[HTTP ERROR] {e}")
    except KeyboardInterrupt:
        print("\n\nCapture stopped by user. Check the output folder for .ts files.")
    except Exception as e:
        print(f"\n[UNEXPECTED ERROR] {e}")


if __name__ == "__main__":
    main()