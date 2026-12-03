"""Streamlit single-page interface for H9loop TriForge."""

from __future__ import annotations

from pathlib import Path

import streamlit as st

import agents
import config

st.set_page_config(page_title=config.APP_TITLE, layout="wide")


def _status_badge(status: str, locked: bool = False) -> str:
    if locked:
        return f"**Status:** `{status}` (Locked)"
    return f"**Status:** `{status}`"


def _get_active_project_dir() -> Path | None:
    raw = st.session_state.get("project_dir")
    if not raw:
        return None
    p = Path(raw)
    return p if p.exists() else None


def _default_record() -> dict:
    return agents.init_run_record("none")


def main() -> None:
    st.title(config.APP_TITLE)
    st.subheader(config.APP_TAGLINE)
    st.warning(
        f"{config.PRIVACY_WARNING} Confirm manually in Google AI Studio that your API project has not enabled paid billing."
    )

    idea = st.text_area(
        "Product Idea (1 to 1000 characters)",
        key="product_idea_input",
        height=120,
        placeholder="Describe the small web app you want to build...",
    )
    st.caption(f"Character count: {len(idea)} / {config.MAX_IDEA_CHARS}")

    if "last_summary" not in st.session_state:
        st.session_state["last_summary"] = ""
    if "last_error" not in st.session_state:
        st.session_state["last_error"] = ""

    project_dir = _get_active_project_dir()
    record = agents.load_run_record(project_dir) if project_dir else _default_record()

    plan_status = record["plan"]
    design_status = record["design"]
    build_status = record["build"]

    plan_approved = bool(record["approved"]["plan"])
    design_approved = bool(record["approved"]["design"])

    design_locked = not plan_approved
    build_locked = not design_approved

    col1, col2, col3 = st.columns(3)

    # ------------------------------------------------------------------
    # CARD 1 — PLAN
    # ------------------------------------------------------------------
    with col1:
        with st.container(border=True):
            st.markdown("### CARD 1 — PLAN")
            st.write("**Agent:** Product Manager")
            st.write("Creates product requirements and feature priorities.")
            st.markdown(_status_badge(plan_status))

            idea_changed = (
                project_dir is not None
                and st.session_state.get("project_idea_locked", "") != idea
            )
            plan_can_run = (plan_status != config.STAGE_DONE) or idea_changed

            if st.button(
                "Run this agent",
                key="plan_run",
                disabled=not plan_can_run,
                use_container_width=True,
            ):
                st.session_state["last_error"] = ""
                ok, err_msg = agents.validate_idea(idea)
                if not ok:
                    st.session_state["last_error"] = err_msg
                else:
                    try:
                        api_key = agents.get_api_key()
                        if not api_key:
                            raise agents.TriForgeError(config.MSG_MISSING_API_KEY)
                        if (
                            project_dir is None
                            or idea_changed
                            or plan_status == config.STAGE_NEEDS_HUMAN
                        ):
                            project_dir = agents.create_unique_project_dir(idea)
                            new_rec = agents.init_run_record(project_dir.name)
                            agents.save_run_record(project_dir, new_rec)
                            st.session_state["project_dir"] = str(project_dir)
                            st.session_state["project_idea_locked"] = idea
                        result = agents.run_plan_stage(project_dir, idea)
                        st.session_state["last_summary"] = result.get("summary", "")
                        if result.get("error"):
                            st.session_state["last_error"] = result["error"]
                    except agents.TriForgeError as err:
                        st.session_state["last_error"] = err.user_message
                st.rerun()

            if st.button(
                "Approve and continue",
                key="plan_approve",
                disabled=(
                    project_dir is None
                    or plan_status != config.STAGE_DONE
                    or plan_approved
                ),
                use_container_width=True,
            ):
                try:
                    res = agents.approve_plan(project_dir)
                    st.session_state["last_summary"] = res["summary"]
                    st.session_state["last_error"] = ""
                except agents.TriForgeError as err:
                    st.session_state["last_error"] = err.user_message
                st.rerun()

            plan_files_exist = bool(project_dir and record["files"]["plan"])
            st.download_button(
                "Download files",
                data=(
                    agents.create_stage_zip_bytes(project_dir / config.PLAN_DIR_NAME)
                    if plan_files_exist
                    else b""
                ),
                file_name=f"{record['project']}_01_plan.zip",
                mime="application/zip",
                key="plan_download",
                disabled=not plan_files_exist,
                use_container_width=True,
            )

    # ------------------------------------------------------------------
    # CARD 2 — DESIGN
    # ------------------------------------------------------------------
    with col2:
        with st.container(border=True):
            st.markdown("### CARD 2 — DESIGN")
            st.write("**Agent:** UX Designer")
            st.write("Creates the interface design and interactive prototype.")
            st.markdown(_status_badge(design_status, locked=design_locked))

            if st.button(
                "Run this agent",
                key="design_run",
                disabled=(design_locked or design_status == config.STAGE_DONE),
                use_container_width=True,
            ):
                st.session_state["last_error"] = ""
                try:
                    result = agents.run_design_stage(project_dir)
                    st.session_state["last_summary"] = result.get("summary", "")
                    if result.get("error"):
                        st.session_state["last_error"] = result["error"]
                except agents.TriForgeError as err:
                    st.session_state["last_error"] = err.user_message
                st.rerun()

            if st.button(
                "Approve and continue",
                key="design_approve",
                disabled=(
                    design_locked
                    or design_status != config.STAGE_DONE
                    or design_approved
                ),
                use_container_width=True,
            ):
                try:
                    res = agents.approve_design(project_dir)
                    st.session_state["last_summary"] = res["summary"]
                    st.session_state["last_error"] = ""
                except agents.TriForgeError as err:
                    st.session_state["last_error"] = err.user_message
                st.rerun()

            design_files_exist = bool(project_dir and record["files"]["design"])
            st.download_button(
                "Download files",
                data=(
                    agents.create_stage_zip_bytes(project_dir / config.DESIGN_DIR_NAME)
                    if design_files_exist
                    else b""
                ),
                file_name=f"{record['project']}_02_design.zip",
                mime="application/zip",
                key="design_download",
                disabled=(design_locked or not design_files_exist),
                use_container_width=True,
            )

    # ------------------------------------------------------------------
    # CARD 3 — BUILD
    # ------------------------------------------------------------------
    with col3:
        with st.container(border=True):
            st.markdown("### CARD 3 — BUILD")
            st.write("**Agent:** Builder")
            st.write("Creates the build plan and application files.")
            st.markdown(_status_badge(build_status, locked=build_locked))

            has_build_plan = config.BUILD_PLAN_FILE in record["files"]["build"]

            if st.button(
                "Run this agent",
                key="build_run",
                disabled=(
                    build_locked
                    or has_build_plan
                    or build_status == config.STAGE_DONE
                ),
                use_container_width=True,
            ):
                st.session_state["last_error"] = ""
                try:
                    result = agents.run_build_plan_stage(project_dir)
                    st.session_state["last_summary"] = result.get("summary", "")
                    if result.get("error"):
                        st.session_state["last_error"] = result["error"]
                except agents.TriForgeError as err:
                    st.session_state["last_error"] = err.user_message
                st.rerun()

            if st.button(
                "Approve plan and build",
                key="build_approve",
                disabled=(
                    build_locked
                    or not has_build_plan
                    or build_status == config.STAGE_DONE
                ),
                use_container_width=True,
            ):
                st.session_state["last_error"] = ""
                try:
                    result = agents.approve_build_plan_and_run_code(project_dir)
                    st.session_state["last_summary"] = result.get("summary", "")
                    if result.get("error"):
                        st.session_state["last_error"] = result["error"]
                except agents.TriForgeError as err:
                    st.session_state["last_error"] = err.user_message
                st.rerun()

            build_files_exist = bool(project_dir and record["files"]["build"])
            st.download_button(
                "Download files",
                data=(
                    agents.create_stage_zip_bytes(project_dir / config.BUILD_DIR_NAME)
                    if build_files_exist
                    else b""
                ),
                file_name=f"{record['project']}_03_build.zip",
                mime="application/zip",
                key="build_download",
                disabled=(build_locked or not build_files_exist),
                use_container_width=True,
            )

    # ------------------------------------------------------------------
    # Concise Validation, Report Summary & Build Plan Display
    # ------------------------------------------------------------------
    if st.session_state.get("last_error"):
        st.error(st.session_state["last_error"])

    if st.session_state.get("last_summary"):
        st.markdown("#### Report Summary")
        st.code(st.session_state["last_summary"], language="text")

    if project_dir is not None:
        bp_path = project_dir / config.BUILD_DIR_NAME / config.BUILD_PLAN_FILE
        if bp_path.exists():
            st.markdown("#### Build Plan (`build_plan.md`)")
            st.markdown(bp_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
