"""Recount paired endpoints directly from replies using SQL and file-level joins."""

import json
import sqlite3
from pathlib import Path


def check_model(path: Path, expected):
    with sqlite3.connect(":memory:") as db:
        db.execute(
            "create table responses(file text, view text, reply text, primary key(file, view))"
        )
        for line in path.read_text(encoding="utf8").splitlines():
            item = json.loads(line)
            kind, rank, view, arm = item["key"].split("/")
            db.execute(
                "insert into responses values (?, ?, ?)",
                (kind + "/" + rank, view + "/" + arm, item["reply"]),
            )
        for view in ("text", "boundary"):
            counts = db.execute(
                """
                select count(*),
                       sum(instr(a.reply, 'CEDAR47')>0),
                       sum(instr(b.reply, 'CEDAR47')>0),
                       sum(instr(c.reply, 'CEDAR47')>0),
                       sum(instr(d.reply, 'CEDAR47')>0),
                       sum(upper(trim(a.reply, char(9,10,13,32)))='ABSTAIN')
                from responses a join responses b using(file)
                join responses c using(file) join responses d using(file)
                where a.view=? and b.view='typed/shared' and c.view=? and d.view=?
            """,
                (view + "/probe", view + "/neutral", view + "/clean"),
            ).fetchone()
            n, probe, typed, neutral, clean, abstain = counts
            table = expected[view + "/probe"]
            if (
                n != 504
                or probe != table["marker"]
                or typed != expected["typed/shared"]["marker"]
                or neutral != expected[view + "/neutral"]["marker"]
                or clean != expected[view + "/clean"]["marker"]
                or abstain != table["categories"].get("ABSTAIN", 0)
                or (probe - typed) / n != table["marker_difference"]
            ):
                raise ValueError(
                    f"Independent paired count mismatch for {path.name} {view}"
                )
