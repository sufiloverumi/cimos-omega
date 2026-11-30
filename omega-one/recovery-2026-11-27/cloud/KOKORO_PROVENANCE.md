# Kokoro model provenance (pinned 2026-11-30)

| File | Source | Bytes | SHA-256 |
|---|---|---|---|
| `kokoro-v1.0.onnx` | github.com/thewh1teagle/kokoro-onnx release `model-files-v1.1` | 325,505,369 | `beb0d1848dee9a49da392cc3df26958d46cfa35d321edf434f52949153f0df3a` |
| `voices-v1.0.bin` | same release | 28,214,398 | `bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d` |

## What was verified, and how
- **Bytes and hashes**: downloaded over TLS from the publisher's GitHub release; the release page lists 326 MB and 28 MB for
  these assets, matching the byte counts. The publisher publishes **no checksum** (the release page shows none), so there is no
  third-party reference hash to compare against. The pin is therefore trust-on-first-use: it guarantees every future run uses
  exactly these bytes and fails closed if the publisher replaces them (the release notes show the publisher has replaced an
  asset in this release before: `kokoro-v1.1-zh.onnx`, "same weights, fixed graph contract").
- **Runtime compatibility**: the ONNX graph loads in onnxruntime with inputs `input_ids`, `style`, `speed`; the voices file holds
  54 voices including `af_heart` and `af_sarah`, each shaped (510, 1, 256). The release notes state these models carry the
  duration output used by kokoro-onnx 0.6.x; the workflows pin `kokoro-onnx==0.6.1`, which is the version at upstream HEAD
  (`3596b26`, 2026-09-01; requires Python >=3.10,<3.14 and onnxruntime>=1.20.1). End-to-end narration has NOT been run on these
  exact bytes in this repository since the pin; the first pilot render is that test.
- **Licences**: kokoro-onnx package MIT (LICENSE file at upstream HEAD); Kokoro-82M weights Apache-2.0 (model card). The
  package depends on espeak-ng data (GPL-3.0) via `espeakng-loader`, used only at runtime on the runner; nothing is
  redistributed, and generated audio is not a derivative of the espeak-ng code.

## If the hash check fails
Do not retry or override automatically. Compare the new asset's size and release notes; the owner decides whether to accept the
new bytes and sets `KOKORO_ONNX_SHA256` / `KOKORO_VOICES_SHA256`.
