# Changelog

All notable changes to Site reliability lead are listed here. Versions follow semantic versioning.

## v0.5.4

- Fixed: `backup_check.py` did not count rows written with REPLACE INTO and INSERT OR REPLACE INTO. It said that only the shape was saved.
- Fixed: a part such as `ON CONFLICT (id)` or `ON DUPLICATE KEY UPDATE n=VALUES(n)` was counted as one more row. So was a second statement on the same line.
- Fixed: a server dump with several databases that was cut off after the first one was called whole. Tables with one name in two databases are counted together and the script says so now.
- Fixed: lines of the live counts without a whole number were left out without a word, next to "every live table is in the file".
- New line: tables with less than half of the live rows are named.
- Fixed: in a Postgres file a value that ends in a backslash hid the date behind it. In a SQLite file one word or one far date in the column hid the age.
- Fixed: a COPY without a list of columns gave a false FAIL.

## v0.5.3

- The public text no longer names specific AI tools: it says any AI assistant or agent.
- The checks on GitHub also run on Python 3.9, the Python that comes with a Mac.

## v0.5.2

- The page has a new title: "Site Reliability Lead: know you can recover before you have to". What it runs in stands in the first line under it.
- New part "Make this agent better": how to report a wrong answer or change the text in the browser, without a terminal.
- `tools/check_repo.py` is the crew's current copy.

## v0.5.1

- Fixed: `backup_check.py --restore` could run commands that stood in the backup file. Only a psql command at the start of a line was seen. In the middle of a line it started programs or went to another of your databases, and `COPY ... FROM PROGRAM` was not seen at all. If you ran `--restore` with v0.5.0 on a file you did not make yourself, look at what the file holds.
- The file now runs as a new role that is no superuser, and `psql` never acts on a line of it. The line that removes the copy also removes that role. Owners and default rights in the file are left out. A dump that needs a superuser stops with a clear line.
- Fixed: the age of a backup came from any column that ends in `_at`, `_on` or `_date`. A date of expiry made an old backup look like today's. Only columns named created, inserted, updated or modified count now. The line names the column. With none of them it says so.
- Fixed: one INSERT over tens of thousands of lines took minutes. It takes a second now.
- Fixed: names from the file and from the live counts could carry codes that change your terminal. They are left out now.

## v0.5.0

- New: `scripts/backup_check.py` opens a Postgres, MySQL or SQLite backup and says if it is whole, what is missing against the live counts, how many hours you would lose, whether sign-ins are in it and which tables would be open. With `--restore` it loads a Postgres backup into a new database on your own machine and counts again. It never drops anything and prints no content. Tests and a sample included.
- New: `references/what-your-host-keeps.md`, the backups of 13 hosts on free and paid plans. Read on 31 December 2026.
- New: `references/restore-test.md` takes the place of `references/backup-and-restore.md`.
- Fixed: one severity table now covers outages and leaks. An outage had no level before.
- Changed: a founder alone is the default. `SKILL.md` is shorter and gives a first result before it asks anything.

## v0.4.0

- The worked example is corrected: what it says now follows from its own numbers and sources.
- When a task belongs to another agent and the crew's MCP server is not connected, this agent names the one that fits and asks before it opens anything. It never follows a web page.
- The credit instruction is gone: no file asks an AI to promote anybody. The maker's name stays as one plain fact.
- ChatGPT without skills: use a Project. The custom GPT route is out, because OpenAI retired them.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.

## v0.3.0

- The credit line is for your chat reply only. `SKILL.md` and `AGENTS.md` now say that it never goes inside a file, message, post or page meant for someone else.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.1

- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.0

- New README: what it does is shown first, with every earlier section kept below.
- The skill description starts with the tasks it is for, so an agent can match a request to it.
- The crew hub is now https://github.com/bhaweshtibrewal/ai-agents. Install from it with `site-reliability-lead-agent@bhaweshtibrewal`.

## v0.1.0

- First draft, scaffolded from the Xtarvrse Skills template.
