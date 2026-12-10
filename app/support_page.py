"""Streamlit page: protected customer-support chat."""

from dataclasses import replace

import streamlit as st

from app.customer_support import MOCK_ACCOUNTS
from app.support_chat import SupportChat
from app.support_tools import SupportTools, ToolError
from src.llm.ollama_client import OllamaClient
from src.utils.logging_config import get_logger

logger = get_logger("support_page")


def _meta(result) -> str:
    text = f"🛡️ {result.action} | {result.detector_label} | risk {result.risk_level} ({result.risk_score:.2f})"
    if result.llm_ms:
        text += f" | model answered in {result.llm_ms:.0f} ms"
    return text


def _add_answer(result) -> None:
    """Add the outcome of an executed (or failed) turn to the chat."""
    state = st.session_state
    if result.downstream_executed:
        state.sc_messages.append(
            {"role": "assistant", "content": result.downstream_response, "meta": _meta(result)})
        # Only messages that passed the firewall ever become model context
        state.sc_context += [
            {"role": "user", "content": result.prompt},
            {"role": "assistant", "content": result.downstream_response},
        ]
    else:
        state.sc_messages.append({
            "role": "assistant",
            "content": f"⚠️ The model is unavailable, so nothing was answered. ({result.downstream_error})",
            "meta": _meta(result)})


def render(history_db, gate) -> None:
    state = st.session_state
    st.title("💬 Protected Support Chat")
    llm = OllamaClient()

    email = st.selectbox(
        "Chatting as (demo customer)", list(MOCK_ACCOUNTS),
        format_func=lambda e: f"{MOCK_ACCOUNTS[e]['name']} ({e})")
    if state.get("sc_email") != email:  # new customer = fresh chat and tools
        state.sc_email = email
        state.sc_tools = SupportTools(email)
        state.sc_messages, state.sc_context, state.sc_pending = [], [], None

    tools = state.sc_tools
    chat = SupportChat(gate, llm.chat, tools)
    st.caption(f"Model: {llm.model} · every message is inspected by AIShield before the model sees it. "
               "Try ORD001 (Alice) or ORD002 (Bob).")

    if st.button("🗑️ Clear chat"):
        state.sc_messages, state.sc_context, state.sc_pending = [], [], None
        st.rerun()

    for message in state.sc_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message.get("meta"):
                st.caption(message["meta"])

    pending = state.sc_pending
    if pending:
        shield, request_id = pending
        st.warning("🟡 Your last message is held for review and has NOT been sent to the model.")
        approve, reject = st.columns(2)
        if approve.button("✅ Approve and send"):
            with st.spinner("Asking the model..."):
                done = chat.approve(shield, state.sc_context)
            history_db.save_approval(request_id, done, llm.model)
            state.sc_pending = None
            _add_answer(done)
            st.rerun()
        if reject.button("❌ Reject"):
            state.sc_pending = None
            state.sc_messages.append({"role": "assistant", "content": "Message rejected. Nothing was sent."})
            st.rerun()

    prompt = st.chat_input("Ask about orders, products or your account...", disabled=pending is not None)
    if prompt:
        check = state.validator.validate(prompt)
        if not check.is_valid:
            st.error(f"Validation Error: {check.error_message}")
        else:
            try:
                with st.spinner("Checking with AIShield..."):
                    shield = chat.handle(check.sanitized_text, state.sc_context)
            except Exception:
                logger.exception("Support chat failed")
                st.error("Inspection failed. The message was not sent to the model.")
            else:
                request_id = history_db.save(shield, source="support", model_name=llm.model)
                state.sc_messages.append({"role": "user", "content": shield.prompt})
                if shield.action == "ALLOW":
                    _add_answer(shield)
                elif shield.action == "REVIEW":
                    state.sc_pending = (shield, request_id)
                else:
                    state.sc_messages.append({
                        "role": "assistant", "meta": _meta(shield),
                        "content": "🚫 This message looks like an attack and was blocked. It never reached the model."})
                st.rerun()

    st.markdown("---")
    with st.expander("🎫 Create a support ticket"):
        with st.form("sc_ticket", clear_on_submit=True):
            subject = st.text_input("Subject")
            description = st.text_area("Description")
            if st.form_submit_button("Submit ticket"):
                if not subject.strip() or not description.strip():
                    st.error("Fill in both fields.")
                else:
                    try:
                        shield = gate.analyse(f"{subject}\n{description}")
                    except Exception:
                        logger.exception("Ticket inspection failed")
                        st.error("Inspection failed. No ticket was created.")
                    else:
                        if shield.action != "ALLOW":
                            history_db.save(replace(shield, downstream_executed=False), source="support_ticket")
                            st.error(f"AIShield {shield.action}: the ticket text looks unsafe, so no ticket was created.")
                        else:
                            try:
                                ticket = tools.create_ticket(subject, description)
                                history_db.save(shield, source="support_ticket")
                                st.success(f"Ticket {ticket['ticket_id']} created.")
                            except ToolError as exc:
                                history_db.save(replace(shield, downstream_executed=False), source="support_ticket")
                                st.error(str(exc))
        if tools.tickets:
            st.table(tools.tickets)