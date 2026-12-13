# ksr-skills

![Claude Code supported](https://img.shields.io/badge/Claude_Code-supported-D97757) ![Codex supported](https://img.shields.io/badge/Codex-supported-0969DA) ![5 skills](https://img.shields.io/badge/skills-5-238636)

A personal collection of skills for Claude Code and Codex.

## Install

Run this from your project directory to install all five skills.

```bash
npx skills add 'git@github.com:kowsar89/ksr-skills.git' -s '*'
```

## Skills

Expand a skill for an example and its install command. In Codex, replace the leading `/` in Claude Code commands with `$`.

<details>
<summary><strong>ksr-ask</strong> — Ask a question without changing files.</summary>

<br>

<table>
<tr><td colspan="2">Use this when you want an explanation before deciding what to change.</td></tr>
<tr><th align="left">Example usage</th><td><code>/ksr-ask Why does the checkout test fail?</code></td></tr>
<tr><th align="left">Installation</th><td><code>npx skills add 'git@github.com:kowsar89/ksr-skills.git' -s ksr-ask</code></td></tr>
</table>

</details>

<details>
<summary><strong>ksr-local-by-flywheel</strong> — Work with WordPress sites in Local.</summary>

<br>

<table>
<tr><td colspan="2">The skill runs automatically when you mention a LocalWP site.</td></tr>
<tr><th align="left">Example usage</th><td><code>List the active plugins on mysite.local.</code></td></tr>
<tr><th align="left">Installation</th><td><code>npx skills add 'git@github.com:kowsar89/ksr-skills.git' -s ksr-local-by-flywheel</code></td></tr>
</table>

</details>

<details>
<summary><strong>ksr-commit-changes</strong> — Review changes since a specific commit.</summary>

<br>

<table>
<tr><td colspan="2">Pass a GitHub PR or GitLab MR number or URL, followed by a commit SHA. The skill creates an HTML diff where you can leave feedback. It excludes merges from the target branch.</td></tr>
<tr><th align="left">Example usage</th><td><code>/ksr-commit-changes 2572 d1591b3d</code></td></tr>
<tr><th align="left">Installation</th><td><code>npx skills add 'git@github.com:kowsar89/ksr-skills.git' -s ksr-commit-changes</code></td></tr>
</table>

</details>

<details>
<summary><strong>ksr-audio-video</strong> — Analyze local audio and video files.</summary>

<br>

<table>
<tr><td colspan="2">Ask about a recording to trigger the skill. It uses a transcript and, for video, timestamped frames. For <a href="https://soniox.com">Soniox</a>, set <code>SONIOX_API_KEY</code>. Ask for local transcription to use faster-whisper. The skill checks for FFmpeg, Python and the transcription engine and offers to install missing dependencies.</td></tr>
<tr><th align="left">Example usage</th><td><code>Summarize ~/Videos/feedback.mp4 and timestamp each suggestion.</code></td></tr>
<tr><th align="left">Installation</th><td><code>npx skills add 'git@github.com:kowsar89/ksr-skills.git' -s ksr-audio-video</code></td></tr>
</table>

</details>

<details>
<summary><strong>ksr-screenshot</strong> — Capture and annotate screenshots.</summary>

<br>

<table>
<tr><td colspan="2">Ask for a screenshot or provide an existing image. The skill can crop, redact secrets and add arrows, boxes, underlines, labels or numbered steps. It checks for Python, Pillow and Playwright MCP and offers to install missing dependencies.</td></tr>
<tr><th align="left">Example usage</th><td><code>Test checkout on shop.local and mark each step in the screenshots.</code></td></tr>
<tr><th align="left">Installation</th><td><code>npx skills add 'git@github.com:kowsar89/ksr-skills.git' -s ksr-screenshot</code></td></tr>
</table>

</details>
