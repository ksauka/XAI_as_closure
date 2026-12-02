"""Streamlit application for the CHI 2027 six-profile Study 2 experiment."""

from __future__ import annotations

import hashlib
import os
import re
import time
from functools import partial
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl, unquote, urlencode, urlparse, urlunparse
from uuid import uuid4

import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError

from .cases import POLICY_PATH, ROLE_PATH, CaseRepository
from .conditions import get_study2_condition
from .config import parse_test_ids, read_project_storage_config
from .decision_agent import Study2DecisionAgent
from .document_renderer import (
    citation_document_frame_html,
    cv_document_html,
    reference_document_html,
    render_reference_document,
)
from .document_renderer import (
    render_cv_document as show_cv_document,
)
from .background_save import check_connection_once, new_archive_id, sync_in_background
from .github_saver import save_to_github
from .logger import (
    DEFAULT_LOG_DIR,
    EventLogger,
    checkpoint_meta,
    load_state,
    restored_logger,
)
from .recommendation_component import render_recommendation_passage
from .study2 import EVIDENCE_MAX_CHARACTERS, EVIDENCE_PROMPT, STATE_SCHEMA_VERSION, Study2Session, Study2WorkflowError
from .study2_delivery import (
    HIGH_ANTHROPOMORPHISM,
    LOW_ANTHROPOMORPHISM,
)
from .study2_guide import (
    condition_display_name,
    render_guide_navigation,
    render_study2_guide,
)
from .theme import apply_anthrokit_theme, show_study_banner


def _local_preview() -> bool:
    """Explicit server-side preview; URL parameters cannot enable it."""
    return os.getenv("STUDY2_LOCAL_PREVIEW") == "1"


def _secret(name: str, default: str = "") -> str:
    if _local_preview():
        if name == "STUDY2_DATA_ROOT":
            return os.environ["STUDY2_PREVIEW_DATA_ROOT"]
        return default
    try:
        value = st.secrets.get(name)
    except StreamlitSecretNotFoundError:
        value = None
    local_config = st.session_state.get("_project_storage_config", {})
    local_value = local_config.get(name) if isinstance(local_config, dict) else None
    return str(value or os.getenv(name) or local_value or default)


def _query(name: str) -> str:
    value = st.query_params.get(name, "")
    if isinstance(value, list):
        return str(value[0]) if value else ""
    return str(value)


def _demo_mode() -> bool:
    return (
        _query("guide").strip().lower() in {"1", "true", "yes"}
        and _query("view").strip().lower() == "demo"
    )


def _active_session() -> Study2Session:
    key = "_study2_demo_session" if _demo_mode() else "_study2_session"
    return st.session_state[key]


def _active_agent() -> Study2DecisionAgent:
    key = "_study2_demo_agent" if _demo_mode() else "_study2_agent"
    return st.session_state[key]


def _elapsed() -> float:
    started = st.session_state.get("_study2_started", time.perf_counter())
    return round(time.perf_counter() - started, 3)


def _read_qualtrics_params() -> None:
    """Retain the working HAI Prolific/Qualtrics URL integration."""
    pid = _query("PROLIFIC_PID") or _query("pid")
    if "prolific_pid" not in st.session_state and pid:
        st.session_state["prolific_pid"] = pid
    if "study_cond" not in st.session_state and _query("cond"):
        st.session_state["study_cond"] = _query("cond")
    if "return_raw" not in st.session_state and _query("return"):
        st.session_state["return_raw"] = _query("return")


def _prolific_gate() -> None:
    """Use the original HAI manual fallback when no Prolific ID is supplied."""
    if _local_preview():
        st.session_state["prolific_pid"] = os.environ["STUDY2_PREVIEW_ID"]
        return
    if st.session_state.get("prolific_pid"):
        return
    st.header("Welcome to the study task")
    st.write(
        "Enter your Prolific ID to link this task to your survey responses. "
        "The ID is normally filled automatically by the study link."
    )
    prolific_id = st.text_input(
        "Prolific ID",
        placeholder="e.g., 5f8e3c2a1b9d4e6f7a8b9c0d",
        max_chars=128,
    )
    if st.button("Begin study task", type="primary"):
        if prolific_id.strip():
            st.session_state["prolific_pid"] = prolific_id.strip()
            st.rerun()
        st.error("Please enter your Prolific ID before continuing.")
    st.stop()


def _check_private_storage() -> None:
    """Require storage settings; reachability is only logged, never awaited."""
    production_launch = not _local_preview() and bool(
        _query("PROLIFIC_PID") or _query("pid")
    )
    if _local_preview():
        st.caption("Local preview · synthetic sessions · remote saving disabled")
        return
    if not production_launch and "_project_storage_config" not in st.session_state:
        st.session_state["_project_storage_config"] = read_project_storage_config()
    repo = _secret("GITHUB_REPO") or _secret("GITHUB_DATA_REPO")
    token = _secret("GITHUB_TOKEN") or _secret("GITHUB_DATA_TOKEN")
    if not repo or not token:
        message = (
            "Private study-data storage is not configured. Please notify the "
            "researcher before continuing."
        )
        if production_launch:
            st.error(message)
            st.stop()
        st.warning(f"Pilot mode: {message}")
        return
    check_connection_once(token, repo)


def _safe_qualtrics_return(raw_return: str) -> str | None:
    """Decode and allow-list a Qualtrics return URL from the existing flow."""
    if not raw_return:
        return None
    decoded = unquote(raw_return)
    if not decoded.startswith(("http://", "https://")):
        decoded = f"https://{decoded}"
    try:
        parsed = urlparse(decoded)
    except ValueError:
        return None
    host = (parsed.hostname or "").lower()
    if parsed.scheme != "https" or not (
        host == "qualtrics.com" or host.endswith(".qualtrics.com")
    ):
        return None
    return decoded


def _build_final_return(
    raw_return: str,
    prolific_pid: str,
    session_id: str,
    condition_id: str,
) -> str | None:
    """Build the original Qualtrics return with completion linkage fields."""
    safe_return = _safe_qualtrics_return(raw_return)
    if not safe_return:
        return None
    parsed = urlparse(safe_return)
    query = dict(parse_qsl(parsed.query, keep_blank_values=True))
    query["PROLIFIC_PID"] = prolific_pid
    query["session_id"] = session_id
    query["cond"] = condition_id
    query["done"] = "1"
    return urlunparse(parsed._replace(query=urlencode(query, doseq=True)))


def _log(
    event_type: str,
    *,
    reference: str | None = None,
    phase: str | None = None,
    component: str | None = None,
    payload: dict[str, Any] | None = None,
) -> None:
    if _demo_mode():
        return
    session = _active_session()
    logger: EventLogger = st.session_state["_study2_logger"]
    position = (
        session.state["profile_order"].index(reference) + 1 if reference else None
    )
    logger.log(
        event_type,
        trial_reference=reference,
        trial_position=position,
        phase=phase or session.phase,
        component=component,
        elapsed_seconds=_elapsed(),
        payload=payload,
    )
    session.state["turn_id"] = logger.turn_id
    if not _local_preview():
        session.state["archive_pending"] = True
    logger.save_state(session.state)


def _sync_github() -> bool:
    """Back up the HAI session log off the participant interaction thread."""
    if _demo_mode() or _local_preview():
        return True
    repo = _secret("GITHUB_REPO") or _secret("GITHUB_DATA_REPO")
    token = _secret("GITHUB_TOKEN") or _secret("GITHUB_DATA_TOKEN")
    session = _active_session()
    logger: EventLogger = st.session_state["_study2_logger"]

    # Kept in the local state so the server-side uploader rebuilds the same payload.
    session.state["qualtrics_returned"] = bool(st.session_state.get("return_raw"))

    def prepare():
        logger.session_meta = checkpoint_meta(session.state)
        return partial(save_to_github, repo, *logger.github_save_request(), token)

    saved = bool(repo and token) and sync_in_background(
        st.session_state, "_study2", logger.turn_id, prepare
    )
    session.state["archive_pending"] = not saved
    logger.save_state(session.state)
    return saved


def _initialize(locked_condition_id: str) -> None:
    if "_study2_session" in st.session_state:
        return
    condition = get_study2_condition(locked_condition_id)
    query_condition = str(st.session_state.get("study_cond", ""))
    if query_condition and query_condition != locked_condition_id:
        raise Study2WorkflowError(
            "The Qualtrics condition does not match this condition-locked application."
        )
    participant_id = str(st.session_state["prolific_pid"])
    production_launch = not _local_preview() and bool(
        _query("PROLIFIC_PID") or _query("pid")
    )
    if production_launch and re.fullmatch(r"[0-9a-fA-F]{24}", participant_id) is None:
        raise Study2WorkflowError("The supplied Prolific ID is invalid.")
    data_root = _secret("STUDY2_DATA_ROOT")
    log_dir = Path(data_root) if data_root else DEFAULT_LOG_DIR
    cases = CaseRepository()
    identity = f"{participant_id.strip()}\0{cases.case_set_id}\0{STATE_SCHEMA_VERSION}"
    tester = participant_id.strip() in parse_test_ids(_secret("STUDY_TEST_IDS"))
    # Only researcher test IDs may carry an attempt; participants keep one session.
    attempt_id = _query("attempt") if tester else ""
    if attempt_id and re.fullmatch(r"[0-9a-f]{32}", attempt_id) is None:
        raise Study2WorkflowError("The attempt link is invalid.")

    def attempt_session_id(attempt: str) -> str:
        suffix = f"\0attempt\0{attempt}" if attempt else ""
        return hashlib.sha256(f"{identity}{suffix}".encode()).hexdigest()

    session_id = attempt_session_id(attempt_id)
    # Only the instant local lookup runs before the first screen. After a host
    # restart a returning participant starts a new session under a new archive_id,
    # so their earlier remote record is kept; analysis keeps the first completed one.
    stored_state = load_state(session_id, log_dir)
    if tester and not attempt_id and stored_state and (
        stored_state.get("phase") == "complete"
        or stored_state.get("condition_id") not in (None, locked_condition_id)
    ):
        # A researcher test ID starts a fresh attempt after finishing or when
        # switching condition; the URL keeps it so a refresh still resumes.
        attempt_id = uuid4().hex
        st.query_params["attempt"] = attempt_id
        session_id = attempt_session_id(attempt_id)
        stored_state = load_state(session_id, log_dir)
    if stored_state and stored_state.get("condition_id") not in (
        None,
        locked_condition_id,
    ):
        raise Study2WorkflowError(
            "This participant's saved session belongs to a different condition."
        )
    if stored_state:
        session = Study2Session.restore(stored_state, cases)
        logger = restored_logger(condition, stored_state, log_dir)
        event = "session_resumed"
    else:
        logger = EventLogger(
            condition, participant_id, session_id=session_id, log_dir=log_dir
        )
        session = Study2Session.create(
            session_id=session_id,
            participant_id=participant_id,
            prolific_pid=participant_id,
            condition=condition,
            seed=participant_id,
            cases=cases,
        )
        session.state["archive_id"] = new_archive_id()
        session.state["test_participant"] = tester
        event = "session_created"
    st.session_state["_study2_started"] = time.perf_counter()
    st.session_state["_study2_session"] = session
    st.session_state["_study2_logger"] = logger
    st.session_state["_study2_agent"] = Study2DecisionAgent(
        condition=condition, cases=cases
    )
    st.session_state["_study2_pilot"] = _local_preview() or not bool(
        _query("PROLIFIC_PID") or _query("pid")
    )
    _log(
        event,
        component="launch",
        payload={
            "prolific_id_from_url": not st.session_state["_study2_pilot"],
            "pilot_mode": st.session_state["_study2_pilot"],
            "condition_id": condition.condition_id,
            "case_set_id": cases.case_set_id,
        },
    )


def _initialize_demo(locked_condition_id: str) -> None:
    """Create an in-memory copy of the real condition without persistence."""
    existing = st.session_state.get("_study2_demo_session")
    if isinstance(existing, Study2Session):
        if existing.state.get("condition_id") == locked_condition_id:
            return
        del st.session_state["_study2_demo_session"]
        st.session_state.pop("_study2_demo_agent", None)
    condition = get_study2_condition(locked_condition_id)
    cases = CaseRepository()
    session = Study2Session.create(
        session_id=f"demo-{locked_condition_id}",
        participant_id="research-artifact",
        prolific_pid="research-artifact",
        condition=condition,
        seed=f"research-artifact:{locked_condition_id}",
        cases=cases,
    )
    session.state["demo_mode"] = True
    st.session_state["_study2_started"] = time.perf_counter()
    st.session_state["_study2_demo_session"] = session
    st.session_state["_study2_demo_agent"] = Study2DecisionAgent(
        condition=condition,
        cases=cases,
    )


def _reset_demo() -> None:
    """Discard only in-memory demo state and widget values."""
    transient_prefixes = (
        "_study2_demo_",
        "_study2_presented_",
        "unaided_confidence_",
        "aided_confidence_",
    )
    transient_keys = {
        "_study2_document",
        "_study2_document_focus",
        "_study2_document_highlight",
        "_study2_active_source",
        "_study2_document_opened_at",
        "_study2_document_visit",
        "_study2_citation_document",
        "_study2_started",
    }
    for key in list(st.session_state):
        if key in transient_keys or key.startswith(transient_prefixes):
            del st.session_state[key]


def _header(session: Study2Session) -> None:
    show_study_banner(st)
    if session.complete:
        st.progress(1.0, text="All six candidate trials complete")
        return
    if session.state.get("introduction_step") != "complete":
        st.progress(0.0, text="Study introduction")
        return
    position = int(session.state["trial_index"]) + 1
    st.progress((position - 1) / 6, text=f"Candidate {position} of 6")


def _close_reference_document(
    session: Study2Session,
    *,
    return_target: str,
    close_reason: str,
) -> None:
    """Close and time the full source document currently replacing the task."""
    view = st.session_state.get("_study2_document")
    if view not in {"role", "policy", "cv"}:
        return
    visit = st.session_state.get("_study2_document_visit") or {}
    returned_at = time.perf_counter()
    clicked_at = visit.get("clicked_at_monotonic")
    viewed_at = visit.get("viewed_at_monotonic")
    click_to_return_seconds = (
        round(returned_at - float(clicked_at), 3)
        if isinstance(clicked_at, (int, float))
        else None
    )
    dwell_seconds = (
        round(returned_at - float(viewed_at), 3)
        if isinstance(viewed_at, (int, float))
        else None
    )
    active_source = st.session_state.get("_study2_active_source") or {}
    reference = (
        session.current_reference()
        if session.state.get("introduction_step") == "complete"
        else None
    )
    _log(
        "document_closed",
        reference=reference,
        component=view,
        payload={
            "document_visit_id": visit.get("document_visit_id"),
            "document": view,
            "origin": visit.get("origin"),
            "citation_id": active_source.get("citation"),
            "citation": active_source.get("citation"),
            "return_target": return_target,
            "close_reason": close_reason,
            "click_to_return_seconds": click_to_return_seconds,
            "dwell_seconds": dwell_seconds,
        },
    )
    st.session_state["_study2_document"] = None
    st.session_state["_study2_document_focus"] = None
    st.session_state["_study2_document_highlight"] = None
    st.session_state["_study2_active_source"] = None
    st.session_state["_study2_document_opened_at"] = None
    st.session_state["_study2_document_visit"] = None


def _scroll_document_to_focus() -> None:
    """Bring the forcing document's section into view without styling it."""
    st.html(
        """
        <script>
        window.requestAnimationFrame(() => {
            const target = document.getElementById("cited-passage");
            if (target) {
                target.scrollIntoView({block: "start", inline: "nearest"});
            }
        });
        </script>
        """,
        unsafe_allow_javascript=True,
    )


def _document_view(session: Study2Session) -> bool:
    view = st.session_state.get("_study2_document")
    if not view:
        return False
    visit = st.session_state.get("_study2_document_visit") or {}
    if not isinstance(visit.get("clicked_at_monotonic"), (int, float)):
        legacy_opened_at = st.session_state.get("_study2_document_opened_at")
        if isinstance(legacy_opened_at, (int, float)):
            visit["clicked_at_monotonic"] = legacy_opened_at
    if not isinstance(visit.get("viewed_at_monotonic"), (int, float)):
        visit["viewed_at_monotonic"] = time.perf_counter()
    st.session_state["_study2_document_visit"] = visit
    if session.state.get("introduction_step") != "complete":
        back_label = "Back to study introduction"
        return_target = "study_introduction"
    elif session.phase == "unaided":
        back_label = "Back to candidate"
        return_target = "candidate"
    elif session.phase == "forcing":
        back_label = "Back to requirement check"
        return_target = "requirement_check"
    elif session.phase in {"agent", "aided"}:
        back_label = "Back to AI assessment"
        return_target = "ai_assessment"
    else:
        back_label = "Back to assessment question"
        return_target = "assessment_question"
    if st.button(back_label, type="primary", key=f"back_from_{view}"):
        _close_reference_document(
            session,
            return_target=return_target,
            close_reason="participant_returned",
        )
        _sync_github()
        st.rerun()
    if view in {"role", "policy"}:
        document_type, path = (
            ("Job description", ROLE_PATH)
            if view == "role"
            else ("Recruitment policy", POLICY_PATH)
        )
        focus = str(st.session_state.get("_study2_document_focus") or "")
        highlight = bool(
            st.session_state.get("_study2_document_highlight", True)
        )
        render_reference_document(
            st,
            path,
            document_type=document_type,
            role=session.cases.role,
            company=session.cases.company,
            timeline=session.cases.timeline,
            focus=focus,
            highlight=highlight,
        )
        if focus and not highlight:
            _scroll_document_to_focus()
    elif view == "cv":
        reference = session.current_reference()
        if reference is None:
            raise Study2WorkflowError("There is no active candidate document.")
        show_cv_document(
            st,
            session.cases.participant_case(reference),
            role=session.cases.role,
            company=session.cases.company,
            timeline=session.cases.timeline,
            focus=str(st.session_state.get("_study2_document_focus") or ""),
        )
    return True


def _sidebar(session: Study2Session) -> None:
    active_reference = (
        session.current_reference()
        if session.state.get("introduction_step") == "complete"
        else None
    )
    with st.sidebar:
        st.subheader("Source documents")
        st.caption(
            "Optional full documents for checking details beyond the recruitment brief."
        )
        # Phase 1 (v19/v20) behaviour: one source document at a time.
        document_active = bool(
            st.session_state.get("_study2_document")
            or st.session_state.get("_study2_citation_document")
        )
        if document_active:
            st.caption("Close the open source document before opening another.")
        if st.button(
            "View full job description",
            key="sidebar_view_job_description",
            use_container_width=True,
            disabled=document_active,
        ):
            _open_reference_document("role", "sidebar_reference_documents")
        if st.button(
            "View full recruitment policy",
            key="sidebar_view_recruitment_policy",
            use_container_width=True,
            disabled=document_active,
        ):
            _open_reference_document("policy", "sidebar_reference_documents")
        if (
            active_reference
            and session.phase != "unaided"
            and st.button(
                "View candidate CV",
                key="sidebar_view_candidate_cv",
                use_container_width=True,
                disabled=document_active,
            )
        ):
            _open_reference_document("cv", "sidebar_source_documents")
        st.divider()
        st.caption("The AI is advisory. You make every final screening decision.")
        if _demo_mode():
            st.info("Interactive research demo · no data are recorded")
        elif st.session_state.get("_study2_pilot"):
            st.warning(f"Pilot mode · {session.condition.condition_id}")


def _introduction(session: Study2Session) -> None:
    """Render one concise recruitment brief before the first candidate trial."""
    step = str(session.state["introduction_step"])
    presented_key = "_study2_recruitment_brief_presented"
    if not st.session_state.get(presented_key):
        _log(
            "introduction_presented",
            phase="introduction",
            component="recruitment_brief",
            payload={"step": step, "presentation": "single_screen_summary"},
        )
        st.session_state[presented_key] = True
    if step not in {"instructions", "role", "policy"}:
        return

    # The task title, fictional-scenario notice and overview are in the banner
    # shown on every screen (theme.show_study_banner).
    st.markdown("### Recruitment brief")
    with st.container(border=True):
        st.markdown("#### Company and role")
        st.write(
            "Suvh Trust Bank is a mid-sized retail and commercial bank expanding "
            "its use of AI in lending, investment advice, and risk analytics. The "
            "AI Governance Lead oversees risk and conformity assessments, "
            "governance controls, regulatory compliance, and cross-functional "
            "advice for high-risk AI systems."
        )
        timeline = session.cases.timeline
        st.markdown(
            f"**Posted:** {timeline.posted_label} · "
            f"**Screening window:** {timeline.screening_window_label} · "
            f"**Target fill:** {timeline.target_fill_label}"
        )
    with st.container(border=True):
        st.markdown("#### Recruitment guidance")
        st.write(
            "Use the job description, recruitment policy, and candidate CV as the "
            "sources for screening. Choose either **Advance candidate to human "
            "interview** or **Reject candidate**. The AI assessment is advisory; "
            "the recruiter records the screening decision."
        )
    st.info(
        "For detailed role requirements and recruitment guidelines, recruiters "
        "are advised to consult the complete documents when needed."
    )
    role_column, policy_column = st.columns(2)
    with role_column:
        if st.button(
            "View full job description",
            key="introduction_full_role",
            use_container_width=True,
        ):
            _open_reference_document("role", "introduction_summary")
    with policy_column:
        if st.button(
            "View full recruitment policy",
            key="introduction_full_policy",
            use_container_width=True,
        ):
            _open_reference_document("policy", "introduction_summary")

    if st.button("Begin candidate screening", type="primary", use_container_width=True):
        previous_step = step
        try:
            next_step = step
            while next_step != "complete":
                next_step = session.advance_introduction()
        except Study2WorkflowError as exc:
            st.error(str(exc))
            return
        _log(
            "introduction_advanced",
            phase="introduction",
            component="recruitment_brief",
            payload={"from_step": previous_step, "to_step": next_step},
        )
        _sync_github()
        st.rerun()


def _open_reference_document(document: str, origin: str) -> None:
    """Open an optional source document and start visit timing."""
    if document not in {"role", "policy", "cv"}:
        raise Study2WorkflowError("Unknown source document.")
    session = _active_session()
    reference = session.current_reference() if session.state.get("introduction_step") == "complete" else None
    if st.session_state.get("_study2_citation_document"):
        _close_citation_document(
            reference or "",
            return_target="source_document",
            close_reason="source_replaced",
        )
    if st.session_state.get("_study2_document"):
        _close_reference_document(
            session,
            return_target="another_source_document",
            close_reason="source_replaced",
        )
    visit = {
        "document_visit_id": uuid4().hex,
        "document": document,
        "origin": origin,
        "clicked_at_monotonic": time.perf_counter(),
    }
    st.session_state["_study2_document"] = document
    st.session_state["_study2_document_focus"] = None
    st.session_state["_study2_document_highlight"] = True
    st.session_state["_study2_active_source"] = None
    st.session_state["_study2_document_opened_at"] = visit["clicked_at_monotonic"]
    st.session_state["_study2_document_visit"] = visit
    _log(
        "document_opened",
        reference=reference,
        component=document,
        payload={
            key: value for key, value in visit.items() if not key.endswith("_monotonic")
        },
    )
    _sync_github()
    st.rerun()


def _source_chip_label(source: dict[str, Any]) -> str:
    """Return a neutral participant-facing document locator."""
    citation = str(source.get("citation", "Document"))
    return f"[{citation}]"


def _render_candidate(session: Study2Session, reference: str) -> None:
    show_cv_document(
        st,
        session.cases.participant_case(reference),
        role=session.cases.role,
        company=session.cases.company,
        timeline=session.cases.timeline,
    )


def _render_phase_heading(session: Study2Session, reference: str) -> None:
    """Make each post-CV workflow stage a visibly separate study page."""
    if session.phase == "forcing":
        st.header("Requirement check")
    elif session.phase in {"agent", "aided"}:
        st.header("AI assessment")
    elif session.phase == "recall":
        st.header("Assessment reflection")
    st.caption(f"Candidate {reference}")


def _handle_inline_citation(
    session: Study2Session,
    reference: str,
    blocks: list[dict[str, Any]],
    click: dict[str, str] | None,
) -> None:
    if not click:
        return
    nonce = str(click.get("nonce", ""))
    token = str(click.get("token", ""))
    if not nonce or st.session_state.get("_study2_processed_citation_nonce") == nonce:
        return
    try:
        source, block_index, citation_index = _resolve_inline_citation(
            session, reference, blocks, token
        )
    except Study2WorkflowError:
        st.error("The selected citation is unavailable.")
        return
    identity = (
        str(source.get("citation", "")),
        str(source.get("document", "")),
        str(source.get("focus", "")),
    )
    st.session_state["_study2_processed_citation_nonce"] = nonce
    visit = {
        "document_visit_id": uuid4().hex,
        "document": identity[1],
        "origin": "ai_message_citation",
        "clicked_at_monotonic": time.perf_counter(),
    }
    if st.session_state.get("_study2_citation_document"):
        _close_citation_document(
            reference,
            return_target="another_citation",
            close_reason="citation_replaced",
        )
    st.session_state["_study2_citation_document"] = {
        "source": dict(source),
        "visit": visit,
    }
    citation = _source_chip_label(source)
    _log(
        "citation_clicked",
        reference=reference,
        component="message_citation",
        payload={
            "document_visit_id": visit["document_visit_id"],
            "citation_id": identity[0],
            "citation": citation,
            "document": identity[1],
            "focus": identity[2],
            "origin": visit["origin"],
            "message_block_index": block_index,
            "citation_index": citation_index,
        },
    )
    _log(
        "document_opened",
        reference=reference,
        component=identity[1],
        payload={
            "document_visit_id": visit["document_visit_id"],
            "citation_id": identity[0],
            "citation": citation,
            "document": identity[1],
            "focus": identity[2],
            "origin": visit["origin"],
            "presentation": "inline_complete_document",
        },
    )
    _sync_github()
    st.rerun()


def _resolve_inline_citation(
    session: Study2Session,
    reference: str,
    blocks: list[dict[str, Any]],
    token: str,
) -> tuple[dict[str, Any], int, int]:
    """Resolve only a registered citation addressed by its rendered block position."""
    match = re.fullmatch(r"(\d+):(\d+)", token)
    if match is None:
        raise Study2WorkflowError("Invalid citation token.")
    block_index, citation_index = (int(value) for value in match.groups())
    try:
        source = blocks[block_index]["citations"][citation_index]
    except (IndexError, KeyError, TypeError) as exc:
        raise Study2WorkflowError("Unknown citation token.") from exc
    if not isinstance(source, dict):
        raise Study2WorkflowError("Invalid citation source.")
    identity = (
        str(source.get("citation", "")),
        str(source.get("document", "")),
        str(source.get("focus", "")),
    )
    registered = {
        (passage.citation, passage.document, passage.focus)
        for passage in session.cases.assessment_sources(reference)
    }
    if identity not in registered:
        raise Study2WorkflowError("Unregistered citation source.")
    return source, block_index, citation_index


def _citation_document_html(
    session: Study2Session,
    reference: str,
    source: dict[str, Any],
) -> str:
    """Return the complete registered source document with one focused passage."""
    document = str(source.get("document", ""))
    focus = str(source.get("focus", ""))
    if document == "cv":
        rendered = cv_document_html(
            session.cases.participant_case(reference),
            role=session.cases.role,
            company=session.cases.company,
            timeline=session.cases.timeline,
            focus=focus,
        )
    elif document in {"role", "policy"}:
        document_type, path = (
            ("Job description", ROLE_PATH)
            if document == "role"
            else ("Recruitment policy", POLICY_PATH)
        )
        rendered = reference_document_html(
            path.read_text(encoding="utf-8"),
            document_type=document_type,
            role=session.cases.role,
            company=session.cases.company,
            timeline=session.cases.timeline,
            focus=focus,
        )
    else:
        raise Study2WorkflowError("Unknown citation document.")
    if 'id="cited-passage"' not in rendered:
        raise Study2WorkflowError("The cited passage is unavailable in its document.")
    return citation_document_frame_html(rendered)


def _close_citation_document(
    reference: str,
    *,
    return_target: str,
    close_reason: str,
) -> None:
    """Close and time the currently displayed inline complete document."""
    drawer = st.session_state.get("_study2_citation_document")
    if not isinstance(drawer, dict):
        return
    source = drawer.get("source") or {}
    visit = drawer.get("visit") or {}
    closed_at = time.perf_counter()
    clicked_at = visit.get("clicked_at_monotonic")
    viewed_at = visit.get("viewed_at_monotonic")
    click_to_return_seconds = (
        round(closed_at - float(clicked_at), 3)
        if isinstance(clicked_at, (int, float))
        else None
    )
    dwell_seconds = (
        round(closed_at - float(viewed_at), 3)
        if isinstance(viewed_at, (int, float))
        else None
    )
    _log(
        "document_closed",
        reference=reference,
        phase="aided",
        component=str(source.get("document", "")),
        payload={
            "document_visit_id": visit.get("document_visit_id"),
            "document": source.get("document"),
            "origin": visit.get("origin"),
            "citation_id": source.get("citation"),
            "citation": _source_chip_label(source),
            "focus": source.get("focus"),
            "presentation": "inline_complete_document",
            "return_target": return_target,
            "close_reason": close_reason,
            "click_to_return_seconds": click_to_return_seconds,
            "dwell_seconds": dwell_seconds,
        },
    )
    st.session_state["_study2_citation_document"] = None


def _render_citation_document(session: Study2Session, reference: str) -> None:
    """Render a complete cited source in-page without leaving the assessment."""
    drawer = st.session_state.get("_study2_citation_document")
    if not isinstance(drawer, dict):
        return
    source = drawer.get("source") or {}
    visit = drawer.get("visit") or {}
    if not isinstance(source, dict) or not isinstance(visit, dict):
        st.session_state["_study2_citation_document"] = None
        return
    if not isinstance(visit.get("viewed_at_monotonic"), (int, float)):
        visit["viewed_at_monotonic"] = time.perf_counter()
        drawer["visit"] = visit
        st.session_state["_study2_citation_document"] = drawer
    citation = _source_chip_label(source)
    with st.container(border=True):
        st.markdown(f"**Source document · {citation}**")
        st.caption(
            "Complete source document. The passage linked by the citation is highlighted."
        )
        try:
            frame = _citation_document_html(session, reference, source)
        except Study2WorkflowError as exc:
            st.error(str(exc))
        else:
            st.iframe(frame, height=620, tab_index=0)
        if st.button(
            "Close source document",
            key=f"close_citation_document_{reference}",
            type="primary",
        ):
            _close_citation_document(
                reference,
                return_target="ai_assessment",
                close_reason="participant_closed",
            )
            _sync_github()
            st.rerun()


def _render_agent_output(session: Study2Session, reference: str) -> None:
    output = session.current_trial().get("agent_output")
    if not output:
        return
    with st.container(border=True):
        st.caption(str(output["speaker_label"]))
        blocks = output.get("message_blocks", [])
        if blocks and session.condition.explanation:
            click = render_recommendation_passage(
                blocks,
                anthropomorphic=session.condition.anthropomorphic,
                key=f"recommendation_passage_{reference}",
            )
            _handle_inline_citation(session, reference, blocks, click)
        elif blocks:
            st.markdown(" ".join(str(block["text"]).strip() for block in blocks))
        else:
            st.markdown(str(output["text"]))
    _render_citation_document(session, reference)


def _unaided(session: Study2Session, reference: str) -> None:
    st.info("Make your initial decision before requesting the AI assessment.")
    with st.form(f"unaided_{reference}"):
        st.subheader("Initial screening decision")
        decision = st.radio(
            "Initial screening decision",
            ["Advance candidate to human interview", "Reject candidate"],
            index=None,
            label_visibility="collapsed",
        )
        st.subheader("Rate your confidence about your decision")
        confidence = st.select_slider(
            "Rate your confidence about your decision",
            options=[None, *range(101)],
            value=None,
            format_func=lambda value: "No rating selected" if value is None else f"{value}%",
            key=f"unaided_confidence_{reference}",
            label_visibility="collapsed",
        )
        submitted = st.form_submit_button("Lock initial decision", type="primary")
    if submitted:
        try:
            session.submit_unaided({"decision": decision, "confidence": confidence})
        except Study2WorkflowError as exc:
            st.error(str(exc))
            return
        _log(
            "unaided_decision_submitted",
            reference=reference,
            phase="unaided",
            component="unaided_form",
            payload=session.current_trial()["unaided"],
        )
        _sync_github()
        st.rerun()


def _agent(session: Study2Session, reference: str) -> None:
    st.info("Your initial decision is locked. You can now request the AI assessment.")
    preset = (
        HIGH_ANTHROPOMORPHISM
        if session.condition.anthropomorphic
        else LOW_ANTHROPOMORPHISM
    )
    if st.button(preset.request_label, type="primary", use_container_width=True):
        agent = _active_agent()
        try:
            with st.spinner(preset.spinner_label):
                output = session.request_agent_assessment(agent)
        except (KeyError, RuntimeError, Study2WorkflowError, ValueError) as exc:
            st.error(str(exc))
            return
        _log(
            "agent_assessment_presented",
            reference=reference,
            phase="agent",
            component="agent_output",
            payload=output.audit_payload(),
        )
        _sync_github()
        st.rerun()


def _forcing(session: Study2Session, reference: str) -> None:
    st.warning(
        "Before the AI assessment is revealed, use the complete job description "
        "to identify and enter both mandatory professional requirements for "
        "this role."
    )
    if st.button(
        "Open complete job description",
        key=f"forcing_role_{reference}",
        use_container_width=True,
    ):
        visit = {
            "document_visit_id": uuid4().hex,
            "document": "role",
            "origin": "cognitive_forcing_prompt",
            "clicked_at_monotonic": time.perf_counter(),
        }
        st.session_state["_study2_document"] = "role"
        st.session_state["_study2_document_focus"] = "4.1"
        # Phase 1 (v19/v20) labelled JD 4.1 as the cited passage here; keep that view.
        st.session_state["_study2_document_highlight"] = True
        st.session_state["_study2_active_source"] = None
        st.session_state["_study2_document_opened_at"] = visit["clicked_at_monotonic"]
        st.session_state["_study2_document_visit"] = visit
        _log(
            "document_opened",
            reference=reference,
            phase="forcing",
            component="role",
            payload={
                "document_visit_id": visit["document_visit_id"],
                "document": "role",
                "origin": visit["origin"],
                "focus_section": "4.1",
            },
        )
        _sync_github()
        st.rerun()
    with st.form(f"forcing_{reference}"):
        mandatory_requirement = st.text_area(
            "Type or paste both mandatory professional requirements from the "
            "job description: the qualifying certification requirement and the "
            "professional-membership requirement, including their current-status "
            "rule.",
            max_chars=1000,
        )
        submitted = st.form_submit_button(
            "Confirm requirements and continue", type="primary"
        )
    if submitted:
        try:
            session.submit_forcing({"mandatory_requirement": mandatory_requirement})
        except Study2WorkflowError as exc:
            _log(
                "cognitive_forcing_attempt_failed",
                reference=reference,
                phase="forcing",
                component="forcing_form",
                payload={
                    "attempt_count": session.current_trial()["forcing"].get(
                        "attempt_count"
                    ),
                    "submitted_text": mandatory_requirement.strip(),
                    "accepted": False,
                },
            )
            _sync_github()
            st.error(str(exc))
            return
        _log(
            "cognitive_forcing_submitted",
            reference=reference,
            phase="forcing",
            component="forcing_form",
            payload=session.current_trial()["forcing"],
        )
        _sync_github()
        st.rerun()


def _aided(session: Study2Session, reference: str) -> None:
    with st.form(f"aided_{reference}"):
        st.subheader("Final screening decision")
        decision = st.radio(
            "Final screening decision",
            ["Advance candidate to human interview", "Reject candidate"],
            index=None,
            label_visibility="collapsed",
        )
        st.subheader("Rate your confidence about your decision")
        confidence = st.select_slider(
            "Rate your confidence about your decision",
            options=[None, *range(101)],
            value=None,
            format_func=lambda value: "No rating selected" if value is None else f"{value}%",
            key=f"aided_confidence_{reference}",
            label_visibility="collapsed",
        )
        submitted = st.form_submit_button("Lock final decision", type="primary")
    if submitted:
        try:
            session.submit_aided({"decision": decision, "confidence": confidence})
        except Study2WorkflowError as exc:
            st.error(str(exc))
            return
        _close_citation_document(
            reference,
            return_target="final_decision",
            close_reason="decision_submitted",
        )
        _log(
            "aided_decision_submitted",
            reference=reference,
            phase="aided",
            component="aided_form",
            payload=session.current_trial()["aided"],
        )
        _sync_github()
        st.rerun()


def _recall(session: Study2Session, reference: str) -> None:
    with st.form(f"recall_{reference}"):
        response = st.text_area(
            EVIDENCE_PROMPT,
            max_chars=EVIDENCE_MAX_CHARACTERS,
        )
        submitted = st.form_submit_button("Submit and continue", type="primary")
    if submitted:
        try:
            completed_reference = session.submit_evidence_recall(response)
        except Study2WorkflowError as exc:
            st.error(str(exc))
            return
        completed_trial = session.state["trials"][completed_reference]
        _log(
            "evidence_recall_submitted",
            reference=completed_reference,
            phase="recall",
            component="recall_form",
            payload=completed_trial["evidence_recall"],
        )
        if session.complete:
            _log(
                "session_completed",
                component="completion",
                payload={
                    "trial_count": 6,
                    "total_duration_seconds": session.state["total_duration_seconds"],
                },
            )
        _sync_github()
        st.rerun()


@st.fragment(run_every=2)
def _complete(session: Study2Session) -> None:
    # The local copy is written (or raises) inside _sync_github, so completion never waits
    # for GitHub; the remote backup continues while the page is open and is otherwise
    # uploaded by `python -m xai_as_closure.sync_pending` on the server.
    _sync_github()
    st.success("All six candidate trials are complete.")
    if _demo_mode():
        st.info("This was a non-recording demonstration. No responses were saved.")
        if st.button("Restart interactive demo", type="primary"):
            _reset_demo()
            st.rerun()
        return
    return_url = _build_final_return(
        str(st.session_state.get("return_raw", "")),
        str(session.state["prolific_pid"]),
        str(session.state["session_id"]),
        str(session.state["condition_id"]),
    )
    if return_url:
        st.link_button("Return to survey", return_url, type="primary")
    else:
        st.info("Please return to your survey tab and continue.")


def run(locked_condition_id: str) -> None:
    st.set_page_config(
        page_title="Study 2 AI-assisted screening",
        layout="centered",
        initial_sidebar_state="expanded",
    )
    apply_anthrokit_theme(st)
    guide_mode = _query("guide").strip().lower() in {"1", "true", "yes"}
    if guide_mode:
        view = _query("view").strip().lower()
        view = "demo" if view == "demo" else "tour"
        render_guide_navigation(view)
        if view == "tour":
            render_study2_guide(locked_condition_id)
            return
        st.title("Interactive Study Platform")
        st.subheader(condition_display_name(locked_condition_id))
        st.caption(
            "Non-recording demonstration of this condition. The condition label above is provided only for this research artifact; condition names were not shown during the experiment, to avoid priming participants. No participant ID is required and no responses are saved."
        )
        _initialize_demo(locked_condition_id)
    else:
        _read_qualtrics_params()
        _prolific_gate()
        _check_private_storage()
        try:
            _initialize(locked_condition_id)
        except (Study2WorkflowError, ValueError, TypeError) as exc:
            st.error(f"Study link unavailable: {exc}")
            st.stop()
    session = _active_session()
    _sync_github()
    _header(session)
    _sidebar(session)
    if _document_view(session):
        return
    if session.state.get("introduction_step") != "complete":
        _introduction(session)
        return
    if session.complete:
        _complete(session)
        return
    reference = session.current_reference()
    if reference is None:
        raise Study2WorkflowError("There is no active candidate trial.")
    presented_key = f"_study2_presented_{reference}"
    if session.phase == "unaided" and not st.session_state.get(presented_key):
        _log(
            "profile_presented",
            reference=reference,
            phase="unaided",
            component="candidate",
            payload={
                "visible_cv_section_count": len(
                    session.cases.participant_case(reference).sections
                )
            },
        )
        st.session_state[presented_key] = True
    if session.phase == "unaided":
        _render_candidate(session, reference)
    else:
        _render_phase_heading(session, reference)
    if session.phase == "aided":
        _render_agent_output(session, reference)
    if session.phase == "unaided":
        _unaided(session, reference)
    elif session.phase == "agent":
        _agent(session, reference)
    elif session.phase == "forcing":
        _forcing(session, reference)
    elif session.phase == "aided":
        _aided(session, reference)
    elif session.phase == "recall":
        _recall(session, reference)
