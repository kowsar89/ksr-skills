## Install

Install all skills globally:

```bash
npx skills add 'git@github.com:kowsar89/ksr-skills.git' -g -s '*' --force
```

Install a specific skill globally, then use it as shown. Examples use Claude Code's `/<name>`; in Codex, use `$<name>`.

1. **ksr-ask**: Ask-only mode; answers without making changes.

   ```bash
   npx skills add 'git@github.com:kowsar89/ksr-skills.git' -g -s ksr-ask --force
   ```

   Usage: `/ksr-ask <question>`, e.g. `/ksr-ask why does the checkout test fail?`

2. **ksr-local-by-flywheel**: Work on Local (LocalWP) WordPress sites.

   ```bash
   npx skills add 'git@github.com:kowsar89/ksr-skills.git' -g -s ksr-local-by-flywheel --force
   ```

   Usage: runs on its own when a task mentions a Local site, e.g. `List the active plugins on mysite.local`

3. **ksr-commit-changes**: Show what changed in a GitLab MR or GitHub PR after a commit, without target-branch merges, as a diff-view HTML page with feedback.

   ```bash
   npx skills add 'git@github.com:kowsar89/ksr-skills.git' -g -s ksr-commit-changes --force
   ```

   Usage: `/ksr-commit-changes <MR/PR number or URL> <commit SHA>`, e.g. `/ksr-commit-changes 2572 d1591b3d`

4. **ksr-audio-video**: Watch or listen to a local audio or video file through timestamped frames and a transcript of its speech, quiet speech included, then do what you ask with it. Transcribes with [Soniox](https://soniox.com) (set `SONIOX_API_KEY`), or locally with faster-whisper when you ask for local or Whisper transcription. Checks for ffmpeg, Python and the chosen engine first and offers to install what is missing.

   ```bash
   npx skills add 'git@github.com:kowsar89/ksr-skills.git' -g -s ksr-audio-video --force
   ```

   Usage: runs on its own when you ask about an audio or video file, e.g. `What does the narrator say in ~/Videos/feedback.mp4?` or `Summarise ~/Music/call.mp3`

5. **ksr-screenshot**: Take screenshots of web pages with Playwright MCP and mark them up with thin, minimal arrows, boxes, underlines, labels and numbered steps, redact secrets, and crop. Checks for Python, Pillow and Playwright MCP first and offers to install what is missing.

   ```bash
   npx skills add 'git@github.com:kowsar89/ksr-skills.git' -g -s ksr-screenshot --force
   ```

   Usage: runs on its own when a task needs screenshots, e.g. `Test the checkout on shop.local and include annotated screenshots in the report` or `Circle the error in ~/Pictures/bug.png`
