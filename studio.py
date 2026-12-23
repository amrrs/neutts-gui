import os

os.environ.update(
    HF_HUB_OFFLINE="1", NEUTTS_TELEMETRY="0", HF_HUB_DISABLE_TELEMETRY="1"
)
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json, io, time, base64, threading, sys, webbrowser
from neutts import NeuTTSMini
import soundfile as sf
import numpy as np
import warnings
import platform
import subprocess
from model_files import model_path

chip = ""
if platform.system() == "Darwin":
    chip = subprocess.run(
        ["/usr/sbin/sysctl", "-n", "machdep.cpu.brand_string"],
        capture_output=True,
        text=True,
    ).stdout.strip()
url = "http://127.0.0.1:7869"
lock = threading.Lock()
models = {}


class Studio(BaseHTTPRequestHandler):
    def reply(self, data, kind="application/json", status=200):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            return self.reply(
                Path(__file__).with_name("index.html").read_bytes(),
                "text/html; charset=utf-8",
            )
        if self.path == "/engines":
            return self.reply(
                json.dumps(
                    {
                        "cpu": models["cpu"].compute,
                        "ane": models.get("ane", models["cpu"]).compute,
                        "chip": chip,
                    }
                ).encode()
            )
        self.send_error(404)

    def do_POST(self):
        if (
            self.path != "/speech"
            or self.headers.get("Origin") != url
            or self.headers.get("Host") != url[7:]
            or self.headers.get("Content-Type") != "application/json"
        ):
            return self.send_error(403)
        try:
            n = int(self.headers["Content-Length"])
            if not 0 < n < 2700000:
                raise ValueError("Invalid request")
            p = json.loads(self.rfile.read(n))
            t = models[p["mode"]]
            script = p["text"].strip()
            if not 0 < len(script) <= 240:
                raise ValueError("Enter 1 to 240 characters.")
            clone = p["voice"] == "clone"
            notices = []
            if clone:
                transcript = p.get("transcript", "").strip()
                if not 0 < len(transcript) <= 600:
                    raise ValueError("Enter the exact words in the recording.")
                samples = np.frombuffer(
                    base64.b64decode(p["reference"], validate=True), dtype="<f4"
                )
                if not 24000 <= len(samples) <= 480000:
                    raise ValueError("Use 1 to 20 seconds of speech.")
                if not np.isfinite(samples).all() or np.max(np.abs(samples)) < 0.001:
                    raise ValueError(
                        "No clear audio detected. Check your microphone or recording."
                    )
            with lock:
                start = time.perf_counter()
                if clone:
                    with warnings.catch_warnings(record=True) as caught:
                        warnings.simplefilter("always")
                        t.add_voice(
                            "clone",
                            (samples, 24000),
                            transcript,
                            language=p["referenceLanguage"],
                        )
                        notices = [str(item.message) for item in caught]
                try:
                    a, w = t.infer_with_words(
                        script, speaker=p["voice"], language=p["lang"]
                    )
                finally:
                    if clone:
                        t.remove_voice("clone")
                elapsed = time.perf_counter() - start
                engine = t.compute
            buf = io.BytesIO()
            sf.write(buf, a, t.sample_rate, format="WAV", subtype="PCM_16")
            result = dict(
                notices=notices,
                engine=engine,
                elapsed=elapsed,
                duration=len(a) / t.sample_rate,
                words=[[x.text, x.start, x.end] for x in w],
                audio=base64.b64encode(buf.getvalue()).decode(),
            )
        except Exception as e:
            return self.reply(json.dumps(dict(error=str(e))).encode(), status=400)
        self.reply(json.dumps(result).encode())


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 7869), Studio)
    folder = model_path()
    for key, mode in [("cpu", "off"), ("ane", "wait")]:
        if key == "ane" and platform.system() != "Darwin":
            continue
        try:
            model = NeuTTSMini(backbone_repo=str(folder), neural_engine=mode, seed=42)
            model.warmup()
        except Exception as exc:
            if key == "cpu":
                raise
            print("Neural Engine unavailable, continuing on CPU.", exc)
            continue
        models[key] = model
        print(key, model.compute, flush=True)
    print(url, " • Press Control-C to stop.", flush=True)
    if "--open" in sys.argv:
        webbrowser.open(url)
    server.serve_forever()
