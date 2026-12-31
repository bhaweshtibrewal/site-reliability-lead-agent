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
    d = tempfile.mkdtemp(prefix="bc", dir="/tmp")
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
    finally:
        subprocess.run(["pg_ctl", "-D", f"{d}/data", "-m", "immediate", "stop"], capture_output=True)
        shutil.rmtree(d, ignore_errors=True)
        for k, v in keep.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
