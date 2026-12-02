# Architecture

The agent is a small assembly line. Each file does one job.

    CSV file -> data.py -> analyzer.py -> report.py -> measured report
                                |
    topic ----------------------+--> AI mode:      evidence.py -> ai.py -> Claude API
                                |                                  |
                                |                        checked answer -> report.py
                                +--> offline mode: ideas.py -> report.py

| File | Job |
|------|-----|
| `agent/__main__.py` | Reads your command and picks AI or offline mode |
| `agent/data.py` | Reads and checks the CSV file |
| `agent/analyzer.py` | Compares topics, hook styles and lengths |
| `agent/evidence.py` | Turns measured results into facts with IDs |
| `agent/ai.py` | Calls the AI and rejects unusable answers |
| `agent/ideas.py` | Offline templates |
| `agent/report.py` | Formats and labels the results |
| `tests/` | Automatic checks, with fake AI replies |

## Roadmap

1. Done: CSV analysis and offline template ideas.
2. **Now:** AI-generated ideas using your own results as context.
3. A simple web page, so no typing commands is needed.
4. Import data from social platforms through their official APIs.
5. Trend detection from permitted data sources.
