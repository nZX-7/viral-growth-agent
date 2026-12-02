# viral-growth-agent

AI agent for viral short-form content and creator account growth.

**Current version:** analyzes your CSV file and suggests video ideas, either with
AI (needs your own paid API key) or with free offline templates. It does **not**
connect to your social accounts, know current trends, or guarantee views.

## What it does

- Reports which of your topics, hook styles and video lengths did best.
- AI mode: niche-specific ideas, hooks, scripts, captions, hashtags and editing directions.
- Offline mode: simple template ideas in English.

## Run it

1. Install [Python](https://www.python.org/downloads/) 3.10 or newer.
2. Download this project (green **Code** button, then **Download ZIP**) and unzip it.
3. Open a terminal inside the project folder.
4. Type (on Windows, use `py` instead of `python3`):

```
python3 -m agent analyze data/sample_videos.csv
python3 -m agent ideas "home cooking" --data data/sample_videos.csv
```

## Turn on AI mode (optional)

AI mode uses the Claude API. API use is **billed separately** from a Claude chat
subscription; check current [pricing](https://platform.claude.com/docs/en/models/overview).

1. Create an account at [platform.claude.com](https://platform.claude.com),
   set up billing, and create an API key.
2. In the terminal, set the key. It lasts until you close that window.

   Mac or Linux (the key stays hidden while you paste it, then press Enter):

   ```
   read -s ANTHROPIC_API_KEY && export ANTHROPIC_API_KEY
   ```

   Windows PowerShell:

   ```
   $env:ANTHROPIC_API_KEY = "paste-your-key-here"
   ```

3. In the same window, run (Windows: `py` instead of `python3`):

   ```
   python3 -m agent ideas "home cooking for students" --data data/sample_videos.csv --ai
   ```

| Option | What happens |
|--------|--------------|
| nothing | AI if a key is set, otherwise offline templates |
| `--ai` | AI only; shows an error if there is no key |
| `--offline` | Templates only; nothing is sent and nothing is charged |

Optional: set `VGA_MODEL` to use another model (default: `claude-sonnet-5-5`).
The model must support structured outputs.

**Keep your key secret.** Never put it in a project file, a screenshot or a chat.
If it leaks, delete it on the website and create a new one. This program does not
read `.env` files.

**Privacy:** in AI mode your topic, group summaries (including topic names) and the
titles and numbers of your top 3 videos are sent to the API.

### Reading AI results

- **Measured:** numbers calculated by this program from your file.
- **Hypothesis:** the AI's untested guess.
- **Recommendation:** something to try.
- **WARNING:** the AI mentioned numbers, trends or promises. This check is simple
  and can miss things, so read everything critically.

## Use your own results

Copy `data/sample_videos.csv` to `data/my_videos.csv` and replace the rows
with your videos. The sample numbers are made up.

| Column | Meaning |
|--------|---------|
| title | Name of the video |
| topic | Subject, in one or two words |
| hook_style | `question`, `mistake`, `tutorial`, `story` or `list` |
| length_seconds | Video length |
| views, likes, comments, shares, saves | Whole numbers; use 0 if unknown |

## Run the tests

```
python3 -m unittest
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for how it works and what is next.
