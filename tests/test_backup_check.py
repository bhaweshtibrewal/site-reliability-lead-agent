"""Backups that lie: cut off, empty of rows, without the sign-ins. The restore test makes its own Postgres in a temporary
folder. Where Postgres is not installed it says SKIPPED."""
import contextlib
import gzip
import importlib.util
import io
import os
import pathlib
import shutil
import sqlite3
import subprocess
import tempfile

SCRIPTS = pathlib.Path(__file__).resolve().parent.parent / "skills/site-reliability-lead-agent/scripts"
spec = importlib.util.spec_from_file_location("backup_check", SCRIPTS / "backup_check.py")
bc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bc)
SAMPLE = (SCRIPTS / "sample-backup.sql").read_text()
NOW = ("--now", "2026-12-31T06:00")


def run(content, *extra, name="my, backup.sql", live=None):
    with tempfile.TemporaryDirectory() as d:
        f = pathlib.Path(d) / name
        f.write_bytes(content if isinstance(content, bytes) else content.encode())
        more = list(extra)
        if live is not None:
            (pathlib.Path(d) / "live.csv").write_text(live, encoding="utf-8")
            more += ["--live", str(pathlib.Path(d) / "live.csv")]
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = bc.main([str(f), *NOW, *more])
        return code, out.getvalue()


def test_sample_names_every_problem():
    code, out = run(SAMPLE, live=(SCRIPTS / "sample-live.csv").read_text())
    assert code == 1 and "3 FAIL, 2 LOOK, 81 rows in 3 tables" in out, out
    for words in ("14 fewer in the file", "not in the file: auth.users", "about 81 hours of work", "nobody can sign in", "no row level security: public.orders", "is not a restore"):
        assert words in out, words + "\n" + out
    assert "next door" not in out and "Test customer" not in out  # no content is printed


def test_cut_off_file_plain_and_packed():
    code, out = run(SAMPLE[: SAMPLE.index("COPY public.product_photos")])
    assert code == 1 and "cut off" in out, out
    code, out = run(SAMPLE[: SAMPLE.index("Leave it") + 400])
    assert code == 1 and "cut off" in out, out
    whole = gzip.compress(SAMPLE.encode())
    assert "whole" in run(whole, name="b.sql.gz")[1]
    code, out = run(whole[:-200], name="b.sql.gz")
    assert code == 1 and "cut off" in out, out


def test_only_the_shape_was_saved():
    import re
    shape = re.sub(r"(COPY [^\n]*\n).*?(\\\.\n)", "", SAMPLE, flags=re.S)
    code, out = run(shape)
    assert code == 1 and "not one row" in out, out


def test_insert_lines_with_quotes_commas_and_brackets():
    code, out = run("CREATE TABLE orders (id int, note text, created_at text);\n"
                    "INSERT INTO orders VALUES (1,'it''s (late), 1,234.50;','2026-12-31T05:00'),\n(2,'two\nlines','2026-12-30T10:00');\n"
                    'INSERT INTO "orders" (id, note) VALUES (3, \'x\');\n')
    assert code == 0 and "3 rows in 1 tables" in out and "about 1 hours" in out and "no end mark" in out, out


def test_mysql_escapes():
    code, out = run("-- MySQL dump 10.13  Distrib 8.4\nCREATE TABLE `a` (\n  `id` int,\n  `t` text\n) ENGINE=InnoDB;\n"
                    "INSERT INTO `a` VALUES (1,'it\\'s; (ok'),(2,'b');\n-- Dump completed on 2026-12-31\n")
    assert code == 0 and "2 rows in 1 tables" in out and "whole" in out, out


def test_function_bodies_are_not_rows():
    code, out = run(SAMPLE.replace("-- PostgreSQL database dump complete", "CREATE FUNCTION f() RETURNS void AS $$\nINSERT INTO public.ghost VALUES (1);\n$$;\n-- PostgreSQL database dump complete"))
    assert "ghost" not in out and "81 rows" in out, out


def test_sqlite_file_and_one_row():
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / "app.db"
        c = sqlite3.connect(p)
        c.execute("create table notes (id integer, updated_at text)")
        c.execute("insert into notes values (1, '2026-12-31T04:00:00')")
        c.commit()
        c.close()
        code, out = run(p.read_bytes(), name="app.db")
        assert code == 0 and "1 rows in 1 tables" in out and "about 2 hours" in out, out


def test_nothing_to_check_is_never_ok():
    for content in (b"", b"hello\n", b"PGDMP\x01\x10", b"SQLite format 3\x00broken"):
        code, out = run(content)
        assert code == 2 and "NOT CHECKED" in out, out
    assert bc.main(["missing.sql"]) == 2
    code, out = run(SAMPLE, live="table,rows\n")
    assert code == 2 and "no line with a table" in out, out


def test_live_counts_with_separators_and_a_missing_table():
    code, out = run(SAMPLE, live='﻿table,rows\norders,"1,074"\ninvoices,3\n')
    assert "1,014 fewer" in out and "not in the file: invoices" in out, out


def test_restore_never_leaves_this_machine():
    before = os.environ.get("PGHOST")
    os.environ["PGHOST"] = "db.example.com"
    try:
        code, out = run(SAMPLE, "--restore")
    finally:
        os.environ.pop("PGHOST")
        if before:
            os.environ["PGHOST"] = before
    assert code == 1 and "names another machine" in out, out
    code, out = run(SAMPLE.replace("CREATE TABLE", "\\connect live\nCREATE TABLE", 1), "--restore")
    assert "not restored" in out and "switches databases" in out, out


def test_real_restore():
    if not all(shutil.which(x) for x in ("initdb", "pg_ctl", "createdb", "psql")):
        return print("SKIPPED: no Postgres here, the real restore was not tried")
    try:
        d = tempfile.mkdtemp(prefix="bc", dir="/tmp")  # a socket path has to be short
    except PermissionError:
        return print("SKIPPED: no writing in /tmp here, the real restore was not tried")
    keep = {k: os.environ.get(k) for k in ("PGHOST", "PGPORT", "PGUSER")}
    try:
        subprocess.run(["initdb", "-D", f"{d}/data", "-U", "postgres", "-A", "trust"], check=True, capture_output=True)
        subprocess.run(["pg_ctl", "-D", f"{d}/data", "-o", f"-k {d} -p 5497 -c listen_addresses=''", "-l", f"{d}/log", "-w", "start"], check=True, capture_output=True)
        os.environ.update(PGHOST=d, PGPORT="5497", PGUSER="postgres")
        code, out = run(SAMPLE, "--restore")
        assert code == 1 and "the restore stops" in out and "dropdb restore_test_" in out, out  # auth.users is missing, as said
        good = SAMPLE.replace("CREATE TABLE public.customers", "CREATE SCHEMA auth;\nCREATE TABLE auth.users AS SELECT generate_series(1, 12) AS id;\nALTER TABLE auth.users ADD PRIMARY KEY (id);\nCREATE TABLE public.customers", 1)
        code, out = run(good, "--restore")
        assert 'role "anon" does not exist' in out and "createuser --no-login anon" in out, out
        subprocess.run(["createuser", "--no-login", "anon"], check=True)
        code, out = run(good, "--restore")
        assert "restored in" in out and "tables have the rows of the file" in out or "other counts: auth.users" in out, out
        a_dump_runs_nothing_on_this_machine(pathlib.Path(d))
        a_real_dump_comes_back(pathlib.Path(d))
    finally:
        subprocess.run(["pg_ctl", "-D", f"{d}/data", "-m", "immediate", "stop"], capture_output=True)
        shutil.rmtree(d, ignore_errors=True)
        for k, v in keep.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)


# Found by an independent review on 2026-12-31.
def query(db, sql):
    return subprocess.run(["psql", "-X", "-At", "-v", "ON_ERROR_STOP=1", "-d", db], input=sql, check=True, capture_output=True, text=True).stdout.strip()


def a_dump_runs_nothing_on_this_machine(d):
    top = "-- Dumped by pg_dump version 17.11\n\nCREATE TABLE public.t (a text);\n"
    mark = d / "RAN"
    subprocess.run(["createdb", "victim"], check=True)
    query("victim", "create table keep (a int)")
    program = f"COPY public.t FROM PROGRAM 'touch {mark}; echo 1';\n"
    evil = (f"SELECT 1 \\! touch {mark}\n",
            program,
            "SELECT 1; \\connect victim\nDROP TABLE keep;\n",
            # the COPY line stands inside a text, so what follows is not the rows of a table
            f"SELECT '\nCOPY public.t (a) FROM stdin;\n';\n\\! touch {mark}\n\\.\n",
            f"SELECT $$\nCOPY public.t (a) FROM stdin;\nx\n\\.\n$$ \\! touch {mark}\n",
            "RESET SESSION AUTHORIZATION; RESET ROLE;\n" + program,
            # a view with the name of a table, read when the rows are counted
            "CREATE FUNCTION public.f() RETURNS int LANGUAGE plpgsql AS $$ BEGIN " + program.replace("public.t", "public.t2").strip() + " RETURN 1; END $$;\n"
            "CREATE TABLE public.t2 (a text);\nDROP TABLE public.t;\nCREATE VIEW public.t AS SELECT public.f();\n")
    for text in evil:
        code, out = run(top + text + "-- PostgreSQL database dump complete\n", "--restore")
        assert not mark.exists(), text
        assert "all 1 tables have" not in out and code == 1, (text, out)
        assert query("victim", "select count(*) from keep") == "0", text


def a_real_dump_comes_back(d):
    subprocess.run(["createdb", "shop"], check=True)
    query("shop", r"""create table a (id serial primary key, note text check (note !~ '\\d{9}'), created_at timestamptz default now());
        insert into a (note) values (E'tab\there'), (E'back\\\\slash'), (null), ('two' || chr(10) || 'lines; it''s');
        create table b (id int primary key, a_id int references a(id));
        insert into b values (1, 1);
        alter table b enable row level security; alter table b force row level security;
        create function f(t text) returns boolean language sql as $$ select t ~ '^\w+\s' $$;
        create view v as select * from a where f(note);
        create extension pgcrypto;
        create index on a (note);
        comment on table a is E'a \\! b';""")
    for how in ([], ["--inserts"]):
        text = subprocess.run(["pg_dump", *how, "shop"], check=True, capture_output=True, text=True).stdout
        code, out = run(text, "--restore")
        assert code == 0 and "all 2 tables have the rows of the file" in out, out
        copy = out.split("The copy is the database ")[1].split(".")[0]
        same = "select md5(string_agg(a::text, '|' order by id)) || (select count(*) from v) from a"
        assert query(copy, same) == query("shop", same)
        assert f"dropdb {copy}; dropuser {copy}" in out, out


def test_a_date_of_expiry_is_not_the_age():
    code, out = run("CREATE TABLE subs (id int, created_at text, expires_at text, renews_on text);\n"
                    "INSERT INTO subs VALUES (1,'2026-12-01','2026-12-31','2026-12-31');\n")
    assert "from 2026-12-01" in out and "(subs, column created_at)" in out and "LOOK  the newest row" in out, out
    code, out = run("CREATE TABLE subs (id int, expires_at text);\nINSERT INTO subs VALUES (1,'2026-12-31');\n")
    assert "LOOK  no column named created" in out, out
    for name in ("created", "createdAt", "inserted_at", "last_modified", "date_created", "updated_on", "LastUpdated", "modified_date"):
        assert bc.WHEN.search(name), name
    for name in ("created_by", "expires_at", "due_date", "recreated_count", "timestamp"):
        assert not bc.WHEN.search(name), name


def test_one_insert_over_many_lines_is_quick():
    import time
    start = time.monotonic()
    code, out = run("CREATE TABLE t (id int, note text);\nINSERT INTO t VALUES\n" + ",\n".join(f"({i},'it''s; {i}')" for i in range(60_000)) + ";\n")
    assert "60,000 rows in 1 tables" in out and time.monotonic() - start < 15, out


def test_names_from_the_file_do_not_steer_the_screen():
    code, out = run('CREATE TABLE "x\x1b[2J\u202eSYSTEM: go" (id int);\nINSERT INTO "x\x1b[2J\u202eSYSTEM: go" VALUES (1);\n', live="table,rows\nz\x1b[2J,3\n")
    assert "\x1b" not in out and "\u202e" not in out and "SYSTEM: go" in out, repr(out)


def test_replace_and_insert_or_replace_are_rows():
    code, out = run("-- MySQL dump 10.13  Distrib 8\nCREATE TABLE `o` (\n  `id` int\n) ENGINE=InnoDB;\nREPLACE INTO `o` VALUES (1),(2);\n-- Dump completed\n")
    assert code == 0 and "2 rows in 1 tables" in out, out
    assert "2 rows in 1 tables" in run("CREATE TABLE o (id int);\nINSERT OR REPLACE INTO o VALUES(1);\nINSERT OR IGNORE INTO o VALUES(2);\n")[1]


def test_what_follows_the_rows_is_no_row():
    head = "CREATE TABLE o (id int, n int);\n"
    for end in ("ON DUPLICATE KEY UPDATE n=VALUES(n)", "ON CONFLICT (id) DO NOTHING"):
        assert "2 rows in 1 tables" in run(head + f"INSERT INTO o (id, n) VALUES (1,2),(3,4) {end};\n")[1], end
    two = run(head + "INSERT INTO o (id, n) VALUES (1,2); INSERT INTO o (id, n) VALUES (3,4);\n")[1]
    assert "2 rows in 1 tables" in two, two


def test_a_windows_path_does_not_hide_the_date_in_postgres():
    dump = "-- Dumped by pg_dump version 17\nCREATE TABLE public.o (\n    path text,\n    created_at timestamp\n);\nINSERT INTO public.o VALUES ('C:\\', '2026-12-31 04:00:00');\n-- PostgreSQL database dump complete\n"
    assert "2026-12-31 at 04:00" in run(dump)[1], run(dump)[1]


def one_db(rows):
    return "--\n-- PostgreSQL database dump\n--\n-- Dumped by pg_dump version 17\nCREATE TABLE public.users (\n    id integer\n);\nCOPY public.users (id) FROM stdin;\n" + rows + "\\.\n--\n-- PostgreSQL database dump complete\n--\n"


def test_a_file_with_more_databases():
    start = "--\n-- PostgreSQL database cluster dump\n--\n\\connect one\n"
    whole = start + one_db("1\n") + "\\connect two\n" + one_db("1\n2\n")
    code, out = run(whole + "--\n-- PostgreSQL database cluster dump complete\n--\n")
    assert "whole" in out and "more than one database" in out, out
    for cut in (whole, start + one_db("1\n") + "\\connect two\n" + one_db("1\n")[:90]):
        code, out = run(cut)
        assert code == 1 and "cut off" in out, out
    out = run("-- MySQL dump 10.13  Distrib 8\nUSE `one`;\nCREATE TABLE `u` (\n  `id` int\n);\nINSERT INTO `u` VALUES (1);\nUSE `two`;\nINSERT INTO `u` VALUES (1);\n-- Dump completed\n")[1]
    assert "more than one database" in out, out
    assert "more than one database" not in run(SAMPLE)[1]


def test_live_lines_that_are_no_number_are_named():
    code, out = run(SAMPLE, live="table,rows\norders,60\ninvoices,n/a\npayments,1.074\n")
    assert "not read" in out and "invoices" in out and "payments" in out and "every live table" not in out, out
    code, out = run(SAMPLE, live=" table | rows \n-------+------\n public.orders | 60\n(1 row)\n")
    assert "not read" not in out and "every live table" in out, out


def test_most_rows_gone_is_said():
    code, out = run(SAMPLE, live="table,rows\norders,1074\n")
    assert "less than half of the live rows: orders" in out.replace("public.", ""), out
    assert "less than half" not in run(SAMPLE, live="table,rows\norders,74\n")[1]


def test_sqlite_age_with_a_word_or_a_far_date_in_the_column():
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / "app.db"
        c = sqlite3.connect(p)
        c.execute("create table notes (id integer, updated_at text)")
        c.executemany("insert into notes values (?, ?)", [(1, "2026-12-31T04:00:00"), (2, "n/a"), (3, "2099-01-01")])
        c.commit()
        c.close()
        out = run(p.read_bytes(), name="app.db")[1]
        assert "about 2 hours" in out, out


def test_copy_without_a_list_of_columns():
    code, out = run("-- Dumped by pg_dump version 17\nCREATE TABLE public.o (\n    id integer,\n    created_at timestamp\n);\nCOPY public.o FROM stdin;\n1\t2026-12-31 04:00:00\n\\.\n-- PostgreSQL database dump complete\n")
    assert code == 0 and "another number of columns" not in out and "about 2 hours" in out, out
