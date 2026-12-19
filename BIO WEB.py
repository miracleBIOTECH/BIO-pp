import streamlit as st, urllib.parse, urllib.request, json, re, html, random
import pandas as pd
st.set_page_config(page_title="BIO", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")
if "lib" not in st.session_state: st.session_state.lib=[]
if "history" not in st.session_state: st.session_state.history=[]
if "card" not in st.session_state: st.session_state.card=1
if "feedback" not in st.session_state: st.session_state.feedback=[]
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/3.7"})
    with urllib.request.urlopen(req,timeout=25) as r: return json.loads(r.read().decode())
def clean(t):
    t=html.unescape(html.unescape(t or "")); return re.sub(r"<[^>]+>","",t).strip()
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
    p,cid=pubchem(name); score=admet(p)
    st.success(f"{name} | CID {cid} | ADMET {score}/100"); st.image(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{cid}/PNG")
    for k,v in p.items(): st.write(k,":",v)
    st.session_state.lib.append({"name":name,"cid":cid,"admet":score})
@st.cache_data(ttl=3600)
def papers(q): return get_json(f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={urllib.parse.quote(q)}&format=json&pageSize=10")["resultList"]["result"]
def show_papers(q):
    res=papers(q)
    if not res: st.warning("No paper: "+q); return
    for r in res:
        st.subheader(clean(r.get("title"))); st.write(clean(r.get("authorString")),r.get("pubYear",""))
ANS={
"malaria":{"Pidgin":"Malaria Plasmodium test before treatment.","Hausa":"Malaria sauro.","English":"Malaria Plasmodium.","Yoruba":"Malaria iba.","Igbo":"Malaria iba."},
"dna":{"Pidgin":"DNA A-T G-C.","Hausa":"DNA.","English":"DNA.","Yoruba":"DNA.","Igbo":"DNA."},
"diabetes":{"Pidgin":"Diabetes sugar.","Hausa":"Diabetes suga.","English":"Diabetes sugar.","Yoruba":"Diabetes suga.","Igbo":"Diabetes shuga."},
"hiv":{"Pidgin":"HIV body defence.","Hausa":"HIV garkuwa.","English":"HIV immune.","Yoruba":"HIV agbara.","Igbo":"HIV nchekwa."},
"tuberculosis":{"Pidgin":"TB cough 2 weeks.","Hausa":"TB tari.","English":"TB cough.","Yoruba":"TB iko.","Igbo":"TB ukwara."},
"genotype":{"Pidgin":"AA AS SS.","Hausa":"AA AS SS.","English":"AA AS SS.","Yoruba":"AA AS SS.","Igbo":"AA AS SS."},
"hypertension":{"Pidgin":"Silent killer, BP below 120/80 normal.","Hausa":"Hawan jini.","English":"High BP.","Yoruba":"Eje riru.","Igbo":"Obara mgbali."},
"bmi":{"Pidgin":"BMI normal 18.5-24.9.","Hausa":"BMI 18.5-24.9.","English":"BMI 18.5-24.9.","Yoruba":"BMI 18.5-24.9.","Igbo":"BMI 18.5-24.9."},
"water":{"Pidgin":"33ml per kg, 70kg = 2.3 litres.","Hausa":"Ruwa 33ml/kg.","English":"Water 33ml/kg.","Yoruba":"Omi 33ml/kg.","Igbo":"Mmiri 33ml/kg."}}
def ask_bio(q,lang):
    q=q.lower()
    if " bp" in q: return ANS["hypertension"][lang]
    for k in ANS:
        if k in q: return ANS[k][lang]
    return None
def topic_of(q): return re.sub(r"wetin be|wetin|what is|\?","",q.lower()).strip()
QUIZ1=[("Malaria?",["Bacteria","Plasmodium parasite","Virus","Fungus"],"Plasmodium parasite"),("DNA A?",["G","C","T","A"],"T"),("Quercetin?",["Moringa","Rice","Yam","Maize"],"Moringa"),("Cholera?",["Dehydration","Hair","Blind","Cough"],"Dehydration"),("Insulin?",["Blood sugar","BP","Temp","Breath"],"Blood sugar")]
QUIZ2=[("ADMET A?",["Absorption","Antibody","Atom","Amino"],"Absorption"),("Curcumin?",["Turmeric","Garlic","Neem","Zobo"],"Turmeric"),("Dogonyaro?",["Azadirachta indica","Moringa","Curcuma","Allium"],"Azadirachta indica"),("Insulin ID?",["P01308","P68871","Q9","P04637"],"P01308"),("Artemisinin?",["Malaria","Cholera","Typhoid","Diabetes"],"Malaria")]
QUIZ3=[("Quercetin formula?",["C15H10O7","C21H20O6","C6H12O6","H2O"],"C15H10O7"),("Zobo?",["Hibiscus sabdariffa","Moringa","Neem","Turmeric"],"Hibiscus sabdariffa"),("DNA G?",["C","A","T","G"],"C"),("Vibrio?",["Cholera","Malaria","Typhoid","Lassa"],"Cholera"),("MW?",["500","100","1000","50"],"500")]
QUIZ4=[("AS+AS?",["AA","SS sickle cell","None","AB"],"SS sickle cell"),("TB weeks?",["2 weeks","2 days","6 months","1 year"],"2 weeks"),("HIV?",["Bone","Hair","Body defence / immune system","Teeth"],"Body defence / immune system"),("Ulcer?",["Plasmodium","H. pylori","Vibrio","Salmonella"],"H. pylori"),("Hypertension?",["Silent killer","Sugar","Cough","Rat"],"Silent killer")]
QUIZ5=[("BMI normal range na?",["10-15","18.5-24.9","30-35","40-45"],"18.5-24.9"),("BP normal na below?",["140/90","120/80","180/120","160/100"],"120/80"),("70kg person water per day about?",["0.5 litres","1 litre","2.3 litres","10 litres"],"2.3 litres"),("One sachet water na?",["10cl","50cl","1 litre","5 litres"],"50cl"),("BMI 22.9 na?",["Underweight","Normal","Overweight","Obesity"],"Normal")]
CODON={"ATG":"M","GCC":"A","ATT":"I","GTA":"V","GGG":"G","TAA":"*"}
PLANTS=[["Vernonia amygdalina","Bitter leaf","Vernodalin"],["Azadirachta indica","Neem","Azadirachtin"],["Curcuma longa","Turmeric","Curcumin"],["Moringa oleifera","Moringa","Quercetin"],["Hibiscus sabdariffa","Zobo","Cyanidin"]]
menu=st.sidebar.selectbox("Menu",["Dashboard","About BIO","Share BIO","Feedback","Ask BIO","Quiz","Flashcards","BMI Calculator","BP Checker","Water Calculator","Compound","Compare","Protein","DNA","Papers","African Plants","Library","Health"])
if menu=="Dashboard":
    a,b,c=st.columns(3); a.metric("Saved",len(st.session_state.lib)); b.metric("History",len(st.session_state.history)); c.metric("Version","3.7")
    st.success("BIO v3.7 Quiz Level 5 don land. https://miracle-bio-app.streamlit.app/")
elif menu=="About BIO": st.success("Built in Nigeria. Quiz Level 1-5, BMI, BP, Water")
elif menu=="Share BIO":
    msg="BIO v3.7 Quiz Level 1-5 + BMI BP Water\nhttps://miracle-bio-app.streamlit.app/"; st.code(msg); st.write("https://wa.me/?text="+urllib.parse.quote(msg))
elif menu=="Feedback":
    name=st.text_input("Name","My King"); rating=st.slider("Rate",1,5,5)
    if st.button("Submit Feedback"): st.success("Thank you "+name); st.balloons()
elif menu=="Ask BIO":
    lang=st.selectbox("Language",["Pidgin","Hausa","English","Yoruba","Igbo"]); q=st.text_input("Question","wetin be BMI")
    if st.button("Ask"):
        ans=ask_bio(q,lang)
        if ans: st.success(ans); show_papers(topic_of(q)+" Nigeria")
        else: show_papers(topic_of(q))
elif menu=="Quiz":
    st.header("BIO Quiz"); name=st.text_input("Name","My King")
    level=st.selectbox("Level",["Level 1","Level 2","Level 3","Level 4","Level 5"])
    QUIZ={"Level 1":QUIZ1,"Level 2":QUIZ2,"Level 3":QUIZ3,"Level 4":QUIZ4,"Level 5":QUIZ5}[level]
    with st.form("quiz"):
        picks=[st.radio(f"{i+1}. {q}",o,key=f"{level}{i}") for i,(q,o,a) in enumerate(QUIZ)]; done=st.form_submit_button("Submit Quiz")
    if done:
        score=sum(p==a for p,(q,o,a) in zip(picks,QUIZ)); st.success(f"{name} Score: {score}/5 = {score*2}/10 ({level})")
        for p,(q,o,a) in zip(picks,QUIZ): st.write(("Correct: " if p==a else "Wrong: ")+q+" Answer: "+a)
        if score==5: st.balloons()
        cert=f"BIO CERTIFICATE\n{name} {score}/5 {level}"; st.code(cert); st.download_button("Download Certificate",cert,"BIO_Certificate.txt")
elif menu=="Flashcards":
    i=st.session_state.card%len(PLANTS); st.subheader(PLANTS[i][1])
    if st.button("Show Answer"): st.success(PLANTS[i][0]+" | "+PLANTS[i][2])
    if st.button("Next Card"): st.session_state.card+=1; st.rerun()
elif menu=="BMI Calculator":
    w=st.number_input("Weight (kg)",30.0,200.0,70.0); h=st.number_input("Height (m)",1.0,2.5,1.75)
    if st.button("Calculate BMI"):
        bmi=w/(h*h); st.success(f"BMI: {bmi:.1f} - {'Normal' if 18.5<=bmi<25 else 'Check'}")
elif menu=="BP Checker":
    st.info("110/70 normal, below 120/80"); sys=st.number_input("Systolic",70,250,110); dia=st.number_input("Diastolic",40,150,70)
    if st.button("Check BP"):
        cat="Crisis" if sys>=180 or dia>=120 else "High Stage 2" if sys>=140 or dia>=90 else "High Stage 1" if sys>=130 or dia>=80 else "Elevated" if sys>=120 else "Normal"
        st.success(f"BP: {sys}/{dia} - {cat}")
elif menu=="Water Calculator":
    w=st.number_input("Weight (kg)",30.0,200.0,70.0); hot=st.checkbox("Hot / exercise?")
    if st.button("Calculate Water"):
        litres=w*33/1000+(0.5 if hot else 0); st.success(f"Water: {litres:.1f} litres per day"); st.info(f"{litres/0.5:.1f} sachets or {litres/0.75:.1f} bottles")
elif menu=="Compound":
    name=st.text_input("Compound","Quercetin")
    if st.button("Search"): show_compound(name)
elif menu=="Compare":
    a=st.text_input("A","Quercetin"); b=st.text_input("B","Curcumin")
    if st.button("Compare"): st.dataframe(pd.DataFrame([{"Name":n,"ADMET":admet(pubchem(n)[0])} for n in [a,b]]))
elif menu=="Protein":
    q=st.text_input("Protein","Insulin human")
    if st.button("Search"):
        url=f"https://rest.uniprot.org/uniprotkb/search?query={urllib.parse.quote(q)}&size=5&format=json&fields=accession,sequence"
        for r in get_json(url)["results"]: st.subheader(r["primaryAccession"]); st.code(r.get("sequence",{}).get("value",""))
elif menu=="DNA":
    dna=st.text_area("DNA","ATGGCCATT")
    if st.button("Analyze"): st.write("Length",len(dna))
elif menu=="Papers":
    q=st.text_input("Topic","malaria Nigeria")
    if st.button("Search"): show_papers(q)
elif menu=="African Plants": st.dataframe(pd.DataFrame(PLANTS,columns=["Plant","Common","Compound"]))
elif menu=="Library": st.dataframe(pd.DataFrame(st.session_state.lib)) if st.session_state.lib else st.info("Empty")
else: st.write("BMI 18.5-24.9 BP below 120/80 Water 2.3L for 70kg")
