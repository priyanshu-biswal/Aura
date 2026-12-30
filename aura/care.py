"""Care page: warning signs, visit notes and help."""
import streamlit as st

SIGNS = ["A new lump or swelling", "Unexplained weight loss", "Cough or hoarseness for over 3 weeks", "A mole that changes size, shape or colour",
         "Unusual bleeding", "A sore that does not heal", "Ongoing change in bowel or bladder habits", "Difficulty swallowing"]

def page():
    st.markdown('<div class="verdict"><h3>Care planner</h3><p>Prepare for a doctor visit. This is not a risk score. In an emergency call 112.</p></div>', unsafe_allow_html=True)
    left, right = st.columns(2)
    with left:
        st.subheader("Warning signs to mention")
        ticked = [s for s in SIGNS if st.checkbox(s)]
        if ticked: st.warning("Please book a doctor's appointment soon. These signs often have harmless causes, but they need checking.")
        else: st.caption("No signs ticked. See a doctor anyway if something worries you.")
        st.link_button("Find hospitals near me", "https://www.google.com/maps/search/hospitals+near+me")
    with right:
        st.subheader("Visit note")
        since = st.text_input("When did it start?")
        meds = st.text_input("Medicines and allergies")
        ask = st.text_area("Questions for the doctor")
        res = st.session_state.get("result")
        scan = ", ".join(f["label"] for f in res["findings"]) if res else ""
        note = f"Signs: {', '.join(ticked) or 'none ticked'}\nStarted: {since}\nMedicines/allergies: {meds}\nLatest AI screening (unconfirmed): {scan or 'none'}\nQuestions: {ask}\n"
        st.download_button("Download visit note", note, "aura-visit-note.txt")
