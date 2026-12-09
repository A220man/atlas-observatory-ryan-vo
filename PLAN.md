# Product development plan

Each round completes one feature or repair. Future items are planned, not implemented claims.

## Current round

quantized-memory-benchmark

## Roadmap

### simulative-swarm-planner — Swarm Topology Analyzer & Selective Simulative Planning Router

Status: done

Acceptance:
- Compute DAG critical-path execution horizon and tool-call density for multi-agent task workflows
- Route workflows between selective simulative forward planning (SR2AM shadow pass) and direct reactive dispatch with deterministic token-budget savings estimates
- Evaluate hierarchical, mesh, ring, and star swarm topologies for communication edge overhead, agent role allocation, and parallel efficiency
- Persist swarm plans and audit log entries in SQLite with filtering, pagination, detail inspection, JSON export, and reproducible benchmark evaluation across labeled workloads
- Render a React + TypeScript dashboard connected to the FastAPI backend for creating, filtering, inspecting, exporting, and benchmarking swarm plans

Implementation: `backend/app/main.py`, `backend/app/core/config.py`, `backend/app/core/database.py`, `backend/app/models/swarm.py`, `backend/app/services/planner_engine.py`, `backend/app/services/benchmark_service.py`, `backend/app/services/swarm_repository.py`, `backend/app/api/routes.py`, `frontend/src/api/client.ts`, `frontend/src/App.tsx`, `frontend/src/components/SwarmPlanForm.tsx`, `frontend/src/components/SwarmPlanDetail.tsx`, `frontend/src/components/BenchmarkPanel.tsx`

Tests: `backend/tests/test_planner_engine.py`, `backend/tests/test_api_workflows.py`, `frontend/src/App.test.tsx`

### witness-manifest-verifier — Release Artifact & Witness Manifest Integrity Verifier

Status: done

Acceptance:
- Inspect platform build manifests (macos, linux, windows) and verify SHA-256 artifact digests and Ed25519 witness stamps
- Explicitly distinguish verified_clean, drift_detected, and unverifiable_missing_build states when dist/ artifacts are absent instead of soft-passing with exit code 0

Implementation: `backend/app/services/witness_verifier.py`, `backend/app/api/routes.py`, `backend/app/models/witness.py`, `backend/tests/test_witness_verifier.py`, `frontend/src/components/WitnessVerifierPanel.tsx`, `frontend/src/App.tsx`, `frontend/src/api/client.ts`

Tests: `backend/tests/test_witness_verifier.py`, `backend/tests/test_api_workflows.py`

### goap-action-planner — Goal-Oriented Action Planning (GOAP) A* Search Engine

Status: done

Acceptance:
- Synthesize minimum-cost executable agent action sequences from world-state preconditions and effects using deterministic A* search
- Persist and visualize synthesized GOAP action trees and state transitions

Implementation: `backend/app/models/goap.py`, `backend/app/services/goap_planner.py`, `backend/app/services/goap_repository.py`, `backend/app/api/routes.py`, `backend/app/main.py`, `frontend/src/api/client.ts`, `frontend/src/components/GoapPlannerPanel.tsx`, `frontend/src/App.tsx`

Tests: `backend/tests/test_goap_planner.py`

### quantized-memory-benchmark — Quantized Vector Memory & Temporal Staleness Evaluator

Status: done

Acceptance:
- Compare float32, int8, and 1-bit RaBitQ vector quantization recall and memory footprint across agent memory namespaces
- Diagnose temporal staleness and interference aging across multi-session memory records

Implementation: `backend/app/services/quantized_memory_benchmark.py`, `backend/app/api/routes.py`, `backend/tests/test_quantized_memory_benchmark.py`

Tests: `backend/tests/test_quantized_memory_benchmark.py`

### oidc-keycloak-rbac — OIDC PKCE Authentication, Keycloak SAML Broker & Role-Based Access Control

Status: in_progress

Acceptance:
- Enforce OIDC Authorization Code + PKCE token verification with viewer, operator, and admin role guards on all API endpoints
- Provide Keycloak realm configuration for upstream SAML identity brokering and guarded local demo mode

Implementation: `backend/app/oauth2.py - OIDC PKCE token verification with role extraction (verify_token, get_current_viewer, get_current_operator, get_current_admin)`, `backend/app/api/routes.py - Role guards on all API endpoints: compare (operator), comparison/quantize (viewer), method-info (admin)`, `Dependencies enforced via FastAPI Depends() on each endpoint`

Tests: `backend/tests/test_oauth2.py - Unit tests for token verification and role dependencies (10/10 passing)`, `Add integration test verifying role enforcement on API endpoints via TestClient`

### advisory-llm-adapters — Opt-In Advisory LLM Critique Adapters

Status: planned

Acceptance:
- Support server-side LLM_API_KEY adapters for OpenAI-compatible, Anthropic Messages, and Gemini generateContent APIs
- Generate grounded advisory critiques of swarm plans without fabricating responses when credentials are absent

