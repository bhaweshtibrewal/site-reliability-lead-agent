<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.png">
  <img src="assets/header-light.png" alt="Site Reliability Lead Agent: Find out if your backup would bring your product back, before you need it. A free, open-source AI agent by Bhawesh Tibrewal." width="100%">
</picture>

# Site Reliability Lead: know you can recover before you have to

AI SRE lead: an AI agent skill for any AI assistant or agent.

<h3>Find out if your backup would bring your product back, before you need it.</h3>

<a href="LICENSE"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-licence-dark.svg"><img src="assets/badge-licence-light.svg" alt="Licence: APACHE-2.0" height="30"></picture></a> <a href="CHANGELOG.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-version-dark.svg"><img src="assets/badge-version-light.svg" alt="Version: 0.5.4" height="30"></picture></a> <a href="https://www.npmjs.com/package/bhaweshtibrewal-crew"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-mcp-dark.svg"><img src="assets/badge-mcp-light.svg" alt="Mcp: ON NPM" height="30"></picture></a> <a href="https://bhaweshtibrewal.com/ai-agents/site-reliability-lead-agent/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-site-dark.svg"><img src="assets/badge-site-light.svg" alt="Website of the crew" height="30"></picture></a>

<h3><a href="#quick-install">Install</a> &nbsp;·&nbsp; <a href="https://github.com/bhaweshtibrewal/ai-agents">The whole AI crew</a></h3>

<p><picture><source media="(max-width: 600px)" srcset="assets/demo-phone.svg"><img src="assets/demo.svg" alt="A captured run of backup_check.py: the backup file is whole, but orders are missing, nobody could sign in and one table is open to every visitor." width="100%"></picture></p>

</div>

**Site Reliability Lead Agent** is a free, open-source AI agent skill. It opens your database backup before you need it and says what is missing, how many hours you would lose and whether anybody could still sign in. It also writes change cards with a way back and leads you through an incident. It works in any AI assistant or agent that loads the open Agent Skills format, local agents included (see [Use it with](#use-it-with)). An `AGENTS.md` copy covers other coding agents.

## What it does

<h3>What your host really keeps</h3>

<img align="right" src="assets/row-1.svg" alt="What your host really keeps: quoted from the worked example" width="470">

A dated table says what each host keeps on its free and paid plans, with the link to its own page.

<br clear="all">

<h3>Every change has a way back</h3>

<img align="right" src="assets/row-2.svg" alt="Every change has a way back: quoted from the worked example" width="470">

A change card names the before, the proof it worked and the command that undoes it.

<br clear="all">

<h3>Alerts fire before users write</h3>

<img align="right" src="assets/row-3.svg" alt="Alerts fire before users write: quoted from the worked example" width="470">

An alert on the speed budget gave warning before anyone wrote in.

<br clear="all">

<h3>Reviews name causes, not people</h3>

<img align="right" src="assets/row-4.svg" alt="Reviews name causes, not people: quoted from the worked example" width="470">

The review lists contributing causes and who fixes each by when.

<br clear="all">

**What it won't do:** day-to-day dashboards and tracing (use the [Site Reliability Engineer Agent](https://github.com/bhaweshtibrewal/site-reliability-engineer-agent)) or cutting the cloud bill (use the [Cloud Cost Controller Agent](https://github.com/bhaweshtibrewal/cloud-cost-controller-agent)).

<details>
<summary><b>Everything it does, in full</b></summary>

1. **The backup check.** Whole or cut off, rows against the live counts, hours you would lose, missing sign-ins, open tables.
2. **A real restore** on your own machine, with the time it takes.
3. **What your host keeps.** Free and paid plans of 13 hosts, from their own pages, read on 31 December 2026.
4. **Incidents.** One severity table for outages and leaks, what to do in the first two hours and a record.
5. **Change cards.** The command, the proof and the way back, before a risky change.
6. **Push to deploy.** Main is what runs, and a build that stops when a value is missing.
7. **The watch after a push** and a daily look in one line.
8. **A few alerts** on what users feel.

It prepares commands. You run or approve what changes production.

**A script makes a backup every night. Would it bring your product back?** This one is whole, has no error in the log and lets
nobody sign in:

```text
$ python3 scripts/backup_check.py scripts/sample-backup.sql --live scripts/sample-live.csv --now "2026-12-31T06:00"
  ok    whole: it has its proper end
  public.orders                               60          74   14 fewer in the file
  FAIL  live tables that are not in the file: auth.users
  LOOK  the newest row is from 2026-12-27 at 21:00 UTC (public.orders, column created_at). Restore this now and about 81 hours of work are gone
  FAIL  rows point to auth.users, which is not in the file: after a restore nobody can sign in
  FAIL  open to every visitor after a restore, granted with no row level security: public.orders
```

Shortened. It reads Postgres, MySQL and SQLite backups and prints no content. With `--restore` it loads a Postgres backup into a
new database on your own machine, counts every table and says how long it took. It never drops anything. It does not know if
the rows are right, and files are not in a database backup. No backup yet? See
[what your host really keeps](skills/site-reliability-lead-agent/references/what-your-host-keeps.md) on its free plan. Run the
script inside `skills/site-reliability-lead-agent/`.

</details>

<details>
<summary><b>Repeat the runs on this page</b></summary>

Every terminal on this page is a captured run of the files in this repo. Nothing in it was edited, long lines are only
wrapped. To repeat them:

```bash
git clone https://github.com/bhaweshtibrewal/site-reliability-lead-agent
cd site-reliability-lead-agent/skills/site-reliability-lead-agent
python3 scripts/backup_check.py scripts/sample-backup.sql --live scripts/sample-live.csv --now 2026-12-31T06:00
```

</details>

## Quick install

```bash
npx skills add bhaweshtibrewal/site-reliability-lead-agent
```

It works in any AI assistant or agent that loads the open Agent Skills format. The routes are under [Use it with](#use-it-with). Every install route is under [Install](#install).

## Use it over MCP

Load this agent, or the whole AI crew, into any AI assistant or agent that speaks MCP with the free local MCP server [bhaweshtibrewal-crew](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew).
It runs on your own machine and checks every file against the hub catalogue.

```bash
# this agent only
npx -y bhaweshtibrewal-crew --only site-reliability-lead-agent
# the whole crew
npx -y bhaweshtibrewal-crew
```

Add the line as an MCP server in your assistant's settings. Setup lines for each kind of client are in the [MCP server README](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew#readme).

<details>
<summary><b>First run, how it works and the rules it follows</b></summary>

## First run

You get a first result from what you paste or point at, before any question. Then the skill reads `.crew/profile.md` (shared
by every crew member) and `.crew/site-reliability-lead-agent.md` if they exist, asks at most 3 short questions with defaults and offers to
save the answers: the host and its plan, where the newest backup lies and which branch goes live. Skip any question, or say "reconfigure" later. No secrets are
stored, only environment variable names.

## How it works

1. The skill is one folder: `skills/site-reliability-lead-agent/SKILL.md` plus 8 reference files that load only when a step needs them.
2. The agent loads it when a request matches the skill's description, or when it is asked for by name.
3. It follows the written workflow step by step and asks only for what is missing.
4. The skill is Markdown and one Python script (standard library, no network). `--restore` uses the Postgres on your own machine. No binary, no background process and no account.

## Rules it follows

From `SKILL.md`, word for word:

- Never invent facts, numbers or quotes. What a host keeps comes with its link and date.
- A backup nobody has restored is a guess. Say so.
- Changes in production are run or approved by the owner. You prepare the exact command, the proof and the way back.
- Never print a secret: no keys, database addresses, webhook or health check addresses.
- Never go round a tool or a rule that refuses a production write.

</details>

<details>
<summary><b>When to use it and example prompts</b></summary>

## When to use it

The skill loads when a request looks like one of these:

- "We just pushed to main. Is it live and healthy?"
- "Write the change card for rotating the database password."
- "Are our backups working? When did we last test a restore?"
- "Something is wrong in production." (start an incident record now)
- "Plan launch day." or "Plan the move of our database to another region."
- "Will we hit a free-tier limit this month?"

## Example prompts

```text
We just pushed to main. Run the deploy watch plan and tell me when it is really live.
Write a change card for rotating our database admin key, with proof and rollback.
We think someone accessed another customer's data. Open an incident record and start the clocks.
Set service level objectives for our API from the logs we already have, with an error budget and alerts.
Connect this repo so a push to main deploys it, with a build that stops when a required value is missing.
```

</details>

<details>
<summary><b>Use it with any AI assistant or agent</b></summary>

## Use it with

Site Reliability Lead Agent is one folder in the open Agent Skills format (`skills/site-reliability-lead-agent/SKILL.md`), so any AI assistant or agent that loads that format can use it as a skill. This repo's CI checks the format with the Agent Skills validator.

| Where you work | How to add it |
| --- | --- |
| A coding agent that loads skills | Copy `skills/site-reliability-lead-agent/` into `.agents/skills/` in the project or `~/.agents/skills/` for every project, or into the skills folder your agent's docs name |
| An assistant with a plugin marketplace | `/plugin marketplace add bhaweshtibrewal/ai-agents` then `/plugin install site-reliability-lead-agent@bhaweshtibrewal` |
| A chat assistant that takes skill uploads | Upload the folder, a `.zip` of it (ready on the [latest release](https://github.com/bhaweshtibrewal/site-reliability-lead-agent/releases/latest)) or `SKILL.md` as a skill, with code execution on where it asks |
| A chat assistant without skills | Add `SKILL.md` to a project and ask it to follow the file |
| Any assistant that speaks MCP | Add `npx -y bhaweshtibrewal-crew --only site-reliability-lead-agent` as an MCP server |
| A local agent on a local model | Copy the folder into the agent's skills folder, the same way as a coding agent |
| Any other agent | Point it at `AGENTS.md`, or paste `SKILL.md` into its instructions |

One copy into the shared `.agents/skills/` folder serves every agent that reads it:

```bash
git clone https://github.com/bhaweshtibrewal/site-reliability-lead-agent
mkdir -p ~/.agents/skills && cp -R site-reliability-lead-agent/skills/site-reliability-lead-agent ~/.agents/skills/
```

Helper scripts run only where the agent can run code. Some hosted assistants give them no internet access.

</details>

<details>
<summary><b>FAQ</b></summary>

## FAQ

### What is Site Reliability Lead Agent?

Site Reliability Lead Agent is a free, open-source AI agent skill published as part of Bhawesh Tibrewal's AI Crew. It opens your database backup before you need it and says what is missing, how many hours you would lose and whether anybody could still sign in. It also writes change cards with a way back and leads you through an incident.

### Does Site Reliability Lead Agent work with my AI assistant?

Yes. Site Reliability Lead Agent is a skill in the open Agent Skills format, so any AI assistant or agent that loads `SKILL.md` folders can use it: coding agents, chat assistants that take skill uploads and local agents. One that does not load skills can follow `AGENTS.md`. Every route is under [Use it with](#use-it-with).

### Can Site Reliability Lead Agent run with a local model?

Yes, through any local agent that loads skills. Copy the folder into `~/.agents/skills/` (or the folder that agent's docs name), then start the agent on a local model.

### How is Site Reliability Lead Agent installed?

Run `npx skills add bhaweshtibrewal/site-reliability-lead-agent`. The other routes are under [Install](#install): a plugin marketplace, a manual copy or `AGENTS.md`.

### Is Site Reliability Lead Agent free?

Yes. It is licensed under Apache-2.0, so it can be used, changed and shared, in commercial work too.

</details>

<details>
<summary><b>Every install route</b></summary>

## Install

### 1. From the crew marketplace (all agents)

```text
/plugin marketplace add bhaweshtibrewal/ai-agents
/plugin install site-reliability-lead-agent@bhaweshtibrewal
```

### 2. From this repo alone

```text
/plugin marketplace add bhaweshtibrewal/site-reliability-lead-agent
/plugin install site-reliability-lead-agent@site-reliability-lead-agent
```

### 3. `npx skills add`

```bash
npx skills add bhaweshtibrewal/site-reliability-lead-agent
```

### 4. Manual copy

```bash
git clone https://github.com/bhaweshtibrewal/site-reliability-lead-agent
cp -R site-reliability-lead-agent/skills/site-reliability-lead-agent ~/.agents/skills/
```

For one project only, copy into `<project>/.agents/skills/` instead. An agent that reads skills from another folder names it in its docs.

### 5. Any other AI assistant or agent

Copy `skills/site-reliability-lead-agent/` into `.agents/skills/` (one project) or `~/.agents/skills/` (all projects). The routes are
under [Use it with](#use-it-with). An agent that does not load skills can follow `AGENTS.md`.

Installer commands change between versions. If one fails, check it against your tool's docs.

</details>

<details>
<summary><b>Repo layout and checks</b></summary>

## Repo layout

```text
skills/site-reliability-lead-agent/SKILL.md          the workflow (Agent Skills format)
skills/site-reliability-lead-agent/references/       tables, templates and the worked example
skills/site-reliability-lead-agent/scripts/          the scripts the skill runs
tests/                            plain-assert tests (python3 tests/run_all.py)
AGENTS.md                         the same workflow for other agents
tools/check_repo.py               lint: leaks, ids, contact details, house style
.claude-plugin/plugin.json        plugin manifest
.claude-plugin/marketplace.json   single-plugin marketplace
.github/workflows/check.yml       CI: lint, skill format check, gitleaks
CHANGELOG.md                      release notes
assets/                           header, demo and social preview images
llms.txt                          a short map of this repo for coding agents
CITATION.cff                      how to cite this repo
.github/repo-meta.json            GitHub description and topics
```

## Checking the repo

```bash
export CHECK_BANNED_WORDS=path/to/banned-words.txt   # your own private list, one word per line, never committed
python3 tools/check_repo.py --generic   # --generic: the video-study checks (post ids, view counts, captions) are off
gitleaks detect --source .
python3 tests/run_all.py   # the restore test needs Postgres, else it says SKIPPED
pip install skills-ref && agentskills validate skills/site-reliability-lead-agent   # the skills-ref package installs agentskills
```

In CI the word list comes from the `CHECK_BANNED_WORDS` repo secret (the words themselves, one per line) and the
allow list from the `CHECK_ALLOW_PATTERNS` repo secret (one pattern per line).

</details>

## Make this agent better

Did it get something wrong? You can help from your browser. No terminal and no setup.

- **Tell us what went wrong:** [open the form](https://github.com/bhaweshtibrewal/site-reliability-lead-agent/issues/new?template=agent-got-it-wrong.yml&agent=Site%20Reliability%20Lead%20Agent). It asks three things: what you asked, what came back and what you expected.
- **Fix the words yourself:** [open this agent's text](https://github.com/bhaweshtibrewal/site-reliability-lead-agent/edit/main/skills/site-reliability-lead-agent/SKILL.md), change it and press the green button. GitHub makes
  your own copy and the pull request.
- **Suggest an agent we do not have:** [open the form](https://github.com/bhaweshtibrewal/ai-agents/issues/new?template=request-an-agent.yml).

Every report gets an answer or a fix within 15 days. [How it works, in one page](https://github.com/bhaweshtibrewal/ai-agents/blob/main/CONTRIBUTING.md).

## About the maker

Built by **Bhawesh Tibrewal**, an AI entrepreneur helping the world adapt to AI. His ventures:

- **[Xtarvrse](https://xtarvrse.com)**: starts and runs AI companies, one for each problem people face with AI.
- **[Quayutec](https://quayutec.com)**: one room where AI agents, tools and people work together.
- **[Xtarwall](https://xtarwall.com)**: agentic security for everything you ship.

Want help getting more from this skill, or a version tuned to your team? Connect with Bhawesh on
[LinkedIn](https://www.linkedin.com/in/bhaweshtibrewal), [GitHub](https://github.com/bhaweshtibrewal) or
[bhaweshtibrewal.com](https://bhaweshtibrewal.com).

## Licence

Apache License 2.0. See `LICENSE` and `NOTICE`. To cite this repo, use `CITATION.cff`.

Site Reliability Lead Agent, Copyright 2026 Bhawesh Tibrewal.

> **See every agent in Bhawesh Tibrewal's AI Crew:** [the crew hub](https://github.com/bhaweshtibrewal/ai-agents) · [the website with every agent](https://bhaweshtibrewal.com/ai-agents/)
