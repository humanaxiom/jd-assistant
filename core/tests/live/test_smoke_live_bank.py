"""Live smoke — the REAL Bank must reconcile end to end, or this fails loudly.

Run with ``make smoke``. Unlike everything in ``tests/integration``, this reads the LIVE
database (``DATABASE_URL``): no fixtures, no seeding, no mocks. It exists because this
project repeatedly produced numbers that were internally consistent and wrong — the only
answer to which is a check anyone can run against the system itself, including a
reviewer
who trusts none of the documentation.

What it asserts, in the order review demanded — *parsing, dedup, categorize,
filterable*:

1. **Every document is accounted for.** unreadable + behind-a-role + gap buckets ==
   the archive, exactly. A single unaccounted document fails the run.
2. **The gap reconciles.** Its buckets sum to its total — "de-duplicated" can never
   again absorb documents nobody has explained.
3. **Membership is a union.** Every role reachable by any single signal is in the
   collection; the filename-only regression (45 roles reported where ~211 exist) cannot
   silently return.
4. **Random documents are findable.** A sample of the archive, each found by exact
   filename through the same query the archive browser uses — the "anyone scanning
   random documents" test, automated.
5. **Library search (Track I1), through the HTTP route.** A deterministic sample of live
   roles is found by exact title; the 22-query ``search_eval_v1`` set meets its recall
   floor; a dead embed host still returns title hits plus a banner; the archive tab
   finds a document by its current parsed title.
7. **CUPE export (Tracks J1 + J2).** Live CUPE / APSA roles export on their own form
   and re-parse; a 14-function CUPE draft authored through the Builder's routes (HR's
   Dec-2024 sample shape) exports whole — split, frequencies, ticks, table rows,
   section 13 — and re-parses whole (parser v9 lifted the twelve-function ceiling,
   HR-263); a
   live CUPE role clones into the J2 form through the route and round-trips; every
   live CUPE role still clones and reassembles. Read-only: the row count is checked.
6. **Builder search (Track I2), through the HTTP route.** Migration 0007's trigram
   indexes exist and are valid; a dead embed host keeps the title hits plus a banner;
   no document title hit comes from a superseded parse; the two typo queries find a
   relevant role in the top 10 of BOTH boxes; Builder p95 over a fixed 24-query sample
   is within HR-242's budget and the Builder clears the ``search_eval_v1`` floor.

Marked ``live``: never part of ``make gates`` or CI (CI has no Bank). Skips, loudly,
when ``DATABASE_URL`` is unset rather than passing vacuously.
"""

from __future__ import annotations

import os
import re
import uuid

import pytest

# Module-level on purpose: with `from __future__ import annotations`, FastAPI resolves
# the `request: Request` annotation of the auth override from module globals. Imported
# inside the fixture it is unresolvable, `request` becomes a required QUERY param, and
# every route call 422s (that is how these smoke tests first failed).
from fastapi import Request
from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from src.jd_bank.composer.persist import COMPOSED_ORIGIN
from src.jd_bank.library import (
    build_funnel,
    build_gap,
    family_for,
    list_roles,
    list_source_jds,
    membership_coverage,
    resolve_members,
)
from src.jd_bank.library.families import _membership_predicates
from src.jd_bank.library.funnel import _CURRENT
from src.jd_bank.library.scopes import WHOLE_BANK

pytestmark = pytest.mark.live

_DB = os.environ.get("DATABASE_URL", "")

#: How many random documents the findability sample checks. Small enough to run in
#: seconds; a failure of ANY single one fails the smoke.
SAMPLE = 100


@pytest.fixture
async def session():  # type: ignore[no-untyped-def]
    if not _DB:
        pytest.skip("DATABASE_URL is not set — the live smoke needs the real Bank")
    engine = create_async_engine(_DB)
    maker = async_sessionmaker(engine, expire_on_commit=False)
    async with maker() as s:
        yield s
    await engine.dispose()


async def test_every_document_in_the_live_bank_is_accounted_for(session) -> None:  # type: ignore[no-untyped-def]
    """unreadable + behind-a-role + gap == the archive. Nothing outside the three."""
    funnel = await build_funnel(session, WHOLE_BANK)
    stage = {s.key: s for s in funnel.stages}
    gap = await build_gap(session, WHOLE_BANK)

    assert stage["documents"].count > 0, "an empty Bank is a broken smoke, not a pass"
    assert (
        stage["documents"].count == stage["parsed"].count + stage["parsed"].lost
    ), "documents = readable + unreadable, exactly"
    assert (
        stage["parsed"].count == stage["in_role"].count + gap.total
    ), "readable = behind-a-role + the gap, exactly"
    assert gap.reconciles, (
        "the gap's buckets no longer sum to its total — a document has fallen outside "
        "every named bucket, which is the exact failure this smoke exists to catch"
    )
    accounted = stage["parsed"].lost + stage["in_role"].count + gap.total
    assert accounted == stage["documents"].count


async def test_the_role_side_reconciles_and_units_are_labelled(session) -> None:  # type: ignore[no-untyped-def]
    """Roles ≥ approvable ≥ published, and every stage names its unit."""
    funnel = await build_funnel(session, WHOLE_BANK)
    stage = {s.key: s for s in funnel.stages}
    assert stage["roles"].count >= stage["approvable"].count >= stage["published"].count
    assert all(s.unit in {"documents", "roles"} for s in funnel.stages)
    # Documents and roles are different units, and the page must say which is which —
    # 14,565 → 2,493 → 129 was read as one series in review, and the last is roles.
    assert stage["in_role"].unit == "documents"
    assert stage["roles"].unit == "roles"


async def test_collection_membership_is_a_true_union_of_its_signals(session) -> None:  # type: ignore[no-untyped-def]
    """Every role any single signal matches is a member. The filename-only regression —
    45 roles reported where ~211 exist, because 65% of filenames carry no code — cannot
    silently return."""
    family = family_for("it")
    assert family is not None
    members = await resolve_members(session, family)
    predicates, params = _membership_predicates(family)
    assert len(predicates) >= 3, "classification, title and department must all be live"
    for predicate in predicates:
        rows = await session.execute(
            text(f"""
                WITH cur AS ({_CURRENT}),
                doc AS (
                  SELECT c.cluster_id, d.filename,
                         c.content->>'title' AS title,
                         c.content->>'department' AS department
                  FROM cur c
                  LEFT JOIN LATERAL jsonb_array_elements(c.source_document_ids) s
                    ON TRUE
                  LEFT JOIN source_documents d ON d.id = (s.value->>'source_id')::uuid
                )
                SELECT DISTINCT cluster_id FROM doc WHERE {predicate}
            """),
            params,
        )
        matched = {row[0] for row in rows}
        stragglers = matched - members - set(family.exclude)
        assert not stragglers, (
            f"{len(stragglers)} roles matched by a membership signal are not in the "
            "collection — the union has silently regressed to a subset of its signals"
        )
    coverage = await membership_coverage(session, family)
    assert coverage.members == len(members)
    assert (
        coverage.total_roles == coverage.members + coverage.unmatched
    ), "member + unmatched must equal the Bank — the blind spot is reported, not lost"


#: Wall-time budget for the IT collection page through the route. MEASURED 2026-11-20:
#: 24–26 s before the one-pass coverage rewrite, ~0.7 s of queries after it.
COLLECTION_PAGE_BUDGET_S = 5.0


async def test_collection_coverage_matches_signal_by_signal_sql_and_is_fast(  # type: ignore[no-untyped-def]
    library, session
) -> None:
    """The one-pass coverage must say exactly what evaluating each signal on its own
    says — checked here with the ORIGINAL per-signal SQL (a ``NOT IN`` anti-join for the
    blind spot) as the oracle, over the whole live Bank — and the page must load
    within budget."""
    import time

    from src.jd_bank.library.families import _signals

    family = family_for("it")
    assert family is not None
    signals, params = _signals(family)
    doc_cte = f"""
        WITH cur AS ({_CURRENT}),
        doc AS (
          SELECT c.cluster_id, d.filename,
                 c.content->>'title' AS title, c.content->>'department' AS department
          FROM cur c
          LEFT JOIN LATERAL jsonb_array_elements(c.source_document_ids) s ON TRUE
          LEFT JOIN source_documents d ON d.id = (s.value->>'source_id')::uuid
        )
    """
    coverage = await membership_coverage(session, family)
    assert [s.label for s in coverage.signals] == [s.label for s in signals]
    for signal, reported in zip(signals, coverage.signals, strict=True):
        used = {k: v for k, v in params.items() if f":{k}" in signal.predicate}
        matched = (
            await session.execute(
                text(
                    f"{doc_cte} SELECT count(DISTINCT cluster_id) FROM doc "
                    f"WHERE {signal.predicate}"
                ),
                used,
            )
        ).scalar()
        blind = (
            await session.execute(
                text(
                    f"{doc_cte} SELECT count(DISTINCT cluster_id) FROM doc WHERE "
                    f"cluster_id NOT IN (SELECT cluster_id FROM doc "
                    f"WHERE NOT ({signal.blind}))"
                )
            )
        ).scalar()
        assert (reported.roles, reported.unevaluable) == (matched, blind), signal.label

    started = time.perf_counter()
    resp = await library.get("/jd-bank/ui/collection/it")
    elapsed = time.perf_counter() - started
    assert resp.status_code == 200
    assert elapsed <= COLLECTION_PAGE_BUDGET_S, f"/collection/it took {elapsed:.1f} s"


async def test_random_documents_are_findable_in_the_archive_browser(session) -> None:  # type: ignore[no-untyped-def]
    """The 'anyone scanning random documents' test, automated: a sample of the real
    archive, each document found by exact filename through the same query the archive
    browser page uses. One miss fails the smoke."""
    rows = await session.execute(
        text(
            "SELECT filename FROM source_documents"
            f" WHERE filename IS NOT NULL ORDER BY random() LIMIT {SAMPLE}"
        )
    )
    filenames = [row[0] for row in rows]
    assert len(filenames) > 0
    for filename in filenames:
        page = await list_source_jds(session, q=filename)
        assert page.total >= 1, (
            f"{filename!r} exists in the archive but the browser search cannot find "
            "it — a document the UI cannot reach is missing in every way that matters"
        )


async def test_no_document_is_judged_under_the_wrong_template(session) -> None:  # type: ignore[no-untyped-def]
    """A CUPE document behind a non-CUPE draft would be scored by the wrong form's
    gates. Zero exist today, and this keeps it that way.

    Asked directly in review ("what about the CUPE blind spot?"). The filename signal
    finds only 17.7% of CUPE — but nothing CUPE-facing reads filenames: template
    routing and every CUPE count come from the PARSED employee_group. Traced
    2026-08-28: of 4,440 CUPE documents, 3,446 sit behind cupe-labelled drafts, 0
    behind any other label, 0 behind ungrouped drafts, 994 in the known orphan gap.
    The ungrouped drafts (defaulted to JDFN gates) hide only apsa/apex/poly/excluded
    documents — all JDFN-template groups, so the default judges them correctly.
    """
    rows = await session.execute(text(f"""
            WITH cur AS ({_CURRENT}),
            latest AS (
              SELECT DISTINCT ON (source_document_id)
                     source_document_id AS sid, parsed->>'employee_group' AS grp
              FROM parsed_jds ORDER BY source_document_id, created_at DESC
            )
            SELECT count(*) FROM cur c,
                   jsonb_array_elements(c.source_document_ids) s
            JOIN latest l ON l.sid = (s.value->>'source_id')::uuid
            WHERE l.grp = 'cupe'
              AND coalesce(c.content->>'employee_group', '') <> 'cupe'
        """))
    misrouted = int(rows.scalar() or 0)
    assert misrouted == 0, (
        f"{misrouted} CUPE documents sit behind a draft not labelled cupe — they are "
        "being judged by the wrong template's gates"
    )


@pytest.mark.live
async def test_no_draft_claims_a_template_its_documents_do_not(session) -> None:  # type: ignore[no-untyped-def]
    """The INVERSE of the test above, and the one that was missing.

    ``test_no_document_is_judged_under_the_wrong_template`` asks "is a CUPE document
    behind a non-CUPE draft?". It cannot see the opposite: a draft labelled cupe whose
    documents are NOT cupe. That draft is a CUPE role built out of JDFN documents —
    scored on the WJQ profile, excluded from the JDFN cohort, and counted as CUPE in
    every facet.

    🔴 It was not hypothetical. The v6 parser fix (HR-226) found that ~140 documents had
    been labelled cupe by a passing MENTION — "Directly supervises CUPE employees" — and
    61 of them were already inside 24 cupe-labelled drafts, every one of which was
    ENTIRELY built from such documents. The one-directional guard stayed green through
    all of it, which is why a guard has to be asserted in both directions before it can
    be trusted: agreement in the direction you tested says nothing about the other.

    Ungrouped drafts are NOT a violation — a draft with no group recorded defaults to
    the JDFN gates, which is the documented behaviour and is checked above. This asks
    only about drafts that positively CLAIM cupe.
    """
    rows = await session.execute(text(f"""
            WITH cur AS ({_CURRENT}),
            latest AS (
              SELECT DISTINCT ON (source_document_id)
                     source_document_id AS sid, parsed->>'employee_group' AS grp
              FROM parsed_jds ORDER BY source_document_id, created_at DESC
            )
            SELECT count(DISTINCT c.cluster_id) FROM cur c,
                   jsonb_array_elements(c.source_document_ids) s
            JOIN latest l ON l.sid = (s.value->>'source_id')::uuid
            WHERE c.content->>'employee_group' = 'cupe'
              AND coalesce(l.grp, '') <> 'cupe'
        """))
    stale = int(rows.scalar() or 0)
    assert stale == 0, (
        f"{stale} drafts claim the cupe template while holding documents the parser "
        "does not call cupe — they are scored on the WJQ profile and counted as CUPE "
        "wrongly. Re-compose them on the template their documents actually are."
    )


# ── 7-8. The DERIVED index — what the relational smoke could never see ──────────


@pytest.fixture
async def neo4j():  # type: ignore[no-untyped-def]
    """The live Neo4j driver, or a skip. Separate from `session` on purpose: the
    relational checks above must still run on a box with no graph."""
    from src.settings import get_settings

    settings = get_settings()
    try:
        from neo4j import AsyncGraphDatabase
    except ImportError:  # pragma: no cover - the driver is a hard dependency
        pytest.skip("neo4j driver unavailable")
    driver = AsyncGraphDatabase.driver(
        settings.neo4j_uri, auth=(settings.neo4j_user, settings.neo4j_password)
    )
    try:
        yield driver
    finally:
        await driver.close()


async def test_the_role_vector_index_covers_every_current_role(session, neo4j) -> None:  # type: ignore[no-untyped-def]
    """🔴 THE GAP THAT MADE "make smoke: 6 passed" MEAN LESS THAN IT SOUNDED.

    Neo4j is a DERIVED index and NOTHING rebuilds it — not `launch.ps1`, not a producer
    run, not a parser bump. Measured 2026-08-29 while answering "is launch.ps1 all I
    need?": `(:JDRole)` held **1,797 vectors against 2,500 roles**, so 703 roles were
    invisible to Builder search — with no error anywhere, because the query is
    `db.index.vector.queryNodes` with no coverage check.

    The six relational tests above all passed throughout. They reconcile the LEDGER;
    they cannot see a stale derived store, and calling that "end to end" is what let a
    completion be claimed over a half-built search index.

    ⚠ Expected to be RED until plan.md P3g lands: `make embed-roles` aborts on one role
    whose text exceeds the embedding context, so it stops partway and every role after
    it stays unembedded. That is the point — the gate should stay red while the system
    is incomplete.
    """
    from src.jd_bank.embeddings.roles import _embeddable_roles

    rows = (await session.execute(text(f"SELECT content FROM ({_CURRENT}) cur"))).all()
    #: Roles the runner would actually embed — its OWN rule, not a re-implementation:
    #: a role serializing to no text is never embedded, because a zero-ish vector is a
    #: nearest neighbour to everything. Comparing against the raw role count would make
    #: this gate permanently red by 8 and train everyone to ignore it.
    embeddable = _embeddable_roles(r[0] for r in rows)
    async with neo4j.session() as s:
        record = await (await s.run("MATCH (r:JDRole) RETURN count(r) AS n")).single()
        embedded = record["n"]

    assert embedded >= embeddable, (
        f"{embeddable - embedded} of {embeddable} embeddable roles have NO vector, so "
        f"Builder search cannot find them. Run `make embed-roles` (plan.md P3g)."
    )


async def test_the_document_vector_index_is_at_the_current_parser_version(  # type: ignore[no-untyped-def]
    neo4j,
) -> None:
    """A vector built from text the parser no longer produces ranks on fiction.

    Measured 2026-08-29: every `(:JDDocument)` node carried
    `parser_version = jd_segmenter_v2` — **six bumps stale** — while the Bank served v8
    parses. Nothing failed, because the vector query does not filter on version.

    `PARSER_VERSION`'s contract already says a bump ships WITH its re-parse. This
    extends the same rule to the derived store: a bump also owes `make embed`.
    """
    from src.jd_core.parser import PARSER_VERSION

    async with neo4j.session() as s:
        result = await s.run(
            "MATCH (d:JDDocument) RETURN DISTINCT d.parser_version AS v"
        )
        versions = sorted({r["v"] async for r in result})

    assert versions == [PARSER_VERSION], (
        f"document vectors are at {versions}, the Bank is at {PARSER_VERSION!r}. "
        f"Run `make embed`."
    )


# ── 9-12. Library hybrid search (Track I1) — through the HTTP route ─────────────
#
# Driven through the REAL FastAPI app (httpx ASGI transport) so the route, its optional
# embed/Neo4j dependencies and the template are all in the path. Only identity is
# overridden: `require_ui_user` stands in for CAS (the same synthetic user `make gates`
# runs as), and `get_session` is bound to the live database. The embed host and Neo4j
# are the REAL ones — except in the dead-host test, which points the embed client at a
# closed port on purpose.

_ROLE_LINK = re.compile(r'href="/jd-bank/ui/role/([0-9a-f-]{36})"')
#: Listed in the DEFAULT library: not an UNPUBLISHED role an author wrote in the Builder
#: (the composer's own marker, bound as `:composed`; HR-332 keeps a published one
#: listed). A findability sample of the default library must use the same rule.
_NOT_COMPOSED = (
    "NOT (status <> 'PUBLISHED' AND cluster_id IN (SELECT id FROM clusters "
    "WHERE constraint_metadata->>'origin' = :composed))"
)
#: Deterministic sample size for exact-title findability.
TITLE_SAMPLE = 50


@pytest.fixture
async def library(session):  # type: ignore[no-untyped-def]
    """``(http_client, run_sql)`` bound to the live Bank, with auth overridden."""
    from httpx import ASGITransport, AsyncClient

    from src.api.deps import transient_dev_user
    from src.api.main import app, get_session
    from src.api.routes.auth import require_ui_user
    from src.settings import get_settings

    engine = create_async_engine(_DB)
    maker = async_sessionmaker(engine, expire_on_commit=False)

    async def _session():  # type: ignore[no-untyped-def]
        async with maker() as s:
            yield s

    async def _user(request: Request):  # type: ignore[no-untyped-def]
        user = transient_dev_user(get_settings())
        request.state.user = user
        request.state.csrf_token = ""
        return user

    app.dependency_overrides[get_session] = _session
    app.dependency_overrides[require_ui_user] = _user
    transport = ASGITransport(app=app)
    try:
        async with AsyncClient(transport=transport, base_url="http://smoke") as client:
            yield client
    finally:
        app.dependency_overrides.clear()
        await engine.dispose()


async def _search_ids(client, q: str, limit: int):  # type: ignore[no-untyped-def]
    resp = await client.get("/jd-bank/ui/library", params={"q": q, "limit": limit})
    assert resp.status_code == 200, f"/library?q={q!r} -> {resp.status_code}"
    ids = list(dict.fromkeys(_ROLE_LINK.findall(resp.text)))
    return resp, ids


async def test_sampled_live_roles_are_found_by_exact_title(library, session) -> None:  # type: ignore[no-untyped-def]
    """Typing a role's own title must find that role. A deterministic sample (md5 order,
    so a re-run checks the same roles), through the HTTP route a person would use."""
    rows = (
        await session.execute(
            text(
                f"SELECT cluster_id, content->>'title' FROM ({_CURRENT}) cur "
                "WHERE coalesce(content->>'title','') <> '' "
                f"AND {_NOT_COMPOSED} "
                f"ORDER BY md5(cluster_id::text) LIMIT {TITLE_SAMPLE}"
            ),
            {"composed": COMPOSED_ORIGIN},
        )
    ).all()
    assert len(rows) == TITLE_SAMPLE, "the live Bank has too few titled roles to sample"
    missed = []
    for cluster_id, title in rows:
        _, ids = await _search_ids(library, title, limit=200)
        if str(cluster_id) not in ids:
            missed.append(title)
    assert not missed, f"{len(missed)} roles are not found by their own title: {missed}"


async def test_search_eval_v1_meets_its_recall_floor(library, session) -> None:  # type: ignore[no-untyped-def]
    """The 22 reviewed queries (fixtures/search_eval_v1.yaml): at least FLOOR of them
    must put a relevant role in the first 10 results. Judged on the live roles'
    title / department / group, never on the page's wording. If this is below the floor
    REPORT it — do not lower the floor."""
    from tests.search_eval import load_eval

    floor, queries = load_eval()
    hits, misses = 0, []
    for q in queries:
        _, ids = await _search_ids(library, q.query, limit=10)
        top = ids[:10]
        rows = (
            await session.execute(
                text(
                    f"SELECT content->>'title', content->>'department', "
                    f"content->>'employee_group' FROM ({_CURRENT}) cur "
                    "WHERE cluster_id = ANY(CAST(:ids AS uuid[]))"
                ),
                {"ids": top},
            )
        ).all()
        if any(q.relevant(t, d, g) for t, d, g in rows):
            hits += 1
        else:
            misses.append(f"{q.id} {q.query!r}")
    assert hits >= floor, (
        f"search_eval_v1 hit@10 = {hits}/{len(queries)} (floor {floor}); "
        f"misses: {misses}"
    )


async def test_dead_embed_host_keeps_title_hits_and_banner(library, session) -> None:  # type: ignore[no-untyped-def]
    """The GPU box being off costs the meaning pass and shows a banner — not a 500,
    and not the title hits the page already had."""
    from openai import AsyncOpenAI

    from src.api.main import app
    from src.api.routes.library import get_optional_embed_client
    from src.jd_bank.embeddings.client import EmbedClient

    title_row = (
        await session.execute(
            text(
                f"SELECT cluster_id, content->>'title' FROM ({_CURRENT}) cur "
                "WHERE length(coalesce(content->>'title','')) > 12 "
                "ORDER BY md5(cluster_id::text) LIMIT 1"
            )
        )
    ).one()
    # Nothing listens on port 9: every connection is refused immediately.
    dead = AsyncOpenAI(base_url="http://127.0.0.1:9/v1", api_key="x", max_retries=0)
    app.dependency_overrides[get_optional_embed_client] = lambda: EmbedClient(
        client=dead
    )

    resp, ids = await _search_ids(library, title_row[1], limit=200)

    assert str(title_row[0]) in ids, "title hits must survive a dead embed host"
    assert "Search by meaning is unavailable" in resp.text


_MEANING_ONLY = "No titles match your words."


async def test_a_nonsense_search_is_flagged_and_a_title_search_is_not(  # type: ignore[no-untyped-def]
    library, session
) -> None:
    """UAT: `q=zzzqqq` answered "Showing 1–50 of 100 · best matches first". On the
    live Bank and the live embed host, both boxes now say no title matched; an exact
    title search does not. Rank only — no threshold, no number."""
    resp, ids = await _search_ids(library, "zzzqqq", limit=50)
    assert ids, "the live meaning pass returned nothing (is the embed host up?)"
    assert _MEANING_ONLY in resp.text
    builder, _ = await _builder(library, "zzzqqq")
    assert _MEANING_ONLY in builder.text

    title = (
        await session.execute(
            text(
                f"SELECT content->>'title' FROM ({_CURRENT}) cur "
                f"WHERE {_NOT_COMPOSED} AND length(coalesce(content->>'title','')) > 8 "
                "ORDER BY md5(cluster_id::text) LIMIT 1"
            ),
            {"composed": COMPOSED_ORIGIN},
        )
    ).scalar_one()
    resp, _ = await _search_ids(library, title, limit=50)
    assert _MEANING_ONLY not in resp.text


async def test_same_titled_live_roles_show_their_departments(library, session) -> None:  # type: ignore[no-untyped-def]
    """UAT: twelve identical title rows, told apart only by Sources/Score/Quality. A
    live title shared by roles in different departments must show each department."""
    from markupsafe import escape

    row = (
        await session.execute(
            text(
                f"SELECT content->>'title', array_agg(DISTINCT content->>'department') "
                f"FROM ({_CURRENT}) cur WHERE {_NOT_COMPOSED} "
                "AND coalesce(content->>'department','') <> '' "
                "GROUP BY content->>'title' "
                "HAVING count(DISTINCT content->>'department') >= 2 "
                "ORDER BY md5(content->>'title') LIMIT 1"
            ),
            {"composed": COMPOSED_ORIGIN},
        )
    ).one_or_none()
    assert row is not None, "the live Bank has no same-titled roles in two departments"
    title, departments = row
    resp, _ = await _search_ids(library, title, limit=200)
    assert "<th>Department</th>" in resp.text
    missing = [d for d in departments if f"<td>{escape(d)}</td>" not in resp.text]
    assert not missing, f"{title!r}: departments not shown: {missing}"


async def test_builder_drafts_are_out_of_the_default_library_and_labelled(  # type: ignore[no-untyped-def]
    library, session
) -> None:
    """UAT: a draft an author submits from the Builder became its own role and read as
    an archive role ("distilled from 0 source JDs"). On the LIVE Bank: the default
    library leaves out exactly the composed roles, `?builder=1` brings them back
    labelled, and a composed role's page says where it came from."""
    composed = (
        await session.execute(
            text(
                f"SELECT cluster_id, content->>'title' FROM ({_CURRENT}) cur "
                f"WHERE NOT ({_NOT_COMPOSED}) "
                "ORDER BY md5(cluster_id::text)"
            ),
            {"composed": COMPOSED_ORIGIN},
        )
    ).all()
    default = await list_roles(session, limit=1)
    everything = await list_roles(session, limit=1, include_composed=True)
    assert everything.total - default.total == len(
        composed
    ), "the default library must leave out exactly the unpublished Builder drafts"
    assert default.hidden_builder_drafts == len(composed), "the page must say so"
    titled = [(cid, title) for cid, title in composed if (title or "").strip()]
    if not titled:
        pytest.skip("the live Bank holds no titled Builder-written role to look at")

    cluster_id, title = titled[0]
    # By title, so the exclusion is checked on the search path, not just the browse.
    query = title[:120]
    _, hidden = await _search_ids(library, query, limit=200)
    assert str(cluster_id) not in hidden, "a Builder draft leaked into default search"
    resp = await library.get(
        "/jd-bank/ui/library", params={"q": query, "limit": 200, "builder": 1}
    )
    assert resp.status_code == 200
    assert str(cluster_id) in _ROLE_LINK.findall(resp.text)
    assert "Written in the Builder" in resp.text

    page = await library.get(f"/jd-bank/ui/role/{cluster_id}")
    assert page.status_code == 200
    assert "written in the builder" in page.text.lower()
    assert "Distilled from" not in page.text


async def test_archive_finds_documents_by_current_parsed_title(session) -> None:  # type: ignore[no-untyped-def]
    """The archive tab used to search filenames only. Titles few documents share, so
    the document is on the first page; deterministic sample."""
    from src.jd_core.parser import PARSER_VERSION

    rows = (
        await session.execute(
            text(
                "SELECT parsed->>'title' AS title, min(source_document_id::text) "
                "FROM parsed_jds WHERE parser_version = :v "
                "AND length(coalesce(parsed->>'title','')) > 12 "
                "GROUP BY 1 HAVING count(*) BETWEEN 1 AND 40 "
                "ORDER BY md5(parsed->>'title') LIMIT 5"
            ),
            {"v": PARSER_VERSION},
        )
    ).all()
    assert rows, "no suitable current-parse titles to sample"
    for title, doc_id in rows:
        page = await list_source_jds(session, q=title, limit=200)
        assert doc_id in {str(i.source_document_id) for i in page.items}, (
            f"document {doc_id} (title {title!r}) is not found by its current parsed "
            "title in the archive browser"
        )


#: Per current role: its distinct padded position ids, and whether EVERY member file
#: carries one. Derived by raw SQL, never through the builder under test.
_CRF_ROLES = f"""
    WITH cur AS ({_CURRENT}),
    pos AS (
      SELECT c.cluster_id, array_agg(DISTINCT m[1] ORDER BY m[1]) AS pids
      FROM cur c
      CROSS JOIN LATERAL jsonb_array_elements(c.source_document_ids) e
      JOIN source_documents s ON s.id::text = e->>'source_id'
      CROSS JOIN LATERAL regexp_matches(s.filename, :pat, 'g') m
      GROUP BY c.cluster_id),
    bad AS (
      SELECT DISTINCT c.cluster_id
      FROM cur c
      CROSS JOIN LATERAL jsonb_array_elements(c.source_document_ids) e
      LEFT JOIN source_documents s ON s.id::text = e->>'source_id'
      WHERE s.id IS NULL OR s.filename IS NULL OR s.filename !~ :pat)
"""


async def _expected_department(session, cluster_id, pid, role_department):  # type: ignore[no-untyped-def]
    """HR-337, re-derived by raw SQL: the picked position's own member files (current
    parse) when every one that states a department agrees, else the role's."""
    from src.jd_core.parser import PARSER_VERSION

    stated = (
        (
            await session.execute(
                text(f"""
                WITH cur AS ({_CURRENT})
                SELECT DISTINCT lower(trim(p.parsed->>'department'))
                FROM cur c
                CROSS JOIN LATERAL jsonb_array_elements(c.source_document_ids) e
                JOIN source_documents s ON s.id::text = e->>'source_id'
                JOIN parsed_jds p ON p.source_document_id = s.id
                                 AND p.parser_version = :v
                WHERE c.cluster_id = :cid AND s.filename LIKE '%' || :pid || '%'
                  AND nullif(trim(p.parsed->>'department'), '') IS NOT NULL
                """),
                {"cid": cluster_id, "pid": pid, "v": PARSER_VERSION},
            )
        )
        .scalars()
        .all()
    )
    if len(stated) == 1:
        return stated[0]
    return (role_department or "").strip().lower()


async def _crf_fill(session, cluster_id, **kwargs):  # type: ignore[no-untyped-def]
    import io

    from pypdf import PdfReader

    from src.jd_bank.forms import prefill_from_role
    from src.jd_export.comp_requisition import fill_compensation_requisition

    prefill = await prefill_from_role(session, cluster_id, **kwargs)
    pdf = fill_compensation_requisition(prefill)
    fields = PdfReader(io.BytesIO(pdf)).get_fields() or {}
    return prefill, {name: f.get("/V") for name, f in fields.items()}


# ── K3: the CRF reaches a person — through the routes, against the live Bank ──────
#
# K2 passed its two smoke tests above for a week while NO route or button reached it
# (Directive #1: a feature nothing links to has not been delivered). These drive the
# REAL app (the `library` fixture: httpx ASGI transport, live session, CAS overridden)
# the way a person would: role page -> the form's page -> the download. The expected
# values are re-derived by raw SQL (`_CRF_ROLES`), never by calling the builder.
# READ-ONLY: neither route writes.


async def test_crf_download_reaches_a_person_through_the_live_role_page(  # type: ignore[no-untyped-def]
    library, session
) -> None:
    import io
    import re

    from pypdf import PdfReader

    from src.jd_core.rules import get_rules
    from src.jd_export.comp_requisition import load_field_map

    pattern = get_rules().segmentation.position_id_pattern.pattern
    row = (
        await session.execute(
            text(_CRF_ROLES + """
                SELECT c.cluster_id, c.content->>'title', c.content->>'department',
                       upper(c.content->>'employee_group'), p.pids
                FROM cur c JOIN pos p USING (cluster_id)
                WHERE cardinality(p.pids) > 1
                  AND c.cluster_id NOT IN (SELECT cluster_id FROM bad)
                  AND nullif(trim(c.content->>'title'), '') IS NOT NULL
                  AND nullif(trim(c.content->>'department'), '') IS NOT NULL
                  AND c.content->>'employee_group' IN ('apsa', 'apex')
                ORDER BY c.cluster_id
                LIMIT 1
                """),
            {"pat": pattern},
        )
    ).first()
    assert row is not None, "no live multi-position role has title + dept + group"
    cluster_id, title, department, group, pids = row
    page = f"/jd-bank/ui/role/{cluster_id}/comp-requisition"

    # 1. Discoverable: the role page links to the form's page.
    role_page = await library.get(f"/jd-bank/ui/role/{cluster_id}")
    assert role_page.status_code == 200
    assert f'href="{page}"' in role_page.text, "role page has no CRF link"

    # 2. The page offers EVERY position the role holds (the Bank never picks one).
    form_page = await library.get(page)
    assert form_page.status_code == 200, form_page.text[:500]
    offered = set(
        re.findall(r'name="position_number" value="([0-9]+)"', form_page.text)
    )
    assert offered == set(pids), f"picker offers {offered}, Bank holds {set(pids)}"
    # The contact box arrives prefilled from the session; a browser posts it back.
    prefilled = re.search(r'name="contact_name" value="([^"]*)"', form_page.text)
    assert prefilled and prefilled.group(1), "the contact box is not prefilled"

    # 3. The download is SFU's own PDF carrying the chosen position + the Bank's facts.
    chosen = sorted(pids)[-1]
    resp = await library.post(
        page,
        data={
            "request_type": "reevaluation",
            "position_number": chosen,
            "jd_in_word_attached": "on",
            "contact_me": "on",
            "contact_name": prefilled.group(1),
        },
    )
    assert resp.status_code == 200, resp.text[:500]
    assert resp.headers["content-type"] == "application/pdf"
    assert "attachment" in resp.headers["content-disposition"]
    fields = PdfReader(io.BytesIO(resp.content)).get_fields() or {}
    got = {name: f.get("/V") for name, f in fields.items()}
    fmap = load_field_map()
    pf = fmap.prefill_fields
    assert got[pf["position_number"]] == chosen
    assert got[pf["position_title"]] == title.strip()
    want = await _expected_department(session, cluster_id, chosen, department)
    assert str(got[pf["department"]]).strip().lower() == want
    assert got[pf["employee_group"]] == group
    assert got[pf["jd_in_word_attached"]] == fmap.checkbox_on_value
    # Only the pick is listed — never every position the role spans.
    assert got[pf["based_on_positions_b"]] == chosen
    # The boxes the rulebook asserts (HR-311 / HR-312): B ticked, Section B's Yes
    # ticked, Section A's Yes and every No box untouched.
    assert got[fmap.request_type_boxes["reevaluation"]] == fmap.checkbox_on_value
    yes = fmap.based_on_existing_yes_boxes
    assert got[yes["based_on_positions_b"]] == fmap.checkbox_on_value
    assert got.get(yes["based_on_positions_a"]) in (None, "/Off")
    for no_box in ("Check Box67", "Check Box56"):
        assert got.get(no_box) in (None, "/Off"), no_box
    # The requester's contact line, as the page prefilled and posted it (HR-313).
    assert got[pf["contact_name"]] == prefilled.group(1)
    for name in fmap.signature_fields:
        assert not got.get(name), f"signature field {name} was written"


async def test_crf_fills_from_a_live_single_position_role(session) -> None:  # type: ignore[no-untyped-def]
    """K2 — fill SFU's own CRF (re-evaluation) for a LIVE single-position role.

    No fixture: the role is the first current role, by cluster id, whose members ALL
    carry a padded position id, with exactly ONE position and a title, a department and
    an APSA/APEX group. Expected values are re-derived by raw SQL — NOT by calling the
    builder again — so a builder that silently dropped a field cannot agree with itself.
    """
    from src.jd_core.rules import get_rules
    from src.jd_export.comp_requisition import load_field_map

    pattern = get_rules().segmentation.position_id_pattern.pattern
    row = (
        await session.execute(
            text(_CRF_ROLES + """
                SELECT c.cluster_id, c.content->>'title', c.content->>'department',
                       upper(c.content->>'employee_group'), p.pids
                FROM cur c JOIN pos p USING (cluster_id)
                WHERE cardinality(p.pids) = 1
                  AND c.cluster_id NOT IN (SELECT cluster_id FROM bad)
                  AND nullif(trim(c.content->>'title'), '') IS NOT NULL
                  AND nullif(trim(c.content->>'department'), '') IS NOT NULL
                  AND c.content->>'employee_group' IN ('apsa', 'apex')
                ORDER BY c.cluster_id
                LIMIT 1
                """),
            {"pat": pattern},
        )
    ).first()
    assert row is not None, "no live role has one position + title + dept + group"
    cluster_id, title, department, group, pids = row

    # The one position is SUGGESTED, and written only when the requester picks it;
    # "leave blank" leaves it blank (UAT review 2026-11-19).
    blank, unpicked = await _crf_fill(session, cluster_id, request_type="reevaluation")
    assert blank.suggested_position == pids[0]
    fmap = load_field_map()
    pf = fmap.prefill_fields
    assert unpicked[pf["position_number"]] in (None, "")
    assert unpicked[pf["based_on_positions_b"]] in (None, "")

    _, got = await _crf_fill(
        session,
        cluster_id,
        request_type="reevaluation",
        jd_in_word_attached=True,
        position_number=pids[0],
    )
    assert got[pf["position_number"]] == pids[0]
    assert got[pf["position_title"]] == title.strip()
    want = await _expected_department(session, cluster_id, pids[0], department)
    assert str(got[pf["department"]]).strip().lower() == want
    assert got[pf["employee_group"]] == group
    assert got[pf["based_on_positions_b"]] == pids[0]
    assert got[pf["based_on_positions_a"]] in (None, "")  # not a Section A request
    assert got[pf["jd_in_word_attached"]] == fmap.checkbox_on_value
    for name in fmap.signature_fields:
        assert got[name] in (None, ""), f"{name} must stay empty"


async def test_crf_never_lists_a_live_many_position_role_wholesale(session) -> None:  # type: ignore[no-untyped-def]
    """UAT review 2026-11-19: Section A used to list EVERY position of a many-position
    role (58 ids for one) and spill the overflow into the requester's own Reason box.
    On the live role with the most positions: no pick lists nothing and writes no
    Reason; a pick lists exactly that one; the picker still offers every position."""
    from src.jd_core.rules import get_rules
    from src.jd_export.comp_requisition import load_field_map

    fmap = load_field_map()
    ov = fmap.overflow
    pattern = get_rules().segmentation.position_id_pattern.pattern
    row = (
        await session.execute(
            text(_CRF_ROLES + """
                SELECT c.cluster_id, p.pids
                FROM cur c JOIN pos p USING (cluster_id)
                WHERE cardinality(p.pids) > :n
                  AND c.cluster_id NOT IN (SELECT cluster_id FROM bad)
                ORDER BY cardinality(p.pids) DESC, c.cluster_id
                LIMIT 1
                """),
            {"pat": pattern, "n": ov.max_ids},
        )
    ).first()
    assert row is not None, "no live role has more positions than the box holds"
    cluster_id, pids = row
    pf = fmap.prefill_fields

    prefill, unpicked = await _crf_fill(
        session, cluster_id, request_type="new_based_on_existing"
    )
    assert unpicked[pf["based_on_positions_a"]] in (None, "")
    assert unpicked.get(ov.details_field) in (None, "")  # the Reason box is theirs
    assert unpicked[pf["position_number"]] in (None, "")  # N/A if new
    assert set(pids) <= set(prefill.candidate_positions)

    _, picked = await _crf_fill(
        session,
        cluster_id,
        request_type="new_based_on_existing",
        position_number=pids[-1],
    )
    assert picked[pf["based_on_positions_a"]] == pids[-1]
    assert picked.get(ov.details_field) in (None, "")
    assert picked[pf["position_number"]] in (None, "")


# ── The FULL filename position reader (HR-325 … HR-331), against the live Bank ────
#
# The CRF reads a role's positions with `jd_bank/positions` (a superset of the padded
# `position_id_pattern`). Fixtures cannot tell us how much of the REAL archive it
# reads, so these measure it on the live Bank and print what they measured. The
# floors leave headroom under the architect's measurement (14,379 files; 75 roles).

#: Files the reader must find a position in (of ~14,565).
FILENAME_POSITIONS_MIN_FILES = 14_300
#: Current roles the CRF may still flag "we cannot see every position".
CRF_INCOMPLETE_MAX_ROLES = 100


async def test_the_filename_position_reader_covers_the_live_bank(  # type: ignore[no-untyped-def]
    session, capsys
) -> None:
    from src.jd_bank.positions import PositionIndex, load_position_index
    from src.jd_core.rules import get_rules

    seg = get_rules().segmentation
    rows = (
        await session.execute(text("SELECT id, filename FROM source_documents"))
    ).all()
    index = PositionIndex.build(((r[0], r[1]) for r in rows), seg)
    padded = 0
    for doc_id, name in rows:
        ids = seg.position_id_pattern.findall(name or "")
        padded += bool(ids)
        # A SUPERSET of the padded pattern: no file loses a position it had.
        assert set(ids) <= set(index.positions_of(doc_id)), name
    covered = index.files_with_positions
    with capsys.disabled():
        print(
            f"\n[filename positions] {covered:,} of {len(rows):,} Bank filenames carry "
            f"a readable position (padded pattern alone: {padded:,}); "
            f"{len(index.by_position):,} distinct positions"
        )
    assert covered >= FILENAME_POSITIONS_MIN_FILES, covered
    # The process-cached loader serves the same index the raw rows build.
    cached = await load_position_index(session)
    assert cached.files_with_positions == covered


#: Of the live files whose text yields no title, how many must get one from their name.
#: MEASURED 2026-11-20: 1,138 of 1,245.
UNTITLED_WITH_FILENAME_TITLE_MIN = 1_100

_LATEST_PARSE = """
    SELECT DISTINCT ON (p.source_document_id) p.source_document_id AS id, d.filename,
           p.parsed->>'title' AS title, p.parsed->>'position_number' AS pn
    FROM parsed_jds p JOIN source_documents d ON d.id = p.source_document_id
    ORDER BY p.source_document_id, p.created_at DESC
"""


async def test_live_source_pages_show_the_file_name_s_position_and_title(  # type: ignore[no-untyped-def]
    library, session, capsys
) -> None:
    """HR-331 `source_page` + HR-338, through the real route on the live Bank: a file
    whose text has no position shows the one its NAME gives, and a file whose text has
    no title shows the name's title, flagged."""
    from markupsafe import escape

    from src.jd_bank.positions import read_filename
    from src.jd_core.parser import FALLBACK_TITLE
    from src.jd_core.rules import get_rules

    seg = get_rules().segmentation
    rows = (await session.execute(text(_LATEST_PARSE))).all()

    # The Bank, not a sample: every untitled file the name can title.
    untitled = [r for r in rows if (r.title or "").strip() in ("", FALLBACK_TITLE)]
    titled = [
        r
        for r in untitled
        if r.filename and read_filename(r.filename, seg, frozenset()).title_slug
    ]
    with capsys.disabled():
        print(
            f"\n[source page] {len(titled):,} of {len(untitled):,} untitled files "
            "take a title from their file name"
        )
    assert len(titled) >= UNTITLED_WITH_FILENAME_TITLE_MIN, len(titled)

    # A file with no position in its text, a padded one in its name.
    no_pn = sorted(
        (r for r in rows if not (r.pn or "").strip() and r.filename),
        key=lambda r: r.filename,
    )
    sample = next(r for r in no_pn if seg.position_id_pattern.search(r.filename))
    padded = seg.position_id_pattern.findall(sample.filename)[0]
    resp = await library.get(f"/jd-bank/ui/jd/{sample.id}")
    assert resp.status_code == 200, sample.filename
    assert "Position # (from the file name)" in resp.text
    assert padded in resp.text, sample.filename

    # An untitled file whose name gives a title.
    pick = min(titled, key=lambda r: r.filename)
    slug = read_filename(pick.filename, seg, frozenset()).title_slug
    resp = await library.get(f"/jd-bank/ui/jd/{pick.id}")
    assert resp.status_code == 200, pick.filename
    assert str(escape(slug)) in resp.text, pick.filename
    assert "title above is taken from the file name" in resp.text


async def test_crf_positions_reconcile_with_the_filename_reader_for_every_role(  # type: ignore[no-untyped-def]
    session, capsys
) -> None:
    """Every current role, through the builder, against an expectation derived from
    raw SQL membership + the reader over raw rows (not the builder's cached index).

    Replaces the K2 padded-only trap test: a role with ANY member whose filename names
    no readable position (or whose file is missing) is ``positions_incomplete`` and is
    never given a single position number — the same invariant, on the wider reader.
    """
    from src.jd_bank.forms import prefill_from_role
    from src.jd_bank.positions import PositionIndex
    from src.jd_core.rules import get_rules

    seg = get_rules().segmentation
    files = (
        await session.execute(text("SELECT id, filename FROM source_documents"))
    ).all()
    index = PositionIndex.build(((r[0], r[1]) for r in files), seg)
    names = {str(doc_id): name for doc_id, name in files}
    roles = (
        await session.execute(
            text(
                f"WITH cur AS ({_CURRENT}) "
                "SELECT c.cluster_id, array_agg(e->>'source_id') "
                "FROM cur c CROSS JOIN LATERAL "
                "jsonb_array_elements(c.source_document_ids) e "
                "WHERE coalesce(e->>'source_id', '') <> '' "
                "GROUP BY c.cluster_id ORDER BY c.cluster_id"
            )
        )
    ).all()
    assert roles, "no current roles in the live Bank"
    incomplete = padded_incomplete = 0
    for cluster_id, members in roles:
        found: set[str] = set()
        unreadable = padded_unreadable = False
        for member in members:
            ids = index.positions_of(uuid.UUID(member)) if member in names else ()
            unreadable |= not ids
            padded_unreadable |= not seg.position_id_pattern.search(
                names.get(member) or ""
            )
            found.update(ids)
        prefill = await prefill_from_role(
            session, cluster_id, request_type="reevaluation"
        )
        assert prefill.candidate_positions == tuple(sorted(found)), cluster_id
        assert prefill.positions_incomplete is unreadable, cluster_id
        if unreadable:
            assert prefill.position_number is None, cluster_id
        incomplete += unreadable
        padded_incomplete += padded_unreadable
    with capsys.disabled():
        print(
            f"\n[filename positions] CRF positions_incomplete: {incomplete:,} of "
            f"{len(roles):,} current roles "
            f"(padded pattern alone: {padded_incomplete:,})"
        )
    assert incomplete <= CRF_INCOMPLETE_MAX_ROLES, incomplete


# ── 9-11. EXPORT — a live role, rendered and read back by the Bank's own parser ────
#
# Track J1. The unit suite proves the CUPE export round-trips on fixtures; a fixture
# cannot hold the shapes the archive actually produced (a form's instructions flattened
# into a section, a prompt typed twice, a tick typed beside an option). These take a
# LIVE role, export it through the same entry point the Builder's export routes call,
# extract the `.docx` with the ingest path, and re-parse it.
#
# MEASURED 2026-10-19 over every current role: 623 of 627 CUPE roles round-trip with no
# loss. The other 4 are WJQ-PARSER limits, not export defects — 3 hold authored text
# containing "an equivalent combination of", which is a `wjq.instruction_markers`
# fragment, so the parser discards that line; 1 has exactly 40 qualifications and the
# form's own "Years" cell re-reads as a 41st, pushing the last past the parser's cap.
# Fixing either is a parser change (hashed `wjq.yaml`, PARSER_VERSION, re-parse).


async def _first_current(session, where: str) -> tuple[str, dict]:  # type: ignore[no-untyped-def,type-arg]
    """The first current role (by cluster id — deterministic) matching ``where``."""
    row = (await session.execute(text(f"""
                WITH cur AS ({_CURRENT})
                SELECT cluster_id, content FROM cur c WHERE {where}
                ORDER BY cluster_id LIMIT 1
            """))).first()
    if row is None:
        pytest.fail(f"no current role matches {where!r} — an empty Bank is not a pass")
    return str(row[0]), row[1]


def _export_and_reparse(content: dict):  # type: ignore[no-untyped-def,type-arg]
    from src.jd_bank.db.models import DocumentFormat
    from src.jd_bank.ingest.extract import extract_text
    from src.jd_core.models.parsed_jd import SFUJobDescription
    from src.jd_core.parser.segmenter import parse_jd
    from src.jd_export import render_sfu_docx

    jd = SFUJobDescription.model_validate(content)
    body = extract_text(render_sfu_docx(jd), DocumentFormat.DOCX)
    return jd, body, parse_jd(body)


async def test_a_live_cupe_role_survives_export_and_reparse(session) -> None:  # type: ignore[no-untyped-def]
    """A live CUPE role exports on HR's CUPE form and the WJQ parser reads it back
    with title, functions (statement, how/why, frequency), contacts, qualifications and
    every point-factor section intact — and with no APSA boilerplate on it."""
    from src.jd_core.rules import get_rules
    from tests.export_roundtrip import cupe_round_trip_losses

    rules = get_rules()
    cid, content = await _first_current(
        session,
        "c.content->>'employee_group' = 'cupe' "
        "AND jsonb_array_length(c.content->'duties') > 0 "
        "AND c.content->>'additional_context' IS NOT NULL "
        "AND jsonb_typeof(c.content->'relationships') = 'object'",
    )
    jd, body, result = _export_and_reparse(content)

    assert (
        result.template == "wjq"
    ), f"role {cid}: the export is not read as a CUPE form"
    losses = cupe_round_trip_losses(jd, result.jd, rules)
    assert losses == [], f"role {cid} lost fields on export -> re-parse: {losses}"
    for line in rules.cupe_form.banner:
        assert line in body, f"role {cid}: CUPE banner line {line!r} missing"
    boiler = rules.boilerplate
    for passage in (
        *boiler.territorial_acknowledgement,
        *boiler.employment_equity,
        *boiler.about_sfu,
    ):
        assert passage not in body, f"role {cid}: APSA boilerplate on the CUPE form"


async def test_no_live_cupe_role_exports_with_the_apsa_footer(session) -> None:  # type: ignore[no-untyped-def]
    """Every current CUPE role, not a sample: none exports in the APSA layout or with
    the APSA territorial / equity footer (CUPE 3338 Art. 15.04)."""
    from src.jd_core.rules import get_rules

    rules = get_rules()
    footer = [
        *rules.boilerplate.territorial_acknowledgement,
        *rules.boilerplate.employment_equity,
    ]
    rows = (await session.execute(text(f"""
                WITH cur AS ({_CURRENT})
                SELECT cluster_id, content FROM cur c
                WHERE c.content->>'employee_group' = 'cupe'
            """))).all()
    assert rows, "no current CUPE role — an empty Bank is not a pass"
    wrong = []
    for cid, content in rows:
        _, body, result = _export_and_reparse(content)
        if result.template != "wjq" or any(p in body for p in footer):
            wrong.append(str(cid))
    assert not wrong, f"{len(wrong)} CUPE roles export on the APSA form: {wrong[:5]}"


async def test_a_live_apsa_role_survives_export_and_reparse(session) -> None:  # type: ignore[no-untyped-def]
    """A live APSA role exports on HR's 2024 layout and the JDFN parser reads it back
    with the SAME number of duties, its title, summary, About SFU and footer.

    History: until Track J4 duties were NOT asserted here — 1,798 of 1,876 current
    non-CUPE roles re-read with a different duty count (usually 5 -> 1), because the
    export's Word list bullets never reached the extracted text. J4 types the bullet
    (HR-259); this now asserts the duty count and the whole JDFN oracle.
    """
    from src.jd_core.rules import get_rules
    from tests.export_roundtrip import jdfn_unexplained_losses

    rules = get_rules()
    cid, content = await _first_current(
        session,
        "c.content->>'employee_group' = 'apsa' "
        "AND jsonb_array_length(c.content->'duties') >= 3 "
        "AND c.content->>'position_summary' IS NOT NULL",
    )
    jd, body, result = _export_and_reparse(content)

    assert result.template != "wjq", f"role {cid}: an APSA export read as a CUPE form"
    assert len(result.jd.duties) == len(jd.duties), (
        f"role {cid}: {len(jd.duties)} duties exported, "
        f"{len(result.jd.duties)} re-read"
    )
    assert result.jd.title.strip() == jd.title.strip(), f"role {cid}: title lost"
    losses = jdfn_unexplained_losses(jd, result.jd)
    assert losses == [], f"role {cid} lost fields on export -> re-parse: {losses}"
    assert result.jd.about_sfu_present, f"role {cid}: About SFU did not re-read"
    for passage in rules.boilerplate.about_sfu:
        assert passage in body, f"role {cid}: About SFU passage missing: {passage!r}"
    for passage in (
        *rules.boilerplate.territorial_acknowledgement,
        *rules.boilerplate.employment_equity,
    ):
        assert passage in body, f"role {cid}: the APSA footer is missing"


# ── Parser v9: Word lists and the duty caps (docs/plans/PARSER-V9-LISTS-AND-CAPS.md) ──
#
# Both read the CURRENT parse only, so they go red the moment the code is at v9 and the
# Bank is not — which is exactly the "bump without re-parse" state they must catch.

#: A real archive file in SFU's template shape: four "ACTION VERB … by:" duties as Word
#: list paragraphs, each with nested how/why sub-bullets (19 in all). At v8 it parsed to
#: ONE duty cut at 400 characters; at v9 to exactly the template's 4 duties + 19 points.
_WORD_LIST_FILE = "/archive/20260702_00138566_JDFN_APSA_20260626.docx"


async def test_a_word_list_archive_file_parses_to_the_template_shape(session) -> None:  # type: ignore[no-untyped-def]
    from src.jd_core.parser import PARSER_VERSION

    row = (
        await session.execute(
            text(
                "SELECT jsonb_array_length(p.parsed->'duties'), "
                "(SELECT coalesce(sum(jsonb_array_length(e->'how_why')), 0) "
                " FROM jsonb_array_elements(p.parsed->'duties') e) "
                "FROM parsed_jds p "
                "JOIN source_documents s ON s.id = p.source_document_id "
                "WHERE s.storage_ref = :ref AND p.parser_version = :v"
            ),
            {"ref": _WORD_LIST_FILE, "v": PARSER_VERSION},
        )
    ).one_or_none()
    assert row is not None, f"{_WORD_LIST_FILE} has no parse at {PARSER_VERSION}"
    duties, clauses = row
    assert (duties, clauses) == (4, 19), (
        f"{_WORD_LIST_FILE} parses to {duties} duties / {clauses} how-why points — "
        "expected the template's 4 headlines with their 19 sub-bullets"
    )


async def test_no_current_parse_is_cut_at_the_old_400_char_cap(session) -> None:  # type: ignore[no-untyped-def]
    """At v8, 25,095 of 96,784 duty statements (26%) sat at EXACTLY 400 characters —
    the signature of a cut. A natural length of 400 is rare (0.06% at v9), so a share
    above 1% means the Bank still holds a capped parse."""
    from src.jd_core.parser import PARSER_VERSION
    from src.jd_core.rules import get_rules

    cap = get_rules().segmentation.duty_statement_max_chars
    at_400, over_cap, total = (
        await session.execute(
            text(
                "SELECT count(*) FILTER (WHERE length(e->>'statement') = 400), "
                "count(*) FILTER (WHERE length(e->>'statement') > :cap), count(*) "
                "FROM parsed_jds p, jsonb_array_elements(p.parsed->'duties') e "
                "WHERE p.parser_version = :v"
            ),
            {"v": PARSER_VERSION, "cap": cap},
        )
    ).one()
    assert total > 0, "no duty statements at the current parser version"
    assert over_cap == 0, f"{over_cap} statements exceed the configured cap {cap}"
    assert at_400 / total < 0.01, (
        f"{at_400} of {total} duty statements sit at exactly 400 characters — "
        "the Bank still holds the pre-v9 truncated parse"
    )


async def test_no_current_list_item_is_cut_at_the_old_400_char_cap(session) -> None:  # type: ignore[no-untyped-def]
    """Parser v11 (HR-340). At v10, 5,716 of 138,212 Decision Making / Problem Solving
    items and contacts (4.1%) sat at EXACTLY 400 characters, against 160 spread over
    390–399 — the unregistered ``_MAX_BULLET`` cut. Same 1% bound as the duty check: a
    share above it means the Bank still holds the cut parse; an item over a configured
    cap means a reader ignored the knob."""
    from src.jd_core.parser import PARSER_VERSION
    from src.jd_core.rules import get_rules

    cap = get_rules().segmentation.bullet_max_chars
    at_400, over_cap, total = (
        await session.execute(
            text(
                "WITH p AS (SELECT parsed FROM parsed_jds WHERE parser_version = :v), "
                "i AS ("
                " SELECT x FROM p, jsonb_array_elements_text("
                "  coalesce(p.parsed->'decision_making', '[]')) x"
                " UNION ALL SELECT x FROM p, jsonb_array_elements_text("
                "  coalesce(p.parsed->'problem_solving', '[]')) x"
                " UNION ALL SELECT x FROM p, jsonb_array_elements_text("
                "  coalesce(p.parsed->'relationships'->'internal', '[]')) x"
                " UNION ALL SELECT x FROM p, jsonb_array_elements_text("
                "  coalesce(p.parsed->'relationships'->'external', '[]')) x) "
                "SELECT count(*) FILTER (WHERE length(x) = 400), "
                "count(*) FILTER (WHERE :cap > 0 AND length(x) > :cap), count(*) FROM i"
            ),
            {"v": PARSER_VERSION, "cap": cap or 0},
        )
    ).one()
    print(f"\n  list items at {PARSER_VERSION}: {total}; at exactly 400: {at_400}")
    assert total > 0, "no list items at the current parser version"
    assert over_cap == 0, f"{over_cap} items exceed the configured cap {cap}"
    assert at_400 / total < 0.01, (
        f"{at_400} of {total} list items sit at exactly 400 characters — "
        "the Bank still holds the pre-v11 truncated parse"
    )


async def test_every_live_apsa_role_exports_and_rereads_its_duties(session) -> None:  # type: ignore[no-untyped-def]
    """EVERY current non-CUPE role, not a sample: exported and re-read, each comes back
    with the same number of duties — and with nothing else lost either — unless the
    loss is one the JDFN PARSER cannot read whatever the export prints
    (``tests/export_roundtrip.py :: jdfn_parser_limits``; each is a parser change).

    MEASURED 2026-10-19 (this branch): duty count survives for 1,874 of 1,876 roles
    (99.9%; pre-J4: 78, 4.2%); the full oracle holds for 1,872. The rest are parser
    limits: 2 roles have a duty over 200 characters with two semicolons (split by
    ``_maybe_split_semicolons``), 1 a title holding "Department" (``NEXT_LABEL_RX``
    cuts the label value there), 1 a position number that is a faculty name with
    spaces (the parser reads one token). Any OTHER loss is an export defect.
    """
    from src.jd_core.models.parsed_jd import SFUJobDescription
    from src.jd_core.models.quality import WJQ_TEMPLATE
    from src.jd_core.quality.validators import template_of
    from tests.export_roundtrip import jdfn_parser_limits, jdfn_unexplained_losses

    rows = (await session.execute(text(f"""
                WITH cur AS ({_CURRENT})
                SELECT cluster_id, content FROM cur c
            """))).all()
    total = duty_kept = 0
    unexplained: list[str] = []
    for cid, content in rows:
        if template_of(SFUJobDescription.model_validate(content)) == WJQ_TEMPLATE:
            continue
        total += 1
        jd, _, result = _export_and_reparse(content)
        if len(jd.duties) == len(result.jd.duties):
            duty_kept += 1
        elif "duty" not in jdfn_parser_limits(jd):
            unexplained.append(
                f"{cid}: {len(jd.duties)} duties exported, "
                f"{len(result.jd.duties)} re-read"
            )
        unexplained += [
            f"{cid}: {loss}" for loss in jdfn_unexplained_losses(jd, result.jd)
        ]
    assert total, "no current non-CUPE role — an empty Bank is not a pass"
    assert not unexplained, (
        f"duty count survives for {duty_kept}/{total} roles; "
        f"{len(unexplained)} losses no parser limit explains: {unexplained[:10]}"
    )


async def test_a_builder_apsa_draft_exports_every_new_field(session) -> None:  # type: ignore[no-untyped-def]
    """Track J4, end to end through the HTTP routes a person uses: an APSA draft with a
    Position #, how/why sub-bullets, a criminal record check and the supervisor's title
    and position # is checked (the live near-duplicate guard runs against the real
    Bank, Neo4j and embed host) and exported, and every field is in the `.docx` —
    re-read by the Bank's own ingest path.

    🔴 PERSISTS NOTHING, and proves it: the session handed to the routes refuses
    ``commit`` (and is rolled back), and the Bank's ``canonical_jds`` row count is the
    same before and after. Neither route writes by design (check = assess + read-only
    guard; export = render), so this pins the design rather than trusting it.
    """
    import html as html_lib
    from urllib.parse import urlencode

    from httpx import ASGITransport, AsyncClient

    from src.api.deps import transient_dev_user
    from src.api.main import app, get_session
    from src.api.routes.auth import require_ui_user
    from src.jd_bank.db.models import DocumentFormat
    from src.jd_bank.ingest.extract import extract_text
    from src.jd_core.parser.segmenter import parse_jd
    from src.jd_core.rules import get_rules
    from src.settings import get_settings

    count_sql = text("SELECT count(*) FROM canonical_jds")
    before = (await session.execute(count_sql)).scalar_one()

    engine = create_async_engine(_DB)
    maker = async_sessionmaker(engine, expire_on_commit=False)

    async def _read_only_session():  # type: ignore[no-untyped-def]
        async with maker() as s:

            async def _refuse() -> None:
                raise AssertionError("the Builder smoke must not commit to the Bank")

            s.commit = _refuse  # type: ignore[method-assign]
            try:
                yield s
            finally:
                await s.rollback()

    async def _user(request: Request):  # type: ignore[no-untyped-def]
        user = transient_dev_user(get_settings())
        request.state.user = user
        request.state.csrf_token = ""
        return user

    app.dependency_overrides[get_session] = _read_only_session
    app.dependency_overrides[require_ui_user] = _user
    form = [
        ("form", "jdfn"),
        ("title", "Smoke Test Academic Programs Manager"),
        ("employee_group", "apsa"),
        ("position_number", "99990001"),
        ("supervisor_title", "Director, Smoke Operations"),
        ("supervisor_position_number", "99990002"),
        ("position_summary", "Provides operational support for academic programs."),
        ("duties_verb", "Manages"),
        ("duties_statement", "Manages the delivery of academic programs by:"),
        ("duties_allocation", "60"),
        (
            "duties_how_why",
            "Representing the department on committees.\nPlanning work.",
        ),
        ("duties_verb", "Leads"),
        ("duties_statement", "Leads staffing processes"),
        ("duties_allocation", "40"),
        ("duties_how_why", ""),
        ("criminal_record_check", "on"),
        ("include_sfu_boilerplate", "on"),
    ]
    headers = {"content-type": "application/x-www-form-urlencoded"}
    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://smoke") as client:
            check = await client.post(
                "/jd-bank/ui/compose/new", content=urlencode(form), headers=headers
            )
            assert check.status_code == 200, check.status_code
            found = re.search(r'name="answers_json" value="([^"]*)"', check.text)
            assert found is not None, "the check page offers no export"
            export = await client.post(
                "/jd-bank/ui/compose/export",
                content=urlencode(
                    [
                        ("answers_json", html_lib.unescape(found.group(1))),
                        ("form", "jdfn"),
                    ]
                ),
                headers=headers,
            )
    finally:
        app.dependency_overrides.clear()
        await engine.dispose()

    assert export.status_code == 200 and export.content[:2] == b"PK"
    body = extract_text(export.content, DocumentFormat.DOCX)
    back = parse_jd(body).jd
    assert back.position_number == "99990001"
    assert len(back.duties) == 2
    # Parser v9 (HR-264): the "… by:" headline re-reads as the duty and its sub-bullets
    # as its how_why — no longer fused into the statement.
    assert back.duties[0].statement.startswith(
        "Manages the delivery of academic programs"
    )
    assert "Representing the department on committees." in back.duties[0].how_why
    assert "Director, Smoke Operations" in body and "99990002" in body
    assert get_rules().apsa_form.security_check_sentence in body
    for passage in get_rules().boilerplate.about_sfu:
        assert passage in body
    after = (await session.execute(count_sql)).scalar_one()
    assert after == before, f"canonical_jds went {before} -> {after}: the smoke wrote"


# ── CUPE FORM STRUCTURE (Track J2) — authored through the HTTP routes ──────
#
# The unit suite proves the J2 structure on fixtures. These drive the REAL app (the
# `library` fixture: httpx ASGI transport, live session, CAS overridden) through the
# routes a CUPE author uses — Check (POST /compose/new), Clone (GET /clone-role/{id})
# and Export (POST /compose/export) — then read the `.docx` back with the Bank's own
# `extract_text` -> `parse_jd`.
#
# 🔴 READ-ONLY. None of those three routes persists anything (only /compose/submit
# writes, and it is never called here); the first test also COUNTS `canonical_jds`
# before and after, so "it wrote nothing" is checked on the Bank, not assumed.
#
# PARSER BOUNDARY, closed by parser v9: the WJQ parser used to read at most twelve
# functions back (majors first), so HR's 14-function Dec-2024 sample lost two on
# re-parse. Since v9 the ceiling is `segmentation.wjq_duty_max_count` (HR-263, 120) and
# the round trip loses nothing.

#: HR's Dec-2024 pre-classified sample (fixtures/hr/cupe/, S20): 11 major + 3 minor.
_J2_MAJORS: list[tuple[str, str, str]] = [
    ("Responds", "Responds to requests for information", "daily"),
    ("Types", "Types letters, reports and general correspondence", "daily"),
    ("Processes", "Processes a variety of forms and documents", "daily"),
    ("Creates", "Creates and maintains system and paper based records", "daily"),
    ("Responds", "Responds to routine and general problems", "daily"),
    ("Provides", "Provides secretarial support for travel and events", "weekly"),
    ("Conducts", "Conducts preliminary reviews of information", "weekly"),
    ("Coordinates", "Coordinates meetings and arranges appointments", "weekly"),
    ("Maintains", "Maintains office files", "weekly"),
    ("Processes", "Processes mail outs", "semester"),
    ("Maintains", "Maintains the integrity of information databases", "semester"),
]
_J2_MINORS: list[tuple[str, str]] = [
    ("Purges", "Purges and archives records"),
    ("Conducts", "Conducts simple information system and database searches"),
    (
        "Performs",
        "Performs other related duties and responsibilities consistent with the job "
        "description and classification on request",
    ),
]


def _j2_pairs() -> list[tuple[str, str]]:
    """The Builder form as a browser posts it, every J2 control used."""
    pairs: list[tuple[str, str]] = [
        ("form", "wjq"),
        ("title", "Department Secretary (J2 smoke)"),
        ("department", "Department of History"),
        ("position_number", "40001"),
        ("current_classification", "Secretary Grade 6"),
        ("supervisor_title", "Department Manager"),
        ("date_completed", "2026-10-19"),
        ("completed_by", "supervisor"),
        ("position_summary", "Provides secretarial support to the department."),
    ]
    for verb, statement, frequency in _J2_MAJORS:
        pairs += [
            ("major_functions_action_verb", verb),
            ("major_functions_statement", statement),
            ("major_functions_frequency", frequency),
        ]
    for verb, statement in _J2_MINORS:
        pairs += [
            ("minor_functions_action_verb", verb),
            ("minor_functions_statement", statement),
        ]
    pairs += [
        ("level_of_independence_levels", "B"),
        ("level_of_independence", "Works from general instructions."),
        ("training_exercised_levels", "B"),
        ("training_exercised_levels", "C"),
        ("direction_exercised_levels", "A"),
        ("continuing_education_levels", "B"),
        ("continuing_education_levels", "D"),
        ("contacts_contact", "Students"),
        ("contacts_scope", "internal"),
        ("contacts_duration", "< 1 hour"),
        ("contacts_frequency", "Frequent"),
        ("contacts_contact", "General public"),
        ("contacts_scope", "external"),
        ("contacts_duration", "1-2 hours"),
        ("contacts_frequency", "Occasional"),
        ("impact_of_errors", "Typing errors are caught by the reader."),
        ("effort_rows_effort", "Visual"),
        ("effort_rows_duration", "1-2 hours"),
        ("effort_rows_frequency", "Frequent"),
        ("location_rows_location", "General office"),
        ("location_rows_hours", "35 / 35"),
        ("uncomfortable_rows_condition", "Distracting noise"),
        ("uncomfortable_rows_frequency", "Occasional"),
        ("hazard_rows_condition", "Dealing with complaints"),
        ("hazard_rows_frequency", "Occasional"),
        ("education", "High school graduation"),
        ("certification", "Office administration certificate"),
        ("experience_years", "2"),
        ("experience", "Related office experience"),
        ("equivalency", "not_acceptable"),
        ("equivalency_rationale", "The certificate is required by the funder."),
        ("occupational_skills_text", "use standard office applications"),
        ("occupational_skills_helper", "Ability to"),
        ("occupational_skills_text", "university records procedures"),
        ("occupational_skills_helper", "Knowledge of"),
        ("occupational_skills_text", "55 wpm keyboarding skill"),
        ("occupational_skills_helper", ""),
        ("occupational_requirements", "Valid driver's licence"),
    ]
    return pairs


_FORM_HEADERS = {"content-type": "application/x-www-form-urlencoded"}
_ANSWERS_JSON = re.compile(r'name="answers_json" value="([^"]*)"')


def _answers_json(page: str) -> str:
    from html import unescape

    match = _ANSWERS_JSON.search(page)
    assert match is not None, "the Builder page carries no answers_json"
    return unescape(match.group(1))


async def _export_lines(client, raw: str) -> list[str]:  # type: ignore[no-untyped-def]
    from urllib.parse import urlencode

    from src.jd_bank.db.models import DocumentFormat
    from src.jd_bank.ingest.extract import extract_text

    resp = await client.post(
        "/jd-bank/ui/compose/export",
        content=urlencode([("form", "wjq"), ("answers_json", raw)]),
        headers=_FORM_HEADERS,
    )
    assert resp.status_code == 200, f"export -> {resp.status_code}"
    assert resp.content[:2] == b"PK", "export did not return a .docx"
    return extract_text(resp.content, DocumentFormat.DOCX).splitlines()


async def test_a_fourteen_function_cupe_draft_authored_through_the_routes_exports_whole(  # type: ignore[no-untyped-def]
    library, session
) -> None:
    """HR's 11 + 3 sample, authored through Check, exported through Export: every
    function in its section, the (D)/(W)/(M)/(S) codes, the ticked levels, the table
    rows, section 13's certification / years / equivalency / requirements and the
    Occupational Skills helpers are all ON the form; HR's box is blank; no APSA footer;
    on re-parse nothing is lost (parser v9 reads all fourteen); and the Bank
    gained no row."""
    from urllib.parse import urlencode

    from src.jd_bank.composer.wjq_answers import WJQAnswers
    from src.jd_bank.composer.wjq_assemble import assemble_wjq_jd
    from src.jd_core.parser.segmenter import parse_jd
    from src.jd_core.rules import get_rules
    from tests.export_roundtrip import cupe_export_text_losses, cupe_round_trip_losses

    rules = get_rules()
    count = text("SELECT count(*) FROM canonical_jds")
    before = (await session.execute(count)).scalar_one()

    page = await library.post(
        "/jd-bank/ui/compose/new", content=urlencode(_j2_pairs()), headers=_FORM_HEADERS
    )
    assert page.status_code == 200, f"Check -> {page.status_code}"
    assert "Could not read the draft" not in page.text, "the Builder refused the draft"
    raw = _answers_json(page.text)
    answers = WJQAnswers.model_validate_json(raw)
    assert len(answers.major_functions) == len(_J2_MAJORS)
    assert len(answers.minor_functions) == len(_J2_MINORS)
    assert [f.frequency for f in answers.major_functions] == [f for *_, f in _J2_MAJORS]

    lines = await _export_lines(library, raw)
    jd = assemble_wjq_jd(answers)
    assert jd.wjq_form is not None
    # Nothing dropped on the way OUT — checked on the export text, so the parser's own
    # ceilings cannot hide a loss.
    assert cupe_export_text_losses(jd, lines, rules) == []
    body = "\n".join(lines)
    for _, statement, _ in _J2_MAJORS:
        assert statement in body
    for _, statement in _J2_MINORS:
        assert statement in body, f"minor function {statement[:30]!r} dropped"
    for line in rules.cupe_form.banner:
        assert line in body, f"CUPE banner line {line!r} missing"
    for skill in (
        "Ability to use standard office applications",
        "Knowledge of university records procedures",
    ):
        assert skill in body, f"Occupational Skills helper lost: {skill!r}"

    # ...and back IN through the Bank's own parser: nothing lost (parser v9).
    result = parse_jd(body)
    assert result.template == "wjq", "the export is not read as a CUPE form"
    losses = cupe_round_trip_losses(jd, result.jd, rules)
    assert losses == [], losses  # parser v9 (HR-263) re-reads all fourteen

    after = (await session.execute(count)).scalar_one()
    assert after == before, f"the smoke WROTE to the live Bank: {before} -> {after}"


async def test_a_live_cupe_role_clones_into_the_j2_form_and_exports_whole(  # type: ignore[no-untyped-def]
    library, session
) -> None:
    """A live CUPE role holding knowledge AND ability lines, cloned through the route:
    knowledge + skill lines land in the one Occupational Skills list (Q9, option C);
    every ABILITY line lands in Occupational Requirement(s) (owner ruling 2026-10-19,
    "Abilities → Requirements", HR-251) and the export prints it under that block —
    where the role's own export already puts it; the clone re-parses with no loss."""
    from src.jd_bank.composer.wjq_answers import WJQAnswers
    from src.jd_bank.composer.wjq_assemble import assemble_wjq_jd
    from src.jd_core.parser.segmenter import parse_jd
    from src.jd_core.rules import get_rules
    from tests.export_roundtrip import cupe_round_trip_losses

    rules = get_rules()
    # A K-or-S line, not specifically a "knowledge" one: the WJQ parser never emits
    # `knowledge` (its Occupational Skills cue reads as `skill`), so only an LLM rewrite
    # ever put one on a CUPE draft. MEASURED on the v9 Bank (deterministic --no-llm
    # drafts): 0 of 635 CUPE roles carry `knowledge`, 538 carry `ability`. Knowledge
    # and skill land in the SAME Occupational Skills list, so either exercises it; the
    # ability line is what exercises "Abilities -> Requirements" (M3, HR-251).
    cid, content = await _first_current(
        session,
        "c.content->>'employee_group' = 'cupe' "
        "AND jsonb_array_length(c.content->'duties') > 0 "
        "AND jsonb_array_length(c.content->'qualifications') BETWEEN 5 AND 30 "
        "AND (c.content->'qualifications' @> '[{\"kind\": \"knowledge\"}]' "
        "     OR c.content->'qualifications' @> '[{\"kind\": \"skill\"}]') "
        "AND c.content->'qualifications' @> '[{\"kind\": \"ability\"}]'",
    )
    page = await library.get(f"/jd-bank/ui/compose/clone-role/{cid}")
    assert page.status_code == 200, f"clone {cid} -> {page.status_code}"
    assert "Could not read the draft" not in page.text, f"clone {cid} refused"
    raw = _answers_json(page.text)
    answers = WJQAnswers.model_validate_json(raw)
    ks = [q for q in content["qualifications"] if q["kind"] in {"knowledge", "skill"}]
    abilities = [
        q["text"].strip() for q in content["qualifications"] if q["kind"] == "ability"
    ]
    assert abilities, f"role {cid} has no ability line — the query picked badly"
    assert len(answers.occupational_skills) == len(ks), f"role {cid}: K/S lost"
    assert answers.occupational_requirements == abilities, f"role {cid}: A misplaced"
    assert len(answers.major_functions) == len(content["duties"])

    lines = await _export_lines(library, raw)
    norm = [" ".join(ln.split()) for ln in lines]
    form = rules.cupe_form
    requirements_at = norm.index(
        " ".join(form.qualifications_requirements_prompt.split())
    )
    sign_off_at = next(
        i
        for i, ln in enumerate(norm)
        if ln.endswith(rules.wjq.section_headings["approval_review"][0])
    )
    for line in abilities:
        where = [i for i, ln in enumerate(norm) if ln == " ".join(line.split())]
        assert any(requirements_at < i < sign_off_at for i in where), (
            f"role {cid}: ability line {line[:40]!r} is not printed under "
            "Occupational Requirement(s)"
        )
    jd = assemble_wjq_jd(answers)
    result = parse_jd("\n".join(lines))
    assert result.template == "wjq"
    losses = cupe_round_trip_losses(jd, result.jd, rules)
    assert losses == [], f"role {cid}: the J2 clone lost fields: {losses}"


async def test_every_live_cupe_role_still_clones_and_reassembles(session) -> None:  # type: ignore[no-untyped-def]
    """Every current CUPE role, not a sample: the J2 contract must still load it
    (the answers model is stricter than the old one in places), keep every duty,
    contact and K/S/A line, and reassemble — or the Builder would refuse to clone it."""
    from src.jd_bank.composer.wjq_assemble import assemble_wjq_jd, wjq_answers_from_jd
    from src.jd_core.models.parsed_jd import SFUJobDescription

    rows = (await session.execute(text(f"""
                WITH cur AS ({_CURRENT})
                SELECT cluster_id, content FROM cur c
                WHERE c.content->>'employee_group' = 'cupe'
            """))).all()
    assert rows, "no current CUPE role — an empty Bank is not a pass"
    broken: list[str] = []
    for cid, content in rows:
        jd = SFUJobDescription.model_validate(content)
        try:
            answers = wjq_answers_from_jd(jd)
            again = assemble_wjq_jd(answers)
        except ValueError as exc:  # pydantic's ValidationError is a ValueError
            broken.append(f"{cid}: {str(exc)[:120]}")
            continue
        ks = [q for q in jd.qualifications if q.kind in {"knowledge", "skill"}]
        abilities = [q for q in jd.qualifications if q.kind == "ability"]
        rel = jd.relationships
        contacts = len(rel.internal) + len(rel.external) if rel else 0
        if (
            len(again.duties) != len(jd.duties)
            or len(answers.occupational_skills) != len(ks)
            or len(answers.occupational_requirements) != len(abilities)
            or len(answers.contacts) != contacts
        ):
            broken.append(f"{cid}: content lost on clone")
    assert not broken, f"{len(broken)} of {len(rows)} CUPE roles: {broken[:5]}"


# ── 13-17. Builder search (Track I2) — dead host, current parse, typos, latency ────
#
# Through the REAL Builder route (`/jd-bank/ui/compose/search`) on the `library`
# fixture's app (CAS overridden, live Postgres / Neo4j / embed host), plus the search
# service where the property is about rows rather than the page.

#: Every Builder hit renders exactly one "start from" link: the harmonized role, or the
#: raw archive document when it belongs to no role.
_CLONE_LINK = re.compile(r'href="/jd-bank/ui/compose/clone(-role)?/([0-9a-f-]{36})"')

#: The form a manager would plausibly pick for each eval query — the spike's own
#: assignment (search-nlp-spike.md §2): CUPE-type jobs on the WJQ form, the rest JDFN.
_BUILDER_FORM = {
    "E1": "wjq",
    "E4": "wjq",
    "P1": "wjq",
    "P4": "wjq",
    "C2": "wjq",
    "A3": "wjq",
}

#: The two typo queries I2 must recover in BOTH boxes: (query, Builder form, relevant).
_TYPOS = (
    (
        "adminstrative cordinator",
        "jdfn",
        re.compile(r"administrative co-?ordinator", re.I),
    ),
    ("labratory techician", "wjq", re.compile(r"lab(oratory)? technician", re.I)),
)


async def _builder(client, q: str, form: str = "jdfn"):  # type: ignore[no-untyped-def]
    resp = await client.get("/jd-bank/ui/compose/search", params={"q": q, "form": form})
    assert resp.status_code == 200, f"/compose/search?q={q!r} -> {resp.status_code}"
    return resp, list(dict.fromkeys(_CLONE_LINK.findall(resp.text)))


async def _builder_rows(session, links):  # type: ignore[no-untyped-def]
    """``(title, department, group)`` for each Builder hit, read from the Bank itself:
    the role's current canonical, or the document's CURRENT parse."""
    from src.jd_core.parser import PARSER_VERSION

    roles = [i for kind, i in links if kind]
    docs = [i for kind, i in links if not kind]
    rows = []
    if roles:
        rows += (
            await session.execute(
                text(
                    "SELECT content->>'title', content->>'department', "
                    f"content->>'employee_group' FROM ({_CURRENT}) cur "
                    "WHERE cluster_id = ANY(CAST(:ids AS uuid[]))"
                ),
                {"ids": roles},
            )
        ).all()
    if docs:
        rows += (
            await session.execute(
                text(
                    "SELECT parsed->>'title', parsed->>'department', "
                    "parsed->>'employee_group' FROM parsed_jds "
                    "WHERE parser_version = :v "
                    "AND source_document_id = ANY(CAST(:ids AS uuid[]))"
                ),
                {"ids": docs, "v": PARSER_VERSION},
            )
        ).all()
    return rows


async def test_the_live_bank_has_the_title_trigram_indexes(session) -> None:  # type: ignore[no-untyped-def]
    """Migration 0007 is applied and its concurrent builds finished: without it the
    typo fallback has no operator and the document-title pass is back to a
    multi-second sequential scan."""
    extensions = set(
        (await session.scalars(text("SELECT extname FROM pg_extension"))).all()
    )
    valid = dict(
        (
            await session.execute(
                text(
                    "SELECT c.relname, i.indisvalid FROM pg_index i "
                    "JOIN pg_class c ON c.oid = i.indexrelid WHERE c.relname IN "
                    "('ix_parsed_jds_version_title_col_trgm',"
                    " 'ix_canonical_jds_title_trgm')"
                )
            )
        ).all()
    )
    assert {
        "pg_trgm",
        "btree_gin",
    } <= extensions, "run `alembic upgrade head` (0007/0008)"
    assert valid == {
        "ix_parsed_jds_version_title_col_trgm": True,
        "ix_canonical_jds_title_trgm": True,
    }, f"title trigram indexes missing or INVALID: {valid}"


async def test_builder_with_a_dead_embed_host_keeps_title_hits_and_banner(  # type: ignore[no-untyped-def]
    library, session
) -> None:
    """The measured 500 (spike, evidence/gpudown.py): a refused embed host raised
    straight through the route's `except TimeoutError`, throwing the title hits away.

    The sampled title must match FEWER titles than a page holds: when the title passes
    fill the page the embed host is never asked, so there is nothing to degrade (the
    spike's "Financial" case). Chosen deterministically from the live titles."""
    from openai import AsyncOpenAI

    from src.api.main import app
    from src.api.routes.compose import get_embed_client
    from src.jd_bank.embeddings.client import EmbedClient
    from src.jd_core.parser import PARSER_VERSION

    roles = (
        await session.execute(
            text(
                f"SELECT cluster_id, content->>'title', content->>'employee_group' "
                f"FROM ({_CURRENT}) cur ORDER BY md5(cluster_id::text)"
            )
        )
    ).all()
    doc_titles = (
        await session.scalars(
            text(
                "SELECT lower(parsed->>'title') FROM parsed_jds "
                "WHERE parser_version = :v"
            ),
            {"v": PARSER_VERSION},
        )
    ).all()
    role_titles = [(t or "").lower() for _c, t, _g in roles]

    def title_matches(t: str) -> int:
        in_roles = sum(t in r for r in role_titles)
        return in_roles + sum(t in (d or "") for d in doc_titles)

    cluster_id, title = next(
        (cid, t)
        for cid, t, group in roles
        if len(t or "") > 12 and group != "cupe" and title_matches(t.lower()) < 5
    )
    # Nothing listens on port 9: every connection is refused immediately.
    dead = AsyncOpenAI(base_url="http://127.0.0.1:9/v1", api_key="x", max_retries=0)
    app.dependency_overrides[get_embed_client] = lambda: EmbedClient(client=dead)

    resp, links = await _builder(library, title)

    assert (
        "-role",
        str(cluster_id),
    ) in links, f"the title hit for {title!r} was lost when the embed host is down"
    assert "Search by meaning is unavailable" in resp.text, "no banner shown"


async def test_no_builder_title_hit_comes_from_a_superseded_parse(session) -> None:  # type: ignore[no-untyped-def]
    """Measured before I2: "%Coordinator%" matched 47 documents ONLY through an old
    parse and showed the old title. Every document title hit must carry the title of
    that document's CURRENT parse — checked with the parser's own predicate.

    Drives the Builder's document-title pass itself: through the whole search, the
    role-title pass fills the page first for words this common and the document pass
    is never reached."""
    from src.jd_bank.composer.search import SearchHit, _title_matches
    from src.jd_core.parser import PARSER_VERSION

    checked = 0
    for query in ("Coordinator", "Assistant", "Advisor", "Manager"):
        found = await _title_matches(session, query, limit=100)
        docs = [
            SearchHit(source_document_id=sid, title=jd.title, match="title")
            for sid, jd in found.items()
        ]
        assert docs, f"{query!r}: no document title hits to check"
        current = dict(
            (
                await session.execute(
                    text(
                        "SELECT source_document_id::text, parsed->>'title' "
                        "FROM parsed_jds WHERE parser_version = :v "
                        "AND source_document_id = ANY(CAST(:ids AS uuid[]))"
                    ),
                    {
                        "v": PARSER_VERSION,
                        "ids": [str(h.source_document_id) for h in docs],
                    },
                )
            ).all()
        )
        for hit in docs:
            assert current.get(str(hit.source_document_id)) == hit.title, (
                f"{query!r}: document {hit.source_document_id} was found as "
                f"{hit.title!r}, which is not its current parse's title"
            )
            assert query.lower() in hit.title.lower()
            checked += 1
    assert checked > 0


@pytest.mark.parametrize(("query", "form", "relevant"), _TYPOS, ids=["A4", "lab"])
async def test_typo_queries_find_a_relevant_role_in_both_boxes(  # type: ignore[no-untyped-def]
    library, session, query, form, relevant
) -> None:
    """Spike A4-style queries: both returned NOTHING relevant before I2, in either
    box (no typo tolerance anywhere)."""
    _, ids = await _search_ids(library, query, limit=10)
    rows = (
        await session.execute(
            text(
                f"SELECT content->>'title' FROM ({_CURRENT}) cur "
                "WHERE cluster_id = ANY(CAST(:ids AS uuid[]))"
            ),
            {"ids": ids[:10]},
        )
    ).all()
    assert any(
        relevant.search(t or "") for (t,) in rows
    ), f"library: no relevant role in the top 10 for {query!r}: {[t for (t,) in rows]}"

    _, links = await _builder(library, query, form)
    titles = [t for t, _d, _g in await _builder_rows(session, links[:10])]
    assert any(
        relevant.search(t or "") for t in titles
    ), f"builder ({form}): no relevant hit in the top 10 for {query!r}: {titles}"


async def test_builder_search_meets_its_latency_budget_and_recall_floor(  # type: ignore[no-untyped-def]
    library, session
) -> None:
    """The 22 reviewed queries plus the two typo queries, each through the Builder
    route under the form a manager would pick. p95 wall time must be within HR-242's
    budget (measured before I2: p50 3.10 s, p95 3.57 s, dominated by the 2.7 s
    document-title sequential scan), and the Builder must clear the same hit@10 floor
    the library does. Ranked hits only — never a score."""
    import time

    from src.jd_core.rules import get_rules
    from tests.search_eval import load_eval

    budget = get_rules().embeddings.builder_search_p95_budget_seconds
    floor, queries = load_eval()
    await _builder(library, "warm up the embedding model")  # a cold model load

    times: list[float] = []
    hits, misses = 0, []
    for q in queries:
        started = time.perf_counter()
        _, links = await _builder(library, q.query, _BUILDER_FORM.get(q.id, "jdfn"))
        times.append(time.perf_counter() - started)
        if any(q.relevant(*row) for row in await _builder_rows(session, links[:10])):
            hits += 1
        else:
            misses.append(f"{q.id} {q.query!r}")
    for query, form, _relevant in _TYPOS:
        started = time.perf_counter()
        await _builder(library, query, form)
        times.append(time.perf_counter() - started)

    times.sort()
    p95 = times[min(len(times) - 1, round(0.95 * (len(times) - 1)))]
    print(
        f"builder search n={len(times)} p50={times[len(times) // 2]:.2f}s "
        f"p95={p95:.2f}s max={times[-1]:.2f}s budget={budget}s hit@10={hits}"
    )
    assert p95 <= budget, f"Builder search p95 {p95:.2f}s exceeds HR-242's {budget}s"
    assert (
        hits >= floor
    ), f"Builder hit@10 = {hits}/{len(queries)} (floor {floor}); misses: {misses}"


async def test_a_failed_rewrite_records_its_reason(session) -> None:  # type: ignore[no-untyped-def]
    """P6 (FINDINGS §13b): a rewrite or audit that fails records WHY on the draft.

    Scoped to packets that carry the ``rewrite_error`` key, i.e. drafts written by a
    producer with P6 in it. ⚠ On a Bank whose drafts all predate P6 this asserts nothing
    and says so in its message; it bites from the first producer run after P6 lands
    (the v9 retry of its 641 ``rewrite_failed`` drafts is the first)."""
    failed = "(p->>'rewrite_failed')::bool"
    reason = "p->>'rewrite_error'"
    written, failed_no_reason, ok_with_reason = (await session.execute(text(f"""
                SELECT count(*),
                       count(*) FILTER (WHERE {failed} AND {reason} IS NULL),
                       count(*) FILTER (WHERE NOT {failed} AND {reason} IS NOT NULL)
                FROM (SELECT change_log->'pipeline' AS p FROM canonical_jds) c
                WHERE p ? 'rewrite_error'
            """))).one()
    assert failed_no_reason == 0, (
        f"{failed_no_reason} of {written} drafts written since P6 failed their rewrite "
        "and recorded no reason"
    )
    assert (
        ok_with_reason == 0
    ), f"{ok_with_reason} drafts carry a rewrite_error although the rewrite landed"
    print(f"P6: {written} drafts written since P6 carry the reason fields")


async def test_the_inference_host_holds_a_full_rewrite_window() -> None:
    """HR-341. The Bank's prose is only as good as the window it was written in: on
    2026-11-21 the host served the rewrite model at 4,096 tokens and cut every longer
    prompt with no error. This is the same check the producer runs before a pass (the
    loaded model's ``context_length`` from Ollama's ``/api/ps``), made against the REAL
    host through the REAL client (egress guard included), so smoke is red while the
    host would truncate a rewrite. HR-343: the same check for GPU placement."""
    from src.jd_bank.llm.client import ChatClient
    from src.jd_core.rules import get_rules

    rules = get_rules()
    client = ChatClient(rules=rules)
    # HR-342: the client the producer builds waits the rulebook's time for a reply and
    # never retries behind its own loop. On 2026-11-21 it waited the SDK's 600 s, nine
    # times over, and a pass produced nothing for 80 minutes.
    from openai import Timeout

    sdk = client._client
    assert isinstance(sdk.timeout, Timeout)
    assert sdk.timeout.read == rules.rewrite.request_timeout_seconds
    assert sdk.timeout.connect == 5.0
    assert sdk.max_retries == 0
    try:
        window = await client.assert_context_window(rules.rewrite.min_context_tokens)
        # HR-343: and it is on the GPU. On 2026-11-21 it answered from the CPU, so
        # every rewrite would now time out, fail, and replace earlier prose.
        on_gpu = await client.assert_on_gpu(rules.rewrite.min_vram_fraction)
    finally:
        await client.close()
    bound = rules.rewrite.request_timeout_seconds
    print(
        f"\n  {client.model}: served with a {window}-token context window, "
        f"{on_gpu:.0%} in GPU memory; requests bounded at {bound:g} s, no SDK retries"
    )


# ── QUERY UNDERSTANDING (Track I3) — the LLM read of a search, through the routes ──
#
# Ships OFF (HR-315). Off, the property that matters is NEGATIVE — no chat client is
# ever built by either search page — and a negative is exactly what a fixture suite
# cannot prove about the live app, so it is pinned here through the real routes. On,
# the property is a REAL plan call on fixed queries, within the rulebook budget, with
# the guard holding (no group the person did not type). Enabling it therefore ties
# shipping to the inference host being up (Directive #0), which is why it is off.


async def test_search_pages_build_no_chat_client_while_understanding_is_off(  # type: ignore[no-untyped-def]
    library,
) -> None:
    from src.api.main import app
    from src.api.routes.compose import get_chat_client_factory
    from src.jd_core.rules import get_rules

    if get_rules().search.query_understanding_enabled:
        pytest.skip("query understanding is ON: the live plan test below covers it")
    built: list[int] = []

    def forbidden() -> None:
        built.append(1)
        raise AssertionError("a chat client was built while query understanding is OFF")

    app.dependency_overrides[get_chat_client_factory] = lambda: forbidden
    try:
        for url in ("/jd-bank/ui/library", "/jd-bank/ui/compose/search"):
            resp = await library.get(url, params={"q": "financial analyst"})
            assert resp.status_code == 200, f"{url} -> {resp.status_code}"
            assert (
                "Read as:" not in resp.text
            ), f"{url} showed a model reading while OFF"
    finally:
        app.dependency_overrides.pop(get_chat_client_factory, None)
    assert built == []


async def test_live_query_plan_is_guarded_and_within_budget(library) -> None:  # type: ignore[no-untyped-def]
    import time

    from src.jd_bank.query_plan import rulebook_chat_client, try_understand_query
    from src.jd_core.rules import get_rules

    rules = get_rules()
    if not rules.search.query_understanding_enabled:
        pytest.skip(
            "query understanding is OFF (HR-315); switch it on to make this real"
        )
    budget = rules.search.query_timeout_seconds
    for q in ("AP clerk", "coop coord", "IT sysadmin"):
        started = time.monotonic()
        plan = await try_understand_query(q, client_factory=rulebook_chat_client)
        elapsed = time.monotonic() - started
        assert plan is not None, f"no plan for {q!r} within {budget}s"
        assert elapsed <= budget + 0.5, f"{q!r} took {elapsed:.1f}s"
        assert plan.title_keywords[0] == q, "the words as typed must be searched first"
        assert plan.employee_group is None, "no group was typed, none may be applied"
        assert (
            plan.extra_keywords
        ), f"{q!r}: the model added no keyword — nothing gained"
    resp = await library.get("/jd-bank/ui/library", params={"q": "AP clerk"})
    assert resp.status_code == 200
    assert "Read as:" in resp.text


#: Internal vocabulary that must not reach the visible text of a page HR testers use
#: (UAT review 2026-11-19). The detail dashboards are labelled technical reports and
#: are exempt; their index, the funnel and every authoring/reading page are not.
_JARGON = re.compile(
    r"HR-\d{3}|\bdocs/|\b\w+\.(?:md|ya?ml|py|json)\b|\bparser\b|\brulebook\b"
    r"|\bJDFN\b|[Pp]arse confidence|\bTier 1/2/3\b|\bsingletons?\b|\bcosine\b"
)


def _visible_text(page: str) -> str:
    from html import unescape

    page = re.sub(r"(?is)<(script|style|title)\b.*?</\1>", " ", page)
    page = re.sub(r"(?s)<!--.*?-->", " ", page)
    return unescape(re.sub(r"\s+", " ", re.sub(r"(?s)<[^>]+>", " ", page)))


async def test_tester_facing_pages_speak_plain_language(library, session) -> None:  # type: ignore[no-untyped-def]
    """No internal ids, repo paths or pipeline vocabulary on the pages an HR tester
    reads — rendered from the live Bank, visible text only."""
    role = (
        await session.execute(
            text(
                f"SELECT cluster_id FROM ({_CURRENT}) cur "
                "WHERE jsonb_array_length(source_document_ids) > 3 "
                "ORDER BY cluster_id LIMIT 1"
            )
        )
    ).scalar()
    doc = (
        await session.execute(
            text("SELECT source_document_id FROM parsed_jds ORDER BY 1 LIMIT 1")
        )
    ).scalar()
    pages = [
        "/jd-bank/ui/library",
        "/jd-bank/ui/library?q=analyst",
        "/jd-bank/ui/library?q=61",
        "/jd-bank/ui/compose/search?q=Pos+61",
        f"/jd-bank/ui/role/{role}",
        f"/jd-bank/ui/role/{role}/comp-requisition",
        f"/jd-bank/ui/jd/{doc}",
        "/jd-bank/ui/archive",
        "/jd-bank/ui/collection/it",
        "/jd-bank/ui/funnel",
        "/jd-bank/ui/compose/new",
        "/jd-bank/ui/compose/new?form=wjq",
        "/jd-bank/ui/my-drafts",
        "/jd-bank/ui/queue",
        "/jd-bank/ui/dashboard",
    ]
    found: dict[str, list[str]] = {}
    for path in pages:
        resp = await library.get(path)
        assert resp.status_code == 200, path
        text_ = _visible_text(resp.text)
        hits = sorted({m.group(0) for m in _JARGON.finditer(text_)})
        if hits:
            found[path] = hits
    assert not found, f"internal vocabulary on tester pages: {found}"


async def test_a_position_number_search_reaches_its_files_on_the_live_bank(  # type: ignore[no-untyped-def]
    library, session
) -> None:
    """HR-339 through the real routes. Position 61 (the owner's PeopleSoft sample,
    "1 of 6") is filed under 8 archive files; the Library and the Builder must list
    them, and a sample of positions must reconcile with the reader over RAW rows."""
    from src.jd_bank.library.positions import find_position
    from src.jd_bank.positions import PositionIndex
    from src.jd_core.rules import get_rules

    seg = get_rules().segmentation
    rows = (
        await session.execute(text("SELECT id, filename FROM source_documents"))
    ).all()
    raw = PositionIndex.build(((r[0], r[1]) for r in rows), seg)
    role_rows = (
        await session.execute(
            text(
                f"SELECT cluster_id, s.value->>'source_id' FROM ({_CURRENT}) cur "
                "CROSS JOIN LATERAL jsonb_array_elements(cur.source_document_ids) s"
            )
        )
    ).all()
    roles_of: dict[str, set[uuid.UUID]] = {}
    for cluster_id, source_id in role_rows:
        roles_of.setdefault(source_id, set()).add(cluster_id)

    sample = sorted(raw.by_position)[:: max(1, len(raw.by_position) // 50)]
    for position in sample:
        lookup = await find_position(session, position)
        assert {f.source_document_id for f in lookup.files} == set(
            raw.docs_for(position)
        ), position
        for f in lookup.files:
            expected = roles_of.get(str(f.source_document_id), set())
            assert (f.role.cluster_id if f.role else None) in (expected or {None})

    sixty_one = raw.docs_for("00000061")
    assert len(sixty_one) >= 8
    resp = await library.get("/jd-bank/ui/library", params={"q": "61"})
    assert resp.status_code == 200
    assert f"Position 00000061 — {len(sixty_one)} files in the archive" in resp.text
    for doc_id in sixty_one:
        assert f"/jd-bank/ui/jd/{doc_id}" in resp.text
    resp = await library.get("/jd-bank/ui/compose/search", params={"q": "Pos 61"})
    assert resp.status_code == 200
    assert f"Position 00000061 — {len(sixty_one)} files in the archive" in resp.text
    assert "/jd-bank/ui/compose/clone" in resp.text


async def test_the_review_queue_pages_and_counts_every_live_draft(  # type: ignore[no-untyped-def]
    library, session
) -> None:
    """UAT review 2026-11-19: the queue was one 1.36 MB page of 2,499 rows with raw
    cluster ids and six-decimal scores. Through the real route: one page, a total that
    matches the Bank's own count of drafts, and no cluster id on the page."""
    from src.api.routes.ui import QUEUE_PAGE_SIZE

    drafts = (
        await session.execute(
            text("SELECT count(*) FROM canonical_jds WHERE status = 'DRAFT'")
        )
    ).scalar()
    resp = await library.get("/jd-bank/ui/queue")
    assert resp.status_code == 200
    shown = min(QUEUE_PAGE_SIZE, drafts)
    assert f"Showing {1 if drafts else 0}–{shown} of {drafts}" in resp.text
    assert resp.text.count("Review →") == shown
    assert len(resp.content) < 250_000, f"{len(resp.content):,} bytes"
    cluster = (
        await session.execute(
            text(
                "SELECT cluster_id::text FROM canonical_jds WHERE status = 'DRAFT' "
                "ORDER BY created_at, id LIMIT 1"
            )
        )
    ).scalar()
    assert cluster is None or cluster not in resp.text
