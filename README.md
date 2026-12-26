<div align="center">

<a href="https://framemind.streamlit.app/"><img src="assets/framemind.svg" width="80" alt="FrameMind waveform"></a>

# FrameMind

**Turn English and Hinglish recordings into searchable notes.**

[**Open FrameMind ↗**](https://framemind.streamlit.app/) · [Quick start](#quick-start) · [How it works](#how-it-works) · [Deployment](#deployment)

</div>

FrameMind takes a YouTube link or a recording and produces a transcript, a summary, and a list of decisions, tasks, and unanswered questions. Ask a question in **Chat**, then expand **Transcript excerpts** to check the passages behind the answer.

> **Try it without API keys.** Open [the live app](https://framemind.streamlit.app/), choose **Try sample**, then select **Chat → What was decided?** The sample uses a short product meeting and prepared answers. Real recordings use the AI pipeline described below.

## Inside FrameMind

[![FrameMind overview showing the mobile launch summary, owners, decisions and open questions](assets/overview.png)](https://framemind.streamlit.app/)

| View | What you can do |
| --- | --- |
| **Overview** | Review the generated title, summary, action items, owners, deadlines, key decisions, and open questions. |
| **Transcript** | Search the transcript, highlight matching text, and see the match count. |
| **Chat** | Ask about a specific detail and inspect the retrieved excerpts. Each question runs independently, so include the topic in follow-ups. |
| **Downloads** | Save the complete notes and transcript as `meeting-report.txt`, or just the transcript as `transcript.txt`. |

<details>
<summary><strong>See the sample chat</strong></summary>

![FrameMind sample chat showing three decisions about the iOS beta and Android review](assets/chat.png)

</details>

### Analyse a recording

1. Paste a YouTube link or select **+** to upload a file.
2. Choose **English** for Whisper transcription or **Hinglish** for an English translation through Sarvam AI.
3. Select **Analyse**. Once the notes appear, try asking “Who agreed to send the invitations, and by when?”
4. Check the answer against the transcript and download the report before starting a new recording.

**Video uploads** · MP4, MOV, WebM, MKV  
**Audio uploads** · WAV, MP3, M4A, FLAC, OGG, AAC

## Quick start

Use Python 3.12 and install [FFmpeg](https://ffmpeg.org/download.html) on your system. On macOS, run `brew install ffmpeg`. Check that `ffmpeg -version` works in your terminal.

### 1. Clone and install

The examples use [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/AbhinavGuptaaa/FrameMind.git
cd FrameMind
uv venv --python 3.12
uv pip install -r requirements.txt
cp .env.example .env
```

On Windows PowerShell, use `Copy-Item .env.example .env` for the last step.

### 2. Configure the models

Edit your local `.env`. Keep real credentials out of Git and leave unused keys empty.

```dotenv
GOOGLE_API_KEY=""
WHISPER_MODEL="small"
SARVAM_API_KEY=""
SARVAM_STT_MODEL="saaras:v2.5"
```

| Variable | When you need it |
| --- | --- |
| `GOOGLE_API_KEY` | Required for real recordings. Create a [Gemini API key](https://aistudio.google.com/apikey) for titles, summaries, extraction, and chat. |
| `WHISPER_MODEL` | English transcription defaults to `small`. Try `base` if memory is limited. |
| `SARVAM_API_KEY` | Required only for Hinglish. Get a key from the [Sarvam dashboard](https://dashboard.sarvam.ai/). |
| `SARVAM_STT_MODEL` | The repository defaults to `saaras:v2.5`. See the [Sarvam compatibility note](#sarvam-compatibility) before using Hinglish. |

### 3. Start Streamlit

```bash
uv run --no-project --env-file .env streamlit run app.py
```

Open the local URL printed in your terminal, usually [localhost:8501](http://localhost:8501). The first real analysis may take longer while the embedding model and, for English, Whisper weights download.

### Command line

```bash
uv run --no-project --env-file .env python main.py
```

Loading the environment before Python starts makes the settings available when the transcription module is imported.

Enter a YouTube URL or a local path such as `recordings/team-sync.mp4`. Press Enter for English or type `hinglish`. After the report prints, ask questions until you enter `exit`, `quit`, or `q`.

## How it works

```mermaid
flowchart TD
    A[YouTube link or uploaded file] --> B[Extract audio and split into chunks]
    B --> C[English · Whisper]
    B --> D[Hinglish · Sarvam AI]
    C --> E[Transcript]
    D --> E
    E --> F[Gemini · Summary and extraction]
    E --> G[MiniLM · Embed text passages]
    G --> H[Retrieve relevant passages]
    Q[Question] --> H
    H --> I[Gemini · Answer from excerpts]
    classDef accent fill:#33265c,stroke:#ac91ff,color:#ffffff
    class E,F,I accent
```

**Audio processing.** yt-dlp retrieves YouTube audio. The upload path uses pydub and FFmpeg to produce 16 kHz mono WAV audio. FrameMind splits recordings into ten-minute chunks. For Hinglish, it further divides each chunk into 25-second requests to Sarvam.

**Notes.** LangChain connects the prompts to Gemini. The summarizer splits text into 3,000-character passages with up to 200 characters of overlap, summarizes each passage, and combines the results. Separate prompts extract tasks, decisions, and unresolved questions from the full transcript. Very long transcripts can still reach model input limits during extraction.

**Retrieval-augmented generation (RAG).** FrameMind embeds passages of up to 500 characters with 50 characters of overlap using `all-MiniLM-L6-v2` on CPU. Each question retrieves up to four similar passages for Gemini. The web prompt asks for numbered references and an explicit acknowledgment when the excerpts lack an answer. Search the transcript directly if a detail appears to be missing.

## Data handling

| | Streamlit | Command line |
| --- | --- | --- |
| Audio files | Processed in a temporary directory on the app server | Downloads and generated WAV chunks can remain on disk |
| Search index | In memory for the current recording | Persistent Chroma collection in `vector_db/` |
| Results | Interactive tabs and TXT downloads | Terminal report and chat |

**Keep CLI meetings separate.** The CLI reuses the same Chroma collection across runs. Earlier passages can surface in later answers. To isolate a new meeting, close the CLI and move the existing `vector_db/` directory to a separate location before starting again.

Whisper runs on the machine hosting FrameMind. On the hosted app, that machine is the Streamlit server. Hinglish audio is sent to Sarvam. Both language paths send transcript content to Gemini, and chat sends the question and retrieved excerpts. Use recordings you have permission to process and check names, dates, and commitments before sharing notes.

## Deployment

For Streamlit Community Cloud, select the repository's `main` branch, set the entry point to `app.py`, and choose Python 3.12. The repository includes `requirements.txt` for Python dependencies and `packages.txt` for FFmpeg.

In **Advanced settings → Secrets**, enter the four settings above as top-level TOML values with double quotes. Replace the empty strings with the keys you need. Keep the local `.env` private.

### Sarvam compatibility

The current integration uses `/speech-to-text-translate` with `saaras:v2.5`. Sarvam lists both as [deprecated](https://docs.sarvam.ai/api/getting-started/deprecations). Migrating to `saaras:v4` also requires updating the endpoint to `/speech-to-text` and sending `mode="translate"` in `core/transcriber.py`. Changing only the model setting is insufficient.

### Troubleshooting

| Symptom | First check |
| --- | --- |
| YouTube download fails | Try uploading a local copy you have permission to use. For local setup, check [yt-dlp's JavaScript runtime guide](https://github.com/yt-dlp/yt-dlp/wiki/EJS). |
| Audio conversion fails | Check that FFmpeg is installed and available on the host's PATH. |
| English transcription runs out of memory | Set `WHISPER_MODEL="base"` and restart the app to reload the model. |
| Sample works but real analysis fails | Check your API keys, model access, and quota. The sample bypasses external requests. |

## Code guide

| File | Responsibility |
| --- | --- |
| [app.py](app.py) | Streamlit interface, sample meeting, session state, exports, and in-memory chat |
| [main.py](main.py) | CLI pipeline and interactive question loop |
| [utils/audio_processor.py](utils/audio_processor.py) | Audio download, conversion, and chunking |
| [core/transcriber.py](core/transcriber.py) | Whisper and Sarvam transcription routes |
| [core/summarize.py](core/summarize.py) | Title generation and multi-stage summarization |
| [core/extractor.py](core/extractor.py) | Action items, decisions, and follow-up questions |
| [core/vector_store.py](core/vector_store.py) | Local embeddings, Chroma persistence, and similarity retrieval |
| [core/rag_engine.py](core/rag_engine.py) | Gemini client and CLI question-answering chains |

## Author

<div align="center">
  <h3>Abhinav Gupta</h3>
  <p>Computer Science Engineering<br>
  SRM Institute of Science and Technology</p>
  <a href="https://github.com/AbhinavGuptaaa">
    <img src="https://img.shields.io/badge/Abhinav%20Gupta-7045CE?style=for-the-badge&amp;logo=github&amp;logoColor=white" alt="Abhinav Gupta on GitHub">
  </a>
</div>

---

<div align="center">
  <a href="https://framemind.streamlit.app/"><img src="assets/framemind.svg" width="54" alt="FrameMind waveform"></a>
  <h3>FrameMind</h3>
  <p><strong>From recordings to searchable notes.</strong></p>
  <p>Built with Python, Whisper, Sarvam AI, Gemini, LangChain, and Streamlit.</p>
  <p>If FrameMind saves you time, consider giving the project a star.</p>
  <p>
    <a href="https://framemind.streamlit.app/">Live Application</a> ·
    <a href="https://github.com/AbhinavGuptaaa/FrameMind">GitHub Repository</a> ·
    <a href="https://github.com/AbhinavGuptaaa/FrameMind/issues">Report an Issue</a>
  </p>
</div>
