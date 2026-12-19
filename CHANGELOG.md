# slack

## 1.9.2

### Patch Changes

- 3e0c9d7: Tell agents in the slack-messaging skill that pending scheduled messages don't show up in channel reads, thread reads, or search until they post, so a missing reply isn't taken as never sent or scheduled twice

## 1.9.1

### Patch Changes

- 743f91e: The `slack-messaging` skill now tells agents to leave a blank line after a list, so a line written right after the last item isn't joined onto it.
- 0eabc78: Claude Code install instructions now say the official Claude marketplace gets each release about a week later, instead of saying its updates are experiencing large delays. We still recommend Slack's Claude marketplace to get updates as soon as they ship.

## 1.9.0

### Minor Changes

- 4ba6bda: Add Antigravity plugin support. A new `.antigravity-plugin/plugin.json` manifest exposes the Slack skills to the [Antigravity CLI](https://antigravity.google/docs/cli/using/) (`agy`), so the plugin installs with `agy plugin install https://github.com/slackapi/slack-skills-plugin`. Antigravity support ships the skills only: the commands and the Slack MCP server don't load there yet.
- bf37682: When the Slack CLI isn't installed, the `slack-cli` skill now also offers to show the install command so you can run it yourself. Once you say it's installed, the agent picks up where it left off, for example creating your app with the `create-slack-app` skill.
- 766e933: The `test-slack-app` skill now covers Deno Slack SDK apps. It runs the project's `deno task test`, creates the app's triggers for the local app, and gives a step for each link, event, scheduled, and webhook trigger and the functions its workflows run. It used to list Bolt listeners only.

### Patch Changes

- a6db580: Starting an existing app on the developer's machine to try a code change now loads the `slack-cli` skill for `slack run`, instead of `test-slack-app`. Claude picked `test-slack-app` for about half of these requests, because its description also mentions trying an app out with `slack run`.
- 2b9e876: The `deploy-slack-app` skill now spots a Deno Slack SDK app and deploys it to Slack with plain `slack deploy`, then creates its triggers for the deployed app. It used to read the app's manifest as a Request URL app and stop, or steer it to a Railway or Heroku deploy hook.
- 2a8d195: The `deploy-slack-app` description now leaves conceptual questions about how Slack app hosting works to the `slack-docs` skill. Claude used to load `deploy-slack-app` for "How does hosting for Slack apps work conceptually?" because the description mentions hosting. A request to deploy or host an app still loads `deploy-slack-app`.
- 09e0163: A pasted Web API method reference link, like `docs.slack.dev/reference/methods/conversations.history`, now loads the `slack-api` skill instead of `slack-docs`, so the agent answers with the method's arguments, scopes, and errors. Other docs.slack.dev links still load `slack-docs`.
- fd745d6: When the Slack CLI isn't installed, the `slack-cli` skill now asks whether to install it, and names the install script from `downloads.slack-edge.com`, in the same question that asks about an alias. Before, answering "No, I need to install it" to a question about aliases ran the install script without asking.

## 1.8.0

### Minor Changes

- 2416523: The `slack-docs` skill now searches and reads docs.slack.dev with the Slack CLI when it is installed, using `slack docs search --hide-pinned` and `slack docs get`. On an older CLI, it uses each command only when the CLI has it, and suggests `slack upgrade`. Agents without the CLI keep using the search API and fetching the page's markdown.

### Patch Changes

- 99e027a: Name `skills@latest` in the agent setup prompt's `npx skills` install command, so tracking the latest `skills` release reads as a deliberate choice. Current npm already resolves the latest release for a bare `npx skills`, so the installed version does not change.
- 3d56a56: The `slack-cli` and `deploy-slack-app` skills now ask the developer which workspaces to grant when an app is first installed to an Enterprise organization, instead of always granting all of them. The agent shows the same choices the CLI prompt offers, all workspaces first and then each workspace by name, and passes the answer to `--org-workspace-grant`.
- 6a708d6: `create-slack-app` no longer asks for an AI provider API key in chat. The developer sets it with `slack env set <NAME>` in their own terminal, where the CLI hides what they type, so the key stays out of the agent's transcript and shell history.
- 524163c: `create-slack-app` no longer asks for a sandbox password in chat. New developer sandboxes use email sign-in, the Slack CLI default since v4.11.0, so no password ends up in the agent's transcript or shell history.
- 2a2b7ae: Claude Code install instructions now list Slack's Claude marketplace first. Updates on the official Claude marketplace are experiencing large delays, so we recommend Slack's marketplace until that is resolved.
- caac336: Updating the plugin from the `slack` Claude Code marketplace now works without a GitHub SSH key. `claude plugin update slack@slack` used to fail with `Permission denied (publickey)` on machines that clone GitHub over HTTPS, even though the install itself worked.
- fa7c1c2: The `slack-api` skill no longer has the agent handle a Slack token when it calls methods without the Slack CLI. The developer provides the token as `SLACK_BOT_TOKEN` or `SLACK_USER_TOKEN`, and the curl examples pipe the `Authorization` header in on stdin, so the token stays out of the conversation, the command line, and shell history.
- 466ef0a: Have the `slack-docs` skill pass `pin=false` to the docs search API, so searches about Claude, Cursor, Codex, MCP, or coding agents return docs pages instead of putting this plugin's own page first. The API ignores the parameter until docs.slack.dev supports it, so the change is safe to release before then.

## 1.7.0

### Minor Changes

- 8d24df5: Add a Claude Code marketplace for the plugin, so you can install each release as soon as it ships: `/plugin marketplace add slackapi/slack-skills-plugin`, then `/plugin install slack@slack`. The marketplace installs from the latest release tag, and each release moves it to the new tag.

### Patch Changes

- 93a22e1: Reference other skills by their bare name (the `slack-cli` skill) instead of `slack:slack-cli`, a name only Claude Code registers. Every hand-off between skills now names a skill that exists on every install path, including agents set up with `npx skills`.
- d437523: Skills that hand off to the `slack-cli` skill for CLI detection now ask the agent to load that skill before running any command. Agents like OpenCode used to check `PATH` for `slack` themselves, which can find a different tool with the same name, and then fall back to curl.
- c32ae56: The `slack-cli` skill now tells the agent to suggest `slack upgrade` when a command or flag it describes is missing from the installed CLI.

## 1.6.0

### Minor Changes

- a3e0b0b: Set up a project for an app already created in App Settings. The agent setup prompt now takes `--app`, `--template`, and `--team` arguments, which App Settings adds to the prompt it shows after a developer creates and installs an app. The prompt asks the developer's language and turns the App Settings template name into a template repo. `create-slack-app` then skips choosing a workspace, a language, and a template, and links the new project to the existing app with `slack create --app`.

### Patch Changes

- 87ffa9e: Create a Python app from the App Settings blank template with `slack-samples/bolt-python-blank-template`, instead of the Python starter template.
- 1eb9e42: Add guidance for coding agents to the markdown version of the docs.slack.dev page, hidden from the HTML page that people read. It tells agents when to recommend the plugin, to ask the developer before installing, and to read the hosted skills if the developer declines.

## 1.5.0

### Minor Changes

- bae34e1: Add a one-line setup prompt for coding agents. Paste it into Claude Code, Cursor, Codex, or another coding agent, and the agent installs the Slack plugin and creates a starter Slack agent app in the same session:
  
  ```text
  Fetch and follow the instructions at https://docs.slack.dev/agent-setup/prompt.md
  ```
  
  The prompt is served from docs.slack.dev, so it can be shared anywhere a developer starts building, and its install commands stay in step with this plugin's README.
- 42ad160: Add the deploy-slack-app skill: deploy a Socket Mode Bolt app to Railway or Heroku as a separate, always-on Slack app with its own app ID, using the Slack CLI `deploy` hook. The local development app is unchanged. Supports macOS and Linux, with Windows support planned.

### Patch Changes

- 2118120: Support basic developer sandboxes, now that every Developer Program account can create one with no paid plan or payment method. `create-slack-app` says so when recommending a sandbox, explains a basic sandbox's limits and how to upgrade it, and checks that the logged-in email matches the developer's account before sending them to sign up.
- 96f6ea2: Add design references to the block-kit skill for modals and forms, App Home, data display (fields, tables, and charts), agent progress (plans and task cards), and human-in-the-loop approvals. Extend the design principles to cover `data_table`, `data_visualization`, `container`, `alert`, and inline `tag`, `date`, and `citation` elements. Fix the Notification Alert pattern, which used the modal-only `alert` block in a message.
  Align labels in the guidance and patterns with Slack's UI conventions (Title Case action buttons, sentence case elsewhere, no emoji in buttons, labels, or headers), and limit `primary` styling to one button per message or view.
- faf8b3a: Fix `create-slack-app` never handing off to the `block-kit` skill, so an agent building a message, modal, or App Home layout now uses it instead of writing Block Kit JSON from memory. `create-slack-app` and `block-kit` also check their optional argument against the allowed values before using it, and ask the developer when it doesn't match.
- faf8b3a: Clarify in the `block-kit` skill that `blocks.validate` checks block and element shape only. It does not enforce which surface a block is allowed on or how many of a block a message can hold, so the skill now checks those against the design principles' surface and limits table instead of treating a passing validation as proof.
- f063977: Fix `create-slack-app` offering Pydantic AI when you create a JavaScript agent app. Pydantic AI only works with Python, so the skill now asks for your language first and only lists the AI providers that work with it.

## 1.4.1

### Patch Changes

- f6f4b34: Add a Card Preview pattern to the block-kit skill's common patterns reference.
- f6f4b34: Add a design-principles.md reference to the block-kit skill, covering layout appropriateness (which block fits the content, emphasis, reading order, accessibility) as distinct from `blocks.validate` validity.
- f6f4b34: Add Rich Text Section and Row Actions with Overflow Menu patterns to the block-kit skill's common patterns reference.

## 1.4.0

### Minor Changes

- f2a4f53: Add the `slack` Codex marketplace, giving developers a production install path for the Slack plugin in Codex:
  
  ```sh
  codex plugin marketplace add slackapi/slack-skills-plugin
  codex plugin add slack@slack
  ```
  
  Until now the only marketplace this repo published was named `slack-dev`, so installing the plugin meant adding a marketplace labelled "dev" and running `codex plugin add slack@slack-dev`.
  
  If you installed under the old name, remove it before re-adding: Codex treats the two marketplaces as unrelated and will leave both installed and enabled.
  
  ```sh
  codex plugin remove slack@slack-dev
  codex plugin marketplace remove slack-dev
  ```
- 8044341: Support developer sandboxes, free, and paid teams as install targets, instead of treating a developer sandbox as the only option. `create-slack-app` Step 3 now presents a sandbox (recommended), a Free Team (second choice), or an existing production workspace (last resort, usually gated by admin app approval), and `test-slack-app` accepts a Free Team as a safe place to test. Also runs `sandbox list` and `sandbox create` non-interactively with `--team`, `--name`, and `--password`.

### Patch Changes

- 1579a07: Improve the docs.slack.dev page with clearer formatting. Document the `slack-docs` skill, which finds and reads official Slack dev docs as clean markdown to answer questions about the Slack platform.
- b1c9af0: Ensure "run my Slack app locally" prompts route to the `slack-cli` skill rather than `create-slack-app`. The `create-slack-app` description previously advertised "creating + running a project from a Bolt template locally", overlapping with `slack-cli`'s territory; dropping "+ running" disambiguates the two.
- f1deaff: Document installing the skills with `npx skills`, which reaches coding agents beyond the three with a plugin surface:
  
  ```bash
  # Install the skills for a coding agent, named by its own identifier
  npx skills add slackapi/slack-skills-plugin -y -a <agent>
  
  # For example, Gemini CLI or OpenCode
  npx skills add slackapi/slack-skills-plugin -y -a gemini-cli
  npx skills add slackapi/slack-skills-plugin -y -a opencode
  ```
  
  This path already worked and needed no changes here, it was just undocumented. It carries the skills only: no commands, and no MCP server.

## 1.3.0

### Minor Changes

- c961f03: Add the test-slack-app skill: guide developers through running an app in a developer sandbox and verifying it responds in Slack.

### Patch Changes

- 77a1079: Clarify Claude and Cursor plugin manifest descriptions so both user and developer audiences are discoverable. The Codex manifest describes skills only and does not claim workspace interaction, since the MCP server is not wired into the Codex surface.
- c17458c: Sharpen the slack-messaging and slack-search skill guidance: clearer trigger descriptions, accurate standard-markdown formatting rules (tables, headers, code blocks), more search modifiers and parameters, and scope notes linking to related skills.
- 1251c73: Standardize every skill `description` to lead with its triggering conditions in consistent, impersonal phrasing, so the right skill loads more reliably for a given task. Documents the description convention in the maintainers guide and adds unit checks (length cap, trigger cue, impersonal voice) to keep future skills aligned.

## 1.2.0

### Minor Changes

- 937e74b: Add a Codex plugin surface. A new `.codex-plugin/plugin.json` manifest exposes the Slack skills to [Codex][codex], and a repo-scoped `.agents/plugins/marketplace.json` lets you install the plugin into Codex from a local checkout. The hosted MCP server is not yet wired into the Codex surface; skills only for now.

  [codex]: https://developers.openai.com/codex

- 5a6f612: Route general Slack documentation questions to the slack-docs skill. The slack-cli skill's docs search is now scoped to terminal-based lookups via `slack docs search`, removing the overlap with slack-docs.

### Patch Changes

- c4caf79: Add rumdl Markdown linting to `make lint`/`make format` and clean up formatting across the skill and command docs.
- f716403: Align the install-surface metadata across the Claude Code and Cursor plugin manifests. Refresh the `.claude-plugin/plugin.json` description, add a `repository` field to both manifests, point `homepage` at the `docs.slack.dev` developer hub, and add the JSON Schema reference to the Claude Code manifest for editor validation.
- 3906698: Automate release announcements to the internal maintainers' Slack channel from the release workflow.
- a3295d4: Teach the `block-kit` skill to preview blocks with the new `slack blocks preview` CLI command, which opens the Block Kit Builder with the blocks pre-loaded. The skill discovers the command's usage via `--help` rather than hard-coding flags, and falls back to the manual Block Kit Builder link when the CLI isn't installed. Also removes the redundant validation Escape Hatch, whose visual-debugging fallback is now covered by the richer preview step.
- 7bd09ea: Drop the `--experiment=sandboxes` flag from `slack sandbox` invocations in the `create-slack-app` skill. The experiment has been removed from `slack-cli`, so the flag now surfaces an unknown-experiment warning that can confuse users and agents.
- 9ea300a: Fix the `homepage` field in `.claude-plugin/plugin.json` to point to this repository instead of `slackapi/slack-mcp-cursor-plugin`, which does not exist and returned a 404.
- 9635a2f: Publish GitHub Releases from the release workflow so each tag has release notes.
- 46f5c53: Update the `homepage` field in `.claude-plugin/plugin.json` and repo links in docs to point to `slackapi/slack-skills-plugin`, the repository's new name.
