import streamlit as st, urllib.parse, urllib.request, json, re, html, random
import pandas as pd
st.set_page_config(page_title="BIO", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")
if "lib" not in st.session_state: st.session_state.lib=[]
if "history" not in st.session_state: st.session_state.history=[]
if "card" not in st.session_state: st.session_state.card=1
if "show" not in st.session_state: st.session_state.show=False
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/2.8"})
    with urllib.request.urlopen(req,timeout=25) as r: return json.loads(r.read().decode())
def clean(t):
    t=html.unescape(html.unescape(t or ""))
    return re.sub(r"<[^>]+>","",t).strip()
@st.cache_data(ttl=3600)
def pubchem(name):
    s=urllib.parse.quote(name.strip()); props="MolecularFormula,MolecularWeight,XLogP,HBondDonorCount,HBondAcceptorCount,RotatableBondCount,TPSA,SMILES,IUPACName"
    p=get_json(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{s}/property/{props}/JSON")["PropertyTable"]["Properties"][0]
    cid=get_json(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{s}/cids/JSON")["IdentifierList"]["CID"][0]
    return p,cid
def admet(p):
    s=100
    if float(p["MolecularWeight"])>500: s-=20
    if not 0<=float(p.get("XLogP") or 0)<=5: s-=20
    if p["HBondDonorCount"]>5: s-=15
    if p["HBondAcceptorCount"]>10: s-=15
    if float(p.get("TPSA") or 999)>140: s-=15
    if p.get("RotatableBondCount",0)>10: s-=15
    return max(s,0)
def show_compound(name):
    p,cid=pubchem(name); score=admet(p); st.session_state.history.append("Compound: "+name)
    st.success(f"{name} | CID {cid} | ADMET {score}/100")
    st.image(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{cid}/PNG")
    for k,v in p.items(): st.write(k,":",v)
    st.info(f"Explain Simple: {name}, formula {p.get('MolecularFormula')}, ADMET {score}/100. Prediction only.")
    st.download_button("Download Report",f"BIO Report\n{name}\nCID {cid}\nADMET {score}/100\n{p}",f"BIO_{name}.txt")
    st.session_state.lib.append({"name":name,"cid":cid,"formula":p.get("MolecularFormula"),"mw":p["MolecularWeight"],"admet":score})
@st.cache_data(ttl=3600)
def papers(q): return get_json(f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={urllib.parse.quote(q)}&format=json&pageSize=10")["resultList"]["result"]
def show_papers(q):
    st.session_state.history.append("Papers: "+q); res=papers(q)
    if not res: st.warning("No paper found for: "+q); return 0
    for r in res:
        st.subheader(clean(r.get("title"))); st.write(clean(r.get("authorString")),r.get("pubYear",""))
        if r.get("doi"): st.write("https://doi.org/"+r["doi"])
    return len(res)
ANS={
"malaria":{"Pidgin":"Malaria na zazzabin cizon sauro. Plasmodium, mosquito carry am. Test before treatment.","Hausa":"Malaria ita ce zazzabin cizon sauro. Plasmodium ce.","English":"Malaria is caused by Plasmodium, transmitted by mosquitoes.","Yoruba":"Malaria je iba ti efon n tan ka, Plasmodium.","Igbo":"Malaria bu iba nke anwuta na-ebu, Plasmodium."},
"cholera":{"Pidgin":"Cholera na amai da gudawa, Vibrio cholerae. Drink ORS, go hospital.","Hausa":"Cholera amai da gudawa ce, Vibrio cholerae. A sha ORS.","English":"Cholera is severe diarrhoea, Vibrio cholerae. Take ORS.","Yoruba":"Cholera je igbe gbuuru, Vibrio cholerae. Mu ORS.","Igbo":"Cholera bu afo osisa, Vibrio cholerae. Nuo ORS."},
"typhoid":{"Pidgin":"Typhoid from Salmonella typhi. Test for hospital.","Hausa":"Typhoid daga Salmonella typhi ne.","English":"Typhoid is caused by Salmonella typhi.","Yoruba":"Typhoid lati Salmonella typhi.","Igbo":"Typhoid sitere na Salmonella typhi."},
"hepatitis":{"Pidgin":"Hepatitis na liver inflammation. Vaccine dey for B.","Hausa":"Hepatitis kumburin hanta ne.","English":"Hepatitis is liver inflammation.","Yoruba":"Hepatitis je wiwu edo.","Igbo":"Hepatitis bu mbufut imeju."},
"dna":{"Pidgin":"DNA na instruction book. A-T, G-C.","Hausa":"DNA littafin umarni ne. A-T, G-C.","English":"DNA is the instruction book. A-T, G-C.","Yoruba":"DNA je iwe ilana ara. A-T, G-C.","Igbo":"DNA bu akwukwo ntuziaka. A-T, G-C."},
"diabetes":{"Pidgin":"Diabetes na sugar disease.","Hausa":"Diabetes cutar suga ce.","English":"Diabetes is a sugar disease.","Yoruba":"Diabetes je arun suga.","Igbo":"Diabetes bu oria shuga."},
"lassa":{"Pidgin":"Lassa fever from rat.","Hausa":"Zazzabin Lassa daga bera ne.","English":"Lassa fever comes from rats.","Yoruba":"Iba Lassa lati eku ni.","Igbo":"Ahu oku Lassa sitere na oke."},
"cancer":{"Pidgin":"Cancer na cell wey grow without control.","Hausa":"Cancer kwayar halitta ce da ke girma ba tare da iko ba.","English":"Cancer is cells growing without control.","Yoruba":"Cancer je selu ti o n dagba lai si ijanu.","Igbo":"Cancer bu mkpurundu na-eto na-enweghi njikwa."}}
def ask_bio(q,lang):
    q=q.lower()
    for k in ANS:
        if k in q: return ANS[k][lang]
    if "protein" in q or "insulin" in q: return "Insulin control sugar. UniProt P01308, length 110."
    if "quercetin" in q: return "Quercetin for Moringa. C15H10O7, ADMET 100."
    if "curcumin" in q: return "Curcumin na turmeric compound. C21H20O6."
    if "moringa" in q: return "Moringa oleifera, zogale. Quercetin."
    if "neem" in q or "dogonyaro" in q: return "Neem na dogonyaro, Azadirachta indica. Azadirachtin."
    if "admet" in q: return "ADMET: Absorption, Distribution, Metabolism, Excretion, Toxicity."
    if "who" in q and "you" in q: return "Na BIO, Bio Intelligent Oracle. Built in Nigeria, for the World."
    return None
def topic_of(q): return re.sub(r"watin be|wetin be|watin|wetin|explain|what is|tell me about







