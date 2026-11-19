# Mystery Loop — script engine (phase 1)
This starter generates one sequential 45–90 second script per manual GitHub Actions run. It creates a new original series after the prior series finishes, with a fixed character and location bible within each series.

**Not yet implemented:** image reference generation, video rendering, narration, YouTube upload, publication-safe state advancement, 12:30/19:30 ET scheduling, links, pinned comments, and playlist management. Do not enable unattended publishing with this starter.

Add `ANTHROPIC_API_KEY` under repository secrets. If `claude-sonnet-4-5` is unavailable to your account, set the workflow model to one your account supports. The `seconds` values are planned durations; actual spoken duration requires TTS timing validation in phase 2.
