# NeuTTS GUI

A local browser interface for [Neuphonic’s NeuTTS Mini 1](https://huggingface.co/neuphonic/neutts-mini-1), built by [@1littlecoder](https://twitter.com/1littlecoder). Type a sentence, pick a voice, and download a 24 kHz WAV. The interface highlights words during playback and shows how long synthesis took.

- 22 built-in voices across English, Spanish, French, German, Italian, Portuguese, Japanese, Korean and Chinese.
- Record a reference or upload a clip. Editable reading prompts are included in all nine languages.
- Compare CPU and Apple Neural Engine synthesis with the same script and seed. The Neural Engine option appears disabled when the runtime reports CPU only.

## Set up on an Apple silicon Mac

Tested on an M4 Pro with Python 3.12. For Neural Engine support use an M2 or newer with macOS 14 or later. The CPU path works without Core ML acceleration.

1. Sign in to Hugging Face and accept the [NeuTTS Mini 1 access terms](https://huggingface.co/neuphonic/neutts-mini-1). Create a [read token](https://huggingface.co/settings/tokens) with access to the gated model if you haven't already logged in locally.
2. Install [uv](https://docs.astral.sh/uv/getting-started/installation/) if needed. With Homebrew, run `brew install uv`.
3. In Terminal, run the commands below. Paste your token only into the Hugging Face prompt if asked. The installer uses your existing Hugging Face login when available.

```sh
git clone https://github.com/amrrs/neutts-gui.git
cd neutts-gui
./setup.sh
./start.sh
```

Setup installs an isolated Python environment and verifies the model, Core ML files, voice encoder and Japanese dictionary against the publisher’s checksums. Allow about 360 MB for model files plus Python and dependencies. The files live in your Hugging Face cache.

**Later launches** — Double-click **Start Demo.command** on macOS or run `./start.sh`. The app opens [127.0.0.1:7869](http://127.0.0.1:7869/) after warmup. Keep Terminal open. Press Control-C there to stop the server. Rerun `./setup.sh` if you clear the model cache.

## Try a voice clone

1. Select **Voice cloning**. Choose the recording language, then read the suggested sentence or edit it first.
2. Click **Record**, allow microphone access, speak naturally for 5–8 seconds and click **Stop**. Alternatively, upload a clear single-speaker WAV of at most 20 seconds and enter the exact transcript.
3. Check the recording and transcript. Put a **different** sentence in **Text to speak** and choose the output language.
4. Click **Clone & generate** or press Command-Enter. Play the result and select **Download WAV** to keep it.

Use only your own voice or a speaker who has given permission. The app keeps the reference in the current page until you clear it or refresh. The local server encodes the voice for each request and then releases it. It does not save a voice library.

## Timing and limits

The app accepts up to 240 characters per request. NeuTTS limits audio to 30 seconds, so split longer passages. Timing covers synthesis and, for clones, reference encoding. It excludes model startup, browser transfer and playback. The engine label comes from NeuTTS. Speed varies with hardware and the selected voice.

## Privacy and credits

The server listens only on the Mac’s loopback interface. After setup, model loading is offline and NeuTTS telemetry is disabled. Recordings and text are processed locally. The Twitter footer opens an external site only when clicked.

This independent GUI uses [Neuphonic’s runtime](https://github.com/neuphonic/neutts) and the voices distributed with its Python package. See the [model card and license](https://huggingface.co/neuphonic/neutts-mini-1) and the voice attribution file installed at `.venv/lib/python3.12/site-packages/neutts/voices/VOICES.md`. Model weights are downloaded separately under the publisher’s terms.
