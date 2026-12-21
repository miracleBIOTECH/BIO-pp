import streamlit as st
import requests

SUPABASE_URL = "https://fhlbtorwwngvkpfywqfi.supabase.co"
SUPABASE_KEY = "sb_publishable_nM9xfvFZU1HfnQXqbV43Ag_pjd0I6ez"

def headers(token=None):
    h = {"apikey": SUPABASE_KEY, "Content-Type": "application/json"}
    h["Authorization"] = f"Bearer {token or SUPABASE_KEY}"
    return h

st.set_page_config(page_title="BIO v20", page_icon="🧬")
st.title("🧬 BIO v20")
st.caption("Real Supabase Database + Login")

if "user" not in st.session_state:
    name = st.text_input("Full name")
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")
    edition = st.selectbox("Edition", ["Public", "Professional", "Institution"])
    col1, col2 = st.columns(2)

    if col1.button("Create Account"):
        r = requests.post(f"{SUPABASE_URL}/auth/v1/signup",
            headers=headers(), json={"email": email, "password": password})
        if r.ok:
            st.success("Account created. Now click Login. Check email if confirmation is required.")
        else:
            st.error(r.text)

    if col2.button("Login"):
        r = requests.post(f"{SUPABASE_URL}/auth/v1/token?grant_type=password",
            headers=headers(), json={"email": email, "password": password})
        if r.ok:
            data = r.json()
            st.session_state.user = data["user"]
            st.session_state.token = data["access_token"]
            requests.post(f"{SUPABASE_URL}/rest/v1/profiles",
                headers={**headers(data["access_token"]), "Prefer": "resolution=merge-duplicates"},
                json={"id": data["user"]["id"], "email": email,
                      "full_name": name, "edition": edition})
            st.rerun()
        else:
            st.error(r.text)
else:
    user = st.session_state.user
    token = st.session_state.token
    st.success(f"Welcome, {user['email']}")
    if st.button("Logout"):
        st.session_state.clear()
        st.rerun()

    st.subheader("Add BIO Record")
    module = st.selectbox("Module", ["Human","Animal","Plant","Microbe","DNA","Sample","Research"])
    rname = st.text_input("Name / Title")
    external_id = st.text_input("External ID e.g. BIO-001")
    details = st.text_area("Details")
    evidence = st.text_area("Evidence / Source")

    if st.button("Save to Supabase"):
        r = requests.post(f"{SUPABASE_URL}/rest/v1/records",
            headers={**headers(token), "Prefer": "return=representation"},
            json={"user_id": user["id"], "module": module, "name": rname,
                  "external_id": external_id, "details": details, "evidence": evidence})
        if r.ok:
            st.success("Record saved to real database ✅")
        else:
            st.error(r.text)

    st.subheader("My Records")
    r = requests.get(f"{SUPABASE_URL}/rest/v1/records?select=*&order=created_at.desc",
        headers=headers(token))
    if r.ok:
        records = r.json()
        if not records:
            st.info("No records yet.")
        for rec in records:
            st.write(f"**{rec.get('name','')}**")
            st.caption(f"{rec.get('module','')} • {rec.get('external_id','')} • {rec.get('created_at','')}")
            st.write(rec.get("details",""))
            st.caption(rec.get("evidence",""))
            if st.button("Delete", key=rec["id"]):
                requests.delete(f"{SUPABASE_URL}/rest/v1/records?id=eq.{rec['id']}",
                    headers=headers(token))
                st.rerun()
            st.divider()
    else:
        st.error(r.text)
