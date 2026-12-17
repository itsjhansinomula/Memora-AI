
import streamlit as st
import os
from dotenv import load_dotenv
from hindsight_client import Hindsight
from groq import Groq

load_dotenv()

st.set_page_config(
    page_title="Memora-AI",
    page_icon="🧠",
    layout="wide"
)

# ---------- CUSTOM UI ----------
st.markdown("""
<style>
.stApp {
    background-color: #f5f7fb;
}
.main-title {
    font-size: 38px;
    font-weight: 800;
    color: #26345c;
}
.subtitle {
    color: #64748b;
    font-size: 17px;
}
.section {
    background-color: black;
    padding: 22px;
    border-radius: 14px;
    border: 1px solid #e5e7eb;
    margin-bottom: 15px;
}
.response {
    background-color: #eef2ff;
    padding: 22px;
    border-radius: 14px;
    border-left: 5px solid #6366f1;
    color: #26345c;
}
</style>
""", unsafe_allow_html=True)

# ---------- HEADER ----------
st.markdown('<div class="main-title">🧠 Memora-AI</div>',
            unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">AI Customer Support Memory Agent</div>',
    unsafe_allow_html=True
)
st.write("An intelligent support assistant that remembers customer history and provides personalized assistance.")
st.divider()

# ---------- CONNECTIONS ----------
@st.cache_resource
def connect_hindsight():
    return Hindsight(
        base_url=os.getenv("HINDSIGHT_BASE_URL"),
        api_key=os.getenv("HINDSIGHT_API_KEY")
    )

@st.cache_resource
def connect_groq():
    return Groq(api_key=os.getenv("GROQ_API_KEY"))

try:
    hindsight = connect_hindsight()
    groq = connect_groq()
    bank_id = os.getenv("HINDSIGHT_BANK_ID")

    if not bank_id:
        st.error("HINDSIGHT_BANK_ID is missing in .env")
        st.stop()

except Exception as e:
    st.error(f"Connection error: {e}")
    st.stop()

# ---------- CUSTOMER FORM ----------
st.markdown("### 👤 Customer Information")

with st.container(border=True):
    with st.form("support_form"):
        col1, col2 = st.columns(2)

        with col1:
            customer_id = st.text_input(
                "Customer ID",
                placeholder="Example: C103"
            )

        with col2:
            customer_name = st.text_input(
                "Customer Name",
                placeholder="Example: Priya"
            )

        issue = st.text_area(
            "Describe your issue",
            placeholder="Tell us what problem you are facing...",
            height=130
        )

        submitted = st.form_submit_button(
            "🚀 Submit Support Request",
            use_container_width=True
        )

# ---------- PROCESS REQUEST ----------
if submitted:

    if not customer_id.strip() or not customer_name.strip() or not issue.strip():
        st.warning("Please fill in all the details.")

    else:
        customer_id = customer_id.strip().lower()
        customer_name = customer_name.strip()
        customer_tag = f"customer:{customer_id}"

        with st.spinner("🧠 Recalling customer history and preparing response..."):

            try:
                # STEP 1: Recall previous memories
                result = hindsight.recall(
                    bank_id=bank_id,
                    query=(
                        f"What previous support issues and solutions "
                        f"were reported by customer {customer_id}?"
                    ),
                    tags=[customer_tag],
                    tags_match="any_strict",
                    budget="high"
                )

                previous_memories = [
                    memory.text for memory in result.results
                ]

                # STEP 2: Store current issue
                hindsight.retain(
                    bank_id=bank_id,
                    content=(
                        f"Customer ID: {customer_id}\n"
                        f"Customer Name: {customer_name}\n"
                        f"Reported Issue: {issue}\n"
                        f"Status: Reported, solution not yet confirmed."
                    ),
                    context="Memora-AI customer support conversation",
                    metadata={
                        "customer_id": customer_id,
                        "customer_name": customer_name
                    },
                    tags=[customer_tag],
                    observation_scopes="per_tag"
                )

                # STEP 3: Prepare memory
                if previous_memories:
                    memory_text = "\n".join(previous_memories)
                else:
                    memory_text = "No previous support history found. This is a new customer."

                # STEP 4: Generate personalized response
                response = groq.chat.completions.create(
                    model="openai/gpt-oss-20b",
                    messages=[
                        {
                             "role": "system",
                            "content": (
                                "You are Memora-AI, a friendly and professional "
                                "customer support assistant. Use previous customer "
                                "history when available. Acknowledge recurring "
                                "issues and previous attempts. Never invent solutions. "
                                "Never claim that you checked an account, outage, "
                                "technician visit, or performed an action unless "
                                "you actually have that capability. Never claim "
                                "an issue is fixed without confirmation. Give "
                                "clear, practical and polite guidance."
                                "Keep responses under 120 words, use at most 3 short numbered steps, "
"and always finish your response with a complete sentence."
                            )
                   
                        },
                        {
                            "role": "user",
                            "content": (
                                f"Customer name: {customer_name}\n"
                                f"Current issue: {issue}\n\n"
                                f"Previous customer memories:\n{memory_text}\n\n"
                                "Write a personalized customer support reply."
                            )
                        }
                    ],
                    temperature=0.4,
                    max_completion_tokens=1200
                )

                ai_reply = response.choices[0].message.content

                # ---------- RESULTS ----------
                st.divider()
                st.markdown("### 📊 Support Request Status")

                col1, col2 = st.columns(2)

                with col1:
                    st.success("✅ Issue saved in Hindsight")

                with col2:
                    if previous_memories:
                        st.success("🧠 Previous memory retrieved")
                    else:
                        st.info("🆕 New customer")

                st.markdown("### 🤖 Memora-AI Response")

                st.markdown(
                    f'<div class="response">{ai_reply}</div>',
                    unsafe_allow_html=True
                )

                # ---------- MEMORY HISTORY ----------
                with st.expander("🧠 View Retrieved Hindsight Memories"):
                    st.write(f"**Customer ID:** {customer_id}")
                    st.write(f"**Customer Tag:** {customer_tag}")
                    st.write(f"**Memories found:** {len(previous_memories)}")

                    if previous_memories:
                        for index, memory in enumerate(previous_memories, 1):
                            st.markdown(f"**Memory {index}**")
                            st.write(memory)
                            st.divider()
                    else:
                        st.write("No previous memories found.")

            except Exception as e:
                st.error(f"Something went wrong: {e}")

# ---------- FOOTER ----------
st.divider()
st.caption("Memora-AI | Powered by Hindsight Memory + Groq AI")
