import streamlit as st
import urllib.request
import json

st.set_page_config(page_title="BIO - Real Compound Finder", page_icon="🧬")
st.title("🧬 BIO - Real Compound Finder")
st.write("Type any compound name. BIO will check if it is REAL using PubChem.")

name = st.text_input("Enter compound name", "Paracetamol")

if st.button("Check Compound"):
    try:
        url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{name}/property/MolecularFormula,MolecularWeight,CanonicalSMILES/JSON"
        with urllib.request.urlopen(url) as response:
            data = json.loads(response.read().decode())
        props = data["PropertyTable"]["Properties"][0]
        st.success("✅ REAL COMPOUND FOUND!")
        st.write("**Name:**", name)
        st.write("**Formula:**", props["MolecularFormula"])
        st.write("**Molecular Weight:**", props["MolecularWeight"])
        st.write("**SMILES:**", props["CanonicalSMILES"])
    except Exception:
        st.error("❌ Not found in PubChem. Try another name.")

st.markdown("---")
st.write("Built by Miracle - BIO Project")
