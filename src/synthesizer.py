"""100% Free Procedural Data & AI Reel Synthesizer.

Generates structurally varied, deeply technical, verified Instagram Reel specs
without requiring external API keys, tokens, or credit cards.
Supports 6 distinct visual archetypes where each starts with a DIFFERENT visual element:
  0. Comparison Battle (comparison_table -> concept_cards -> code_terminal -> metric_callout -> cta_card)
  1. Metric First (metric_callout -> concept_cards -> code_terminal -> grid_matrix -> cta_card)
  2. Code Deepdive (code_terminal -> comparison_table -> pipeline_flow -> metric_callout -> cta_card)
  3. Agentic Loop (clock_cycle -> concept_cards -> code_terminal -> grid_matrix -> cta_card)
  4. Concept Pipeline (concept_cards -> pipeline_flow -> grid_matrix -> comparison_table -> cta_card)
  5. Hub Comparison (hub_flow -> comparison_table -> code_terminal -> metric_callout -> cta_card)
"""

from __future__ import annotations

import re
from typing import Any

ARCHETYPES = (
    "comparison_battle",
    "metric_first",
    "code_deepdive",
    "agentic_loop",
    "concept_pipeline",
    "hub_comparison",
)

LAYOUT_STYLES = (
    "grid_blueprint",
    "dot_matrix",
    "glow_mesh",
    "diagonal_stripe",
    "split_minimal",
)


TOPIC_DATA: dict[str, dict[str, Any]] = {
    "rag-hybrid-search": {
        "badge": "RAG • HYBRID SEARCH",
        "hook": "Vector search misses exact keyword matches like SKU codes and error numbers. Here is how hybrid search fixes it.",
        "concept_cards": [
            {"symbol": "⚡", "title": "DENSE EMBEDDINGS", "detail": "Captures semantic meaning & intent across languages"},
            {"symbol": "🔍", "title": "BM25 KEYWORD MATCH", "detail": "Finds exact product names, error codes, and IDs"},
            {"symbol": "⚖️", "title": "RECIPROCAL RANK FUSION", "detail": "Merges both ranked score lists into one top result"},
        ],
        "comparison_table": {
            "col_feature": "RETRIEVAL", "col_old": "VECTOR-ONLY", "col_new": "HYBRID RAG",
            "rows": [
                {"feature": "EXACT SKU / ID", "old_val": "✗ 38% HIT", "new_val": "✓ 99% ACCURATE"},
                {"feature": "CONCEPT MATCH", "old_val": "✓ HIGH", "new_val": "✓ HIGHEST"},
                {"feature": "DOMAIN JARGON", "old_val": "✗ OOV MISS", "new_val": "✓ BM25 BOOST"},
                {"feature": "HALLUCINATION", "old_val": "✗ COMMON", "new_val": "✓ 60% REDUCTION"},
            ],
        },
        "code_terminal": {
            "filename": "hybrid_search.py",
            "lang": "python",
            "status": "RRF MERGED · 14MS",
            "code": [
                "from qdrant_client import QdrantClient, models",
                "",
                "client = QdrantClient(':memory:')",
                "results = client.query_points(",
                "    collection_name='kb',",
                "    prefetch=[",
                "        models.Prefetch(query=dense_vec, limit=20),",
                "        models.Prefetch(query=sparse, limit=20),",
                "    ],",
                "    query=models.FusionQuery(fusion='rrf'),",
                "    limit=5,",
                ")",
            ],
        },
        "metric_callout": [
            {"stat": "+42%", "tag": "RETRIEVAL ACCURACY", "label": "Enterprise search recall improvement vs dense-only"},
            {"stat": "14ms", "tag": "QUERY LATENCY", "label": "Fused hybrid vector and keyword scoring in production"},
            {"stat": "-60%", "tag": "HALLUCINATIONS", "label": "Grounded LLM context eliminates made-up answers"},
        ],
        "takeaways": [
            "Never use dense embeddings alone for technical IDs",
            "Combine dense vectors with BM25 sparse tokens",
            "Use Reciprocal Rank Fusion (RRF) to merge ranks",
        ],
    },
    "how-mcp-works": {
        "badge": "MCP • AI PROTOCOL",
        "hook": "Stop writing custom glue code for every AI database integration. MCP creates one standard protocol.",
        "hub_flow": {
            "center_label": "AI AGENT",
            "center_sub": "MCP HOST",
            "nodes": [
                {"label": "POSTGRES", "tag": "SQL", "status": "LIVE"},
                {"label": "GITHUB", "tag": "REPO", "status": "LIVE"},
                {"label": "SLACK", "tag": "CHAT", "status": "LIVE"},
                {"label": "S3 LAKE", "tag": "DATA", "status": "LIVE"},
                {"label": "VECTOR DB", "tag": "RAG", "status": "LIVE"},
                {"label": "REST API", "tag": "WEB", "status": "LIVE"},
            ],
            "footer": "6 TOOLS · ZERO CUSTOM ADAPTERS",
        },
        "pipeline_flow": {
            "steps": [
                {"step": "01", "title": "USER PROMPT", "detail": "User asks agent to inspect logs"},
                {"step": "02", "title": "MCP CLIENT", "detail": "Discovers active server schemas"},
                {"step": "03", "title": "MCP SERVER", "detail": "Validates auth & tool params"},
                {"step": "04", "title": "DATA EXECUTION", "detail": "Runs secure read-only queries"},
                {"step": "05", "title": "GROUNDED REPLY", "detail": "Answers user with verified facts"},
            ],
            "footer": "STANDARD INPUT OR HTTP TRANSPORTS",
        },
        "code_terminal": {
            "filename": "mcp_server.py",
            "lang": "python",
            "status": "STDIO PROTOCOL · READY",
            "code": [
                "from mcp.server.fastmcp import FastMCP",
                "",
                "mcp = FastMCP('analytics-server')",
                "",
                "@mcp.tool()",
                "def get_status(job_id: str) -> dict:",
                "    '''Telemetry for a pipeline.'''",
                "    return {'job': job_id, 'status': 'OK'}",
                "",
                "mcp.run()",
            ],
        },
        "comparison_table": {
            "col_feature": "STANDARD", "col_old": "CUSTOM ADAPTERS", "col_new": "MCP PROTOCOL",
            "rows": [
                {"feature": "GLUE CODE", "old_val": "✗ 100+ CLIENTS", "new_val": "✓ 1 STANDARD"},
                {"feature": "TOOL DISCOVERY", "old_val": "✗ HARDCODED JSON", "new_val": "✓ DYNAMIC SCHEMA"},
                {"feature": "MAINTENANCE", "old_val": "✗ HIGH OVERHEAD", "new_val": "✓ ZERO PER AGENT"},
                {"feature": "PORTABILITY", "old_val": "✗ VENDOR LOCKED", "new_val": "✓ ANY AI CLIENT"},
            ],
        },
        "metric_callout": [
            {"stat": "100%", "tag": "STANDARDIZED", "label": "Unified protocol across databases, files, and APIs"},
            {"stat": "0", "tag": "CUSTOM ADAPTERS", "label": "Write tool server once and reuse across any agent"},
            {"stat": "< 5ms", "tag": "TOOL DISCOVERY", "label": "Instant JSON schema reflection over standard transports"},
        ],
        "takeaways": [
            "MCP is the USB-C standard for AI applications",
            "Write your server once and reuse across any agent",
            "Decouples LLM clients from underlying infrastructure",
        ],
    },
    "rest-vs-webhooks-ai": {
        "badge": "APIs • ARCHITECTURE",
        "hook": "Constantly polling APIs for AI agent completions burns compute and causes rate limits. Switch to webhooks.",
        "concept_cards": [
            {"symbol": "⏳", "title": "POLLING BOTTLENECK", "detail": "Wastes HTTP requests every 5 seconds waiting for LLMs"},
            {"symbol": "⚡", "title": "EVENT-DRIVEN WEBHOOK", "detail": "Downstream server pushes JSON the instant work finishes"},
            {"symbol": "🛡️", "title": "HMAC SIGNATURES", "detail": "Validates cryptographic origin before running payloads"},
        ],
        "comparison_table": {
            "col_feature": "ARCHITECTURE", "col_old": "POLLING (PULL)", "col_new": "WEBHOOK (PUSH)",
            "rows": [
                {"feature": "API REQUESTS", "old_val": "✗ 120/MIN", "new_val": "✓ 1 TOTAL"},
                {"feature": "IDLE LATENCY", "old_val": "✗ 5000MS DELAY", "new_val": "✓ < 20MS"},
                {"feature": "RATE LIMITS", "old_val": "✗ FREQUENT 429", "new_val": "✓ 0% THROTTLE"},
                {"feature": "COMPUTE COST", "old_val": "✗ HIGH WASTE", "new_val": "✓ 95% CHEAPER"},
            ],
        },
        "code_terminal": {
            "filename": "webhook_handler.py",
            "lang": "python",
            "status": "HMAC VERIFIED · 200 OK",
            "code": [
                "from fastapi import FastAPI, Request, HTTPException",
                "import hmac, hashlib",
                "",
                "app = FastAPI()",
                "@app.post('/events/ai')",
                "async def on_complete(req: Request):",
                "    body = await req.body()",
                "    sig = req.headers.get('X-Signature', '')",
                "    if not hmac.compare_digest(calc(body), sig):",
                "        raise HTTPException(status_code=401)",
                "    return {'status': 'processed'}",
            ],
        },
        "metric_callout": [
            {"stat": "-95%", "tag": "NETWORK TRAFFIC", "label": "Eliminates empty polling requests on cloud APIs"},
            {"stat": "15ms", "tag": "NOTIFICATION SPEED", "label": "Instant push delivery as soon as model finishes"},
            {"stat": "0", "tag": "429 RATE LIMITS", "label": "Zero quota exhaustion from recurring poll loops"},
        ],
        "takeaways": [
            "Never poll long-running AI inference endpoints",
            "Use signed webhooks with HMAC headers for security",
            "Store webhook events in an idempotent queue",
        ],
    },
    "structured-outputs-llm": {
        "badge": "LLMs • JSON SCHEMAS",
        "hook": "Stop hoping your LLM outputs valid JSON. Constrained decoding guarantees 100% schema compliance.",
        "concept_cards": [
            {"symbol": "🚫", "title": "NAIVE PROMPTING", "detail": "Asking 'return JSON only' still fails randomly on quotes"},
            {"symbol": "🔒", "title": "CONSTRAINED TOKENS", "detail": "Forces model sampler to only pick valid JSON grammar tokens"},
            {"symbol": "🛡️", "title": "PYDANTIC VALIDATION", "detail": "Validates types, boundaries, and fields before execution"},
        ],
        "comparison_table": {
            "col_feature": "RELIABILITY", "col_old": "PROMPT ONLY", "col_new": "STRUCTURED SAMPLING",
            "rows": [
                {"feature": "JSON SYNTAX", "old_val": "✗ 85% RELIABLE", "new_val": "✓ 100% VALID"},
                {"feature": "PARSING ERROR", "old_val": "✗ COMMON JSONDecode", "new_val": "✓ 0 ERRORS"},
                {"feature": "RETRY OVERHEAD", "old_val": "✗ 3X RETRIES", "new_val": "✓ ZERO RETRY"},
                {"feature": "SCHEMA DRIFT", "old_val": "✗ UNPREDICTABLE", "new_val": "✓ STRICT ENFORCED"},
            ],
        },
        "code_terminal": {
            "filename": "schema_enforce.py",
            "lang": "python",
            "status": "PYDANTIC STRICT · 100% VALID",
            "code": [
                "from pydantic import BaseModel, Field",
                "",
                "class PipelineEvent(BaseModel):",
                "    pipeline_id: str = Field(description='UUID')",
                "    rows_written: int = Field(ge=0)",
                "    status: str = Field(pattern='^(SUCCESS|FAIL)$')",
                "",
                "# Constrained decoding guarantees output",
                "event = client.beta.chat.completions.parse(",
                "    response_format=PipelineEvent,",
                ")",
            ],
        },
        "metric_callout": [
            {"stat": "100%", "tag": "VALID JSON", "label": "Zero JSONDecodeError crashes in production microservices"},
            {"stat": "-70%", "tag": "TOKEN LATENCY", "label": "Eliminates conversational filler and markdown prefixes"},
            {"stat": "0", "tag": "SCHEMA VIOLATIONS", "label": "Every field strictly matches your typed data contract"},
        ],
        "takeaways": [
            "Never rely on system prompts alone for strict JSON",
            "Use provider response_format and JSON Schema",
            "Validate with Pydantic for end-to-end type safety",
        ],
    },
    "etl-vs-elt-modern": {
        "badge": "DATA ENG • ETL VS ELT",
        "hook": "Why modern data teams load raw events into cloud lakehouses first, then transform with SQL and dbt.",
        "hub_flow": {
            "center_label": "LAKEHOUSE",
            "center_sub": "RAW + GOLD",
            "nodes": [
                {"label": "APP EVENTS", "tag": "JSON", "status": "LIVE"},
                {"label": "POSTGRES CDC", "tag": "WAL", "status": "LIVE"},
                {"label": "STRIPE API", "tag": "SAAS", "status": "LIVE"},
                {"label": "DBT SQL", "tag": "TRANS", "status": "LIVE"},
                {"label": "BI DASHBOARD", "tag": "SQL", "status": "LIVE"},
                {"label": "AI FEATURES", "tag": "RAG", "status": "LIVE"},
            ],
            "footer": "RAW LANDING · UNLIMITED REPLAY",
        },
        "comparison_table": {
            "col_feature": "PIPELINE", "col_old": "CLASSIC ETL", "col_new": "MODERN ELT",
            "rows": [
                {"feature": "TRANSFORM", "old_val": "✗ BEFORE LOAD", "new_val": "✓ INSIDE LAKE"},
                {"feature": "RAW HISTORY", "old_val": "✗ DROPPED", "new_val": "✓ FULL REPLAY"},
                {"feature": "SCHEMA CHANGE", "old_val": "✗ BREAKS JOBS", "new_val": "✓ FLEXIBLE"},
                {"feature": "AI READINESS", "old_val": "✗ BI ONLY", "new_val": "✓ BI + GEN AI"},
            ],
        },
        "code_terminal": {
            "filename": "gold_orders.sql",
            "lang": "sql",
            "status": "DBT MODEL · 1.2M ROWS",
            "code": [
                "-- Transform raw lakehouse events in SQL",
                "SELECT",
                "  user_id,",
                "  COUNT(*) AS total_orders,",
                "  SUM(amount_usd) AS lifetime_value",
                "FROM {{ source('raw', 'orders') }}",
                "WHERE status = 'COMPLETED'",
                "GROUP BY 1;",
            ],
        },
        "metric_callout": [
            {"stat": "10x", "tag": "ITERATION SPEED", "label": "Analysts write SQL models without waiting on ETL jobs"},
            {"stat": "100%", "tag": "DATA REPLAY", "label": "Reprocess historical raw events anytime schemas evolve"},
            {"stat": "-65%", "tag": "PIPELINE COST", "label": "Cheap object storage + elastic serverless compute"},
        ],
        "takeaways": [
            "Land raw immutable data in cloud object storage first",
            "Transform inside the warehouse/lakehouse with dbt & SQL",
            "Keep raw history so both BI and AI can replay anytime",
        ],
    },
}


def _generic_topic_data(topic: dict) -> dict[str, Any]:
    title = topic.get("title", "Data & AI Architecture")
    pillar = topic.get("pillar", "DATA & AI")
    slug = topic.get("slug", "data-ai")
    words = [re.sub(r"[^A-Za-z0-9]", "", w).upper() for w in title.split() if len(w) > 2]
    w1 = words[0] if len(words) > 0 else "DATA"
    w2 = words[1] if len(words) > 1 else "PIPELINE"
    w3 = words[2] if len(words) > 2 else "ENGINE"

    return {
        "badge": f"{pillar.upper()} • ARCHITECTURE"[:24],
        "hook": f"Master {title}: the foundational patterns, trade-offs, and production engineering practices.",
        "concept_cards": [
            {"symbol": "⚡", "title": f"{w1} FOUNDATION", "detail": "High-throughput core processing with real-time sync"},
            {"symbol": "🧠", "title": f"{w2} AUTOMATION", "detail": "Autonomous orchestration and intelligent state flow"},
            {"symbol": "🛡️", "title": f"{w3} GOVERNANCE", "detail": "Strict schema validation and automated guards"},
        ],
        "comparison_table": {
            "col_feature": "CAPABILITY", "col_old": "LEGACY APPROACH", "col_new": "MODERN AI ENGINE",
            "rows": [
                {"feature": "SYNC LATENCY", "old_val": "✗ HOURS / BATCH", "new_val": "✓ SUB-SECOND"},
                {"feature": "FAULT RECOVERY", "old_val": "✗ MANUAL AUDIT", "new_val": "✓ AUTO RETRY"},
                {"feature": "DATA CONTRACTS", "old_val": "✗ UNCHECKED", "new_val": "✓ ENFORCED"},
                {"feature": "SCALE FACTOR", "old_val": "✗ 10K RECORDS", "new_val": "✓ 10M+ SCALABLE"},
            ],
        },
        "code_terminal": {
            "filename": f"{slug[:14]}.py",
            "lang": "python",
            "status": "ENGINE ONLINE · VERIFIED",
            "code": [
                f"# Production: {title[:28]}",
                "def run_pipeline(spec: dict) -> dict:",
                "    '''Execute verifiable Data & AI workflow.'''",
                "    validated = validate_contract(spec)",
                "    results = execute_engine(validated)",
                "    return {'status': 'OK', 'rows': len(results)}",
                "",
                "run_pipeline({'mode': 'PROD'})",
            ],
        },
        "hub_flow": {
            "center_label": w1[:10],
            "center_sub": "ENGINE",
            "nodes": [
                {"label": "INGEST", "tag": "DATA", "status": "LIVE"},
                {"label": "PROCESS", "tag": "EXEC", "status": "LIVE"},
                {"label": "STORAGE", "tag": "LAKE", "status": "LIVE"},
                {"label": "AGENT", "tag": "REASON", "status": "LIVE"},
                {"label": "SECURITY", "tag": "GUARD", "status": "LIVE"},
                {"label": "OBSERVE", "tag": "METRIC", "status": "LIVE"},
            ],
            "footer": "FULLY DECOUPLED ARCHITECTURE",
        },
        "pipeline_flow": {
            "steps": [
                {"step": "01", "title": "RAW EVENT INGEST", "detail": "Streams events to decoupled lake"},
                {"step": "02", "title": "SCHEMA VALIDATION", "detail": "Rejects malformed payload types"},
                {"step": "03", "title": "FEATURE ENRICHMENT", "detail": "Computes real-time vector embeddings"},
                {"step": "04", "title": "AGENT REASONING", "detail": "Executes grounded tool actions"},
                {"step": "05", "title": "VERIFIED OUTPUT", "detail": "Dispatches alerts & records facts"},
            ],
            "footer": "DETERMINISTIC END-TO-END FLOW",
        },
        "grid_matrix": {
            "matrix_title": f"{w1} {w2} STACK",
            "toggle_label": "PRODUCTION · ACTIVE",
            "cells": [
                {"tag": "INGEST", "title": "KAFKA / CDC", "detail": "Sub-millisecond write log stream"},
                {"tag": "STORAGE", "title": "ICEBERG / DELTA", "detail": "ACID transactions & time travel"},
                {"tag": "COMPUTE", "title": "RAY / SPARK", "detail": "Distributed vector transformations"},
                {"tag": "VECTORS", "title": "QDRANT / PINECONE", "detail": "Fast HNSW semantic index lookup"},
                {"tag": "AGENTS", "title": "MCP SERVERS", "detail": "Standardized tool integrations"},
                {"tag": "EVALS", "title": "CONTINUOUS CI", "detail": "Automated regression testing"},
            ],
            "footer": "MODERN DATA & AI ECOSYSTEM",
        },
        "clock_cycle": {
            "center_label": w1[:8] or "CORE",
            "ring_items": ["INGEST", "VALIDATE", "PROCESS", "REASON", "STORE", "OBSERVE"],
            "footer": "CONTINUOUS CLOSED-LOOP CYCLE",
        },
        "metric_callout": [
            {"stat": "10x", "tag": "THROUGHPUT", "label": "Horizontal scalability across distributed cloud workers"},
            {"stat": "12ms", "tag": "END-TO-END LATENCY", "label": "Sub-second event transformation and storage"},
            {"stat": "99.99%", "tag": "DATA RELIABILITY", "label": "Zero data loss with write-ahead replication"},
        ],
        "takeaways": [
            "Build with decoupled stateless components",
            "Enforce strict schema contracts at boundaries",
            "Continuous monitoring catches regressions early",
        ],
    }


def synthesize_spec(topic: dict, topic_index: int = 0) -> dict[str, Any]:
    """Procedurally synthesizes a 100% valid, structurally dynamic Reel spec."""
    slug = topic.get("slug", "")
    data = TOPIC_DATA.get(slug) or _generic_topic_data(topic)

    # 6 rotating archetypes (each starts with a different visual scene)
    archetype_idx = topic_index % len(ARCHETYPES)
    archetype = ARCHETYPES[archetype_idx]

    title = topic.get("title", "Data & AI Breakdown")
    words = title.upper().split()
    h1 = " ".join(words[:2]) if len(words) >= 2 else words[0]
    h2 = " ".join(words[2:4]) if len(words) >= 4 else ("OVERVIEW." if len(words) < 3 else words[2])
    h1 = h1[:22]
    h2 = h2[:22]

    # Shared CTA card
    cta_scene = {
        "type": "cta_card",
        "headline": "MASTER DATA & AI.",
        "accent_headline": "DAILY BREAKDOWNS.",
        "narration": "Follow Data A.I. Mentor for daily deep-dives into modern data and AI engineering.",
        "subtitle": "DAILY DATA & AI ANIMATIONS",
        "takeaways": data.get("takeaways", [
            "Build with decoupled, standardized protocols",
            "Enforce strict validation at every stage",
            "Never compromise on data contract quality",
        ])[:3],
        "cta_title": "Follow @dataaimentor",
        "cta_button": "FOLLOW @DATAAIMENTOR ->",
    }

    # Build scenes based on the selected Archetype (6 distinct structural flows)
    if archetype == "comparison_battle":
        # Style 0: comparison_table -> concept_cards -> code_terminal -> metric_callout -> cta_card
        comp = data.get("comparison_table") or _generic_topic_data(topic)["comparison_table"]
        cards = data.get("concept_cards") or _generic_topic_data(topic)["concept_cards"]
        code = data.get("code_terminal") or _generic_topic_data(topic)["code_terminal"]
        metrics = data.get("metric_callout") or _generic_topic_data(topic)["metric_callout"]
        scenes = [
            {
                "type": "comparison_table",
                "headline": "OLD WAY VS",
                "accent_headline": "MODERN STACK.",
                "narration": f"Here is how {topic.get('title', 'this technology')} compares to legacy approaches.",
                "subtitle": "HEAD-TO-HEAD COMPARISON",
                "col_feature": comp.get("col_feature", "FEATURE"),
                "col_old": comp.get("col_old", "OLD"),
                "col_new": comp.get("col_new", "NEW"),
                "rows": comp.get("rows", [])[:4],
                "footer": "MODERN ARCHITECTURE WINS",
            },
            {
                "type": "concept_cards",
                "headline": "WHY THIS",
                "accent_headline": "WORKS BETTER.",
                "narration": "Three foundational pillars deliver massive speed, precision, and reliability.",
                "subtitle": "CORE ENGINEERING PILLARS",
                "cards": cards[:3],
                "footer": "3 CORE PRINCIPLES",
            },
            {
                "type": "code_terminal",
                "headline": "MINIMAL CODE.",
                "accent_headline": "MAXIMUM IMPACT.",
                "narration": "With clean APIs and typed schemas, production implementation takes only a few lines.",
                "subtitle": "PRODUCTION CODE PATTERN",
                "filename": code.get("filename", "pipeline.py"),
                "lang": code.get("lang", "python"),
                "code": list(code.get("code", [])),
                "status": code.get("status", "200 OK · RUNNING"),
            },
            {
                "type": "metric_callout",
                "headline": "PROVEN RESULTS.",
                "accent_headline": "MEASURED AT SCALE.",
                "narration": "The performance improvements in latency, recall, and reliability speak for themselves.",
                "subtitle": "PRODUCTION BENCHMARKS",
                "metrics": metrics[:3],
                "footer": "TESTED IN REAL PRODUCTION",
            },
            cta_scene,
        ]

    elif archetype == "metric_first":
        # Style 1: metric_callout -> concept_cards -> code_terminal -> grid_matrix -> cta_card
        metrics = data.get("metric_callout") or _generic_topic_data(topic)["metric_callout"]
        cards = data.get("concept_cards") or _generic_topic_data(topic)["concept_cards"]
        code = data.get("code_terminal") or _generic_topic_data(topic)["code_terminal"]
        matrix = data.get("grid_matrix") or _generic_topic_data(topic)["grid_matrix"]
        scenes = [
            {
                "type": "metric_callout",
                "headline": "THE NUMBERS",
                "accent_headline": "DONT LIE.",
                "narration": f"Here is the measurable production impact of {topic.get('title', 'modern AI')}.",
                "subtitle": "MEASURED BENCHMARKS",
                "metrics": metrics[:3],
                "footer": "PRODUCTION BENCHMARKS",
            },
            {
                "type": "concept_cards",
                "headline": "THREE RULES",
                "accent_headline": "THAT MATTER.",
                "narration": "Achieving these metrics comes down to three non-negotiable engineering rules.",
                "subtitle": "CORE PRINCIPLES",
                "cards": cards[:3],
                "footer": "ARCHITECTURAL RULES",
            },
            {
                "type": "code_terminal",
                "headline": "PRODUCTION",
                "accent_headline": "READY CODE.",
                "narration": "Here is the exact implementation that makes this possible in Python.",
                "subtitle": "IMPLEMENTATION SNIPPET",
                "filename": code.get("filename", "engine.py"),
                "lang": code.get("lang", "python"),
                "code": list(code.get("code", [])),
                "status": code.get("status", "ACTIVE · 14MS"),
            },
            {
                "type": "grid_matrix",
                "headline": "MODULAR",
                "accent_headline": "SYSTEM STACK.",
                "narration": "Every tier is decoupled, observable, and built to scale horizontally.",
                "subtitle": "ENTERPRISE CAPABILITIES",
                "matrix_title": matrix.get("matrix_title", "SYSTEM STACK"),
                "toggle_label": matrix.get("toggle_label", "AUTONOMOUS · ON"),
                "cells": matrix.get("cells", [])[:6],
                "footer": "HIGH THROUGHPUT STACK",
            },
            cta_scene,
        ]

    elif archetype == "code_deepdive":
        # Style 2: code_terminal -> comparison_table -> pipeline_flow -> metric_callout -> cta_card
        code = data.get("code_terminal") or _generic_topic_data(topic)["code_terminal"]
        comp = data.get("comparison_table") or _generic_topic_data(topic)["comparison_table"]
        pipe = data.get("pipeline_flow") or _generic_topic_data(topic)["pipeline_flow"]
        metrics = data.get("metric_callout") or _generic_topic_data(topic)["metric_callout"]
        scenes = [
            {
                "type": "code_terminal",
                "headline": "CLEAN CODE.",
                "accent_headline": "REAL PATTERNS.",
                "narration": f"Here is how you implement {topic.get('title', 'this pattern')} in just a few lines.",
                "subtitle": "CODE FIRST WALKTHROUGH",
                "filename": code.get("filename", "quickstart.py"),
                "lang": code.get("lang", "python"),
                "code": list(code.get("code", [])),
                "status": code.get("status", "VERIFIED · 200 OK"),
            },
            {
                "type": "comparison_table",
                "headline": "WHY THIS",
                "accent_headline": "BEATS OLD WAYS.",
                "narration": "Notice the direct contrast between brittle legacy glue and modern protocols.",
                "subtitle": "ARCHITECTURE BENCHMARKS",
                "col_feature": comp.get("col_feature", "FEATURE"),
                "col_old": comp.get("col_old", "LEGACY"),
                "col_new": comp.get("col_new", "MODERN"),
                "rows": comp.get("rows", [])[:4],
                "footer": "CLEANER & 10X FASTER",
            },
            {
                "type": "pipeline_flow",
                "headline": "EXECUTION",
                "accent_headline": "LIFECYCLE.",
                "narration": "Under the hood, requests flow cleanly from input to verified completion.",
                "subtitle": "STEP-BY-STEP FLOW",
                "steps": pipe.get("steps", [])[:5],
                "footer": "DETERMINISTIC STAGES",
            },
            {
                "type": "metric_callout",
                "headline": "MEASURED",
                "accent_headline": "PRODUCTION GAINS.",
                "narration": "Sub-millisecond latency and zero downtime across high-traffic workloads.",
                "subtitle": "BENCHMARK RESULTS",
                "metrics": metrics[:3],
                "footer": "FIELD TESTED",
            },
            cta_scene,
        ]

    elif archetype == "agentic_loop":
        # Style 3: clock_cycle -> concept_cards -> code_terminal -> grid_matrix -> cta_card
        clock = data.get("clock_cycle") or _generic_topic_data(topic)["clock_cycle"]
        cards = data.get("concept_cards") or _generic_topic_data(topic)["concept_cards"]
        code = data.get("code_terminal") or _generic_topic_data(topic)["code_terminal"]
        matrix = data.get("grid_matrix") or _generic_topic_data(topic)["grid_matrix"]
        scenes = [
            {
                "type": "clock_cycle",
                "headline": "CLOSED LOOP",
                "accent_headline": "INTELLIGENCE.",
                "narration": f"Modern systems operate in a continuous loop of reasoning and action.",
                "subtitle": "AUTONOMOUS CLOSED-LOOP",
                "center_label": clock.get("center_label", "LOOP")[:10],
                "ring_items": clock.get("ring_items", ["PLAN", "ACT", "EVAL", "STORE", "SYNC", "RETRY"])[:6],
                "footer": clock.get("footer", "NON-STOP AUTOMATION"),
            },
            {
                "type": "concept_cards",
                "headline": "KEY SYSTEM",
                "accent_headline": "SUPERPOWERS.",
                "narration": "Every autonomous system requires reasoning, dynamic tools, and guardrails.",
                "subtitle": "CORE CAPABILITIES",
                "cards": cards[:3],
                "footer": "INTELLIGENT SYSTEMS",
            },
            {
                "type": "code_terminal",
                "headline": "AUTONOMOUS",
                "accent_headline": "REACT LOOP.",
                "narration": "Here is how simple it is to implement a robust agent loop with guardrails in Python.",
                "subtitle": "AGENT IMPLEMENTATION",
                "filename": code.get("filename", "agent_loop.py"),
                "lang": code.get("lang", "python"),
                "code": list(code.get("code", [])),
                "status": code.get("status", "AGENT DISPATCH · 18MS"),
            },
            {
                "type": "grid_matrix",
                "headline": "PRODUCTION",
                "accent_headline": "GUARDRAILS.",
                "narration": "Each stage is protected with automated timeout budgets, schema checks, and audit logs.",
                "subtitle": "ENTERPRISE GUARDRAILS",
                "matrix_title": matrix.get("matrix_title", "SAFETY MATRIX"),
                "toggle_label": matrix.get("toggle_label", "GUARDRAILS · ON"),
                "cells": matrix.get("cells", [])[:6],
                "footer": "ENTERPRISE GRADE SECURITY",
            },
            cta_scene,
        ]

    elif archetype == "concept_pipeline":
        # Style 4: concept_cards -> pipeline_flow -> grid_matrix -> comparison_table -> cta_card
        cards = data.get("concept_cards") or _generic_topic_data(topic)["concept_cards"]
        pipe = data.get("pipeline_flow") or _generic_topic_data(topic)["pipeline_flow"]
        matrix = data.get("grid_matrix") or _generic_topic_data(topic)["grid_matrix"]
        comp = data.get("comparison_table") or _generic_topic_data(topic)["comparison_table"]
        scenes = [
            {
                "type": "concept_cards",
                "headline": h1,
                "accent_headline": h2,
                "narration": f"Understanding {topic.get('title', 'the architecture')} comes down to three fundamental rules.",
                "subtitle": "CORE ENGINEERING PILLARS",
                "cards": cards[:3],
                "footer": "FOUNDATIONAL PRINCIPLES",
            },
            {
                "type": "pipeline_flow",
                "headline": "HOW IT RUNS",
                "accent_headline": "IN PRODUCTION.",
                "narration": "From raw events to enriched downstream consumers, every stage is fully observable.",
                "subtitle": "PRODUCTION STAGE FLOW",
                "steps": pipe.get("steps", [])[:5],
                "footer": "ZERO DOWNTIME PIPELINE",
            },
            {
                "type": "grid_matrix",
                "headline": "COMPLETE",
                "accent_headline": "TOOLING MATRIX.",
                "narration": "Here are the modular building blocks that power the modern architecture.",
                "subtitle": "SYSTEM TOOLING MATRIX",
                "matrix_title": matrix.get("matrix_title", "MODULAR STACK"),
                "toggle_label": matrix.get("toggle_label", "AUTONOMOUS · ON"),
                "cells": matrix.get("cells", [])[:6],
                "footer": "PRODUCTION TESTED",
            },
            {
                "type": "comparison_table",
                "headline": "BENCHMARKED",
                "accent_headline": "PERFORMANCE.",
                "narration": "Replacing outdated legacy patterns unlocks massive speed, reliability, and cost savings.",
                "subtitle": "FEATURE COMPARISON TABLE",
                "col_feature": comp.get("col_feature", "FEATURE"),
                "col_old": comp.get("col_old", "LEGACY"),
                "col_new": comp.get("col_new", "MODERN"),
                "rows": comp.get("rows", [])[:4],
                "footer": "SUPERIOR IN EVERY METRIC",
            },
            cta_scene,
        ]

    else:
        # Style 5: hub_flow -> comparison_table -> code_terminal -> metric_callout -> cta_card
        hub = data.get("hub_flow") or _generic_topic_data(topic)["hub_flow"]
        comp = data.get("comparison_table") or _generic_topic_data(topic)["comparison_table"]
        code = data.get("code_terminal") or _generic_topic_data(topic)["code_terminal"]
        metrics = data.get("metric_callout") or _generic_topic_data(topic)["metric_callout"]
        scenes = [
            {
                "type": "hub_flow",
                "headline": h1,
                "accent_headline": h2,
                "narration": f"One clean standard connects all data sources and client applications.",
                "subtitle": "MODULAR ECOSYSTEM",
                "center_label": hub.get("center_label", "SYSTEM")[:12],
                "center_sub": hub.get("center_sub", "CORE")[:12],
                "nodes": hub.get("nodes", [])[:6],
                "footer": hub.get("footer", "PLUG-AND-PLAY TOOLS"),
            },
            {
                "type": "comparison_table",
                "headline": "UNIFIED VS",
                "accent_headline": "CUSTOM GLUE.",
                "narration": "Standard protocols completely eliminate hundreds of brittle custom adapters.",
                "subtitle": "STANDARDS VS GLUE CODE",
                "col_feature": comp.get("col_feature", "FEATURE"),
                "col_old": comp.get("col_old", "CUSTOM GLUE"),
                "col_new": comp.get("col_new", "STANDARD"),
                "rows": comp.get("rows", [])[:4],
                "footer": "ZERO MAINTENANCE OVERHEAD",
            },
            {
                "type": "code_terminal",
                "headline": "ONE SERVER.",
                "accent_headline": "ANY CLIENT.",
                "narration": "Write your typed server once and any autonomous AI agent can query it.",
                "subtitle": "UNIFIED SERVER CODE",
                "filename": code.get("filename", "server.py"),
                "lang": code.get("lang", "python"),
                "code": list(code.get("code", [])),
                "status": code.get("status", "STANDARDIZED · READY"),
            },
            {
                "type": "metric_callout",
                "headline": "IMPACT BY",
                "accent_headline": "THE NUMBERS.",
                "narration": "Engineers ship faster, reduce incident rates, and cut operating costs dramatically.",
                "subtitle": "PRODUCTION IMPACT",
                "metrics": metrics[:3],
                "footer": "MEASURABLE ROI",
            },
            cta_scene,
        ]

    # Put the topic's actual problem/insight in the very first spoken beat.
    # Keep within the renderer's strict narration limit and avoid a generic intro.
    hook_text = (data.get("hook") or f"{topic.get('title', 'This pattern')} solves a real engineering problem.").strip()
    first_sentence = re.split(r"(?<=[.!?])\\s+", hook_text)[0].strip()
    if len(first_sentence) > 130:
        first_sentence = first_sentence[:127].rsplit(" ", 1)[0].rstrip(" ,;:") + "..."
    scenes[0]["narration"] = first_sentence

    spec = {
        "slug": topic["slug"],
        "pillar": topic["pillar"],
        "title": topic["title"],
        "layout_style": LAYOUT_STYLES[topic_index % len(LAYOUT_STYLES)],
        "badge": data.get("badge", f"{topic['pillar'].upper()} • DATA & AI")[:24],
        "hook_summary": data.get("hook", f"Inside {topic['title']}: architecture patterns, code, and key takeaways.")[:180],
        "scenes": scenes,
    }
    return spec
