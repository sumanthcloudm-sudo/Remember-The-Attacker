import streamlit as st

st.title("Streamlit Form Test")

with st.form("test_form"):
    name = st.text_input("Enter your name")
    amount = st.number_input("Enter amount", min_value=1)
    submitted = st.form_submit_button("Submit")

if submitted:
    st.success(f"Hello {name}! Amount: {amount}")
