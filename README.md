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

> Use this when you want an explanation before deciding what to change.
>
> #### Example usage
>
> ```text
> /ksr-ask Why does the checkout test fail?
> ```
>
> #### Installation
>
> ```bash
> npx skills add 'git@github.com:kowsar89/ksr-skills.git' -s ksr-ask
> ```

</details>

<details>
<summary><strong>ksr-local-by-flywheel</strong> — Work with WordPress sites in Local.</summary>

<br>

> The skill runs automatically when you mention a LocalWP site.
>
> #### Example usage
>
> ```text
> List the active plugins on mysite.local.
> ```
>
> #### Installation
>
> ```bash
> npx skills add 'git@github.com:kowsar89/ksr-skills.git' -s ksr-local-by-flywheel
> ```

</details>

<details>
<summary><strong>ksr-commit-changes</strong> — Review changes since a specific commit.</summary>

<br>

> Pass a GitHub PR or GitLab MR number or URL, followed by a commit SHA. The skill creates an HTML diff where you can leave feedback. It excludes merges from the target branch.
>
> #### Example usage
>
> ```text
> /ksr-commit-changes 2572 d1591b3d
> ```
>
> #### Installation
>
> ```bash
> npx skills add 'git@github.com:kowsar89/ksr-skills.git' -s ksr-commit-changes
> ```

</details>

<details>
<summary><strong>ksr-audio-video</strong> — Analyze local audio and video files.</summary>

<br>

> Ask about a recording to trigger the skill. It uses a transcript and, for video, timestamped frames. For [Soniox](https://soniox.com), set `SONIOX_API_KEY`. Ask for local transcription to use faster-whisper. The skill checks for FFmpeg, Python and the transcription engine and offers to install missing dependencies.
>
> #### Example usage
>
> ```text
> Summarize ~/Videos/feedback.mp4 and timestamp each suggestion.
> ```
>
> #### Installation
>
> ```bash
> npx skills add 'git@github.com:kowsar89/ksr-skills.git' -s ksr-audio-video
> ```

</details>

<details>
<summary><strong>ksr-screenshot</strong> — Capture and annotate screenshots.</summary>

<br>

> Ask for a screenshot or provide an existing image. The skill can crop, redact secrets and add arrows, boxes, underlines, labels or numbered steps. It checks for Python, Pillow and Playwright MCP and offers to install missing dependencies.
>
> #### Example usage
>
> ```text
> Test checkout on shop.local and mark each step in the screenshots.
> ```
>
> #### Installation
>
> ```bash
> npx skills add 'git@github.com:kowsar89/ksr-skills.git' -s ksr-screenshot
> ```

</details>
