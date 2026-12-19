import streamlit as st, urllib.parse, urllib.request, json, re, html, datetime
import pandas as pd
st.set_page_config(page_title="BIO v4.0", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")
if "lib" not in st.session_state: st.session_state.lib=[]
if "history" not in st.session_state: st.session_state.history=[]
if "card" not in st.session_state: st.session_state.card=1
TIPS=["Test for malaria before treatment, no guess.","Drink water small small: 70kg about 2.3 litres/day.","BP normal na below 120/80. Check am regular.","Sleep 7-9 hours, body dey repair for night.","Know your genotype AA AS SS before marriage.","Cough 2 weeks? Test for TB.","Wash hand, cholera dey fear soap.","BMI normal 18.5-24.9.","Reduce salt, hypertension na silent killer.","Moringa zogale get quercetin.","Sachet water na 50cl, 4.6 sachets = 2.3 litres.","Exercise waka 30 minutes help heart.","Diabetes: check sugar, reduce soft drink.","Ulcer fit be H. pylori, see doctor."]
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/4.0"})
    with urllib.request.urlopen(req,timeout=25) as r: return json.loads(r.read().decode())
def clean(t): return re.sub(r"<[^>]+>","",html.unescape(t or "")).strip()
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
    return max(s,0)
def show_compound(name):
    p,cid=pubchem(name); st.success(f"{name} CID {cid} ADMET {admet(p)}/100"); st.image(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{cid}/PNG")
    for k,v in p.items(): st.write(k,":",v)
    st.session_state.lib.append({"name":name,"cid":cid,"admet":admet(p)})
@st.cache_data(ttl=3600)
def papers(q): return get_json(f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={urllib.parse.quote(q)}&format=json&pageSize=10")["resultList"]["result"]
def show_papers(q):
    for r in papers(q): st.subheader(clean(r.get("title"))); st.write(clean(r.get("authorString")),r.get("pubYear",""))
ANS={"malaria":"Malaria Plasmodium test before treatment.","dna":"DNA A-T G-C.","diabetes":"Diabetes sugar.","hiv":"HIV body defence.","tuberculosis":"TB cough 2 weeks.","genotype":"AA AS SS.","hypertension":"Silent killer BP below 120/80.","bmi":"BMI normal 18.5-24.9.","water":"33ml/kg 70kg=2.3 litres.","sleep":"Sleep 7-9 hours."}
def ask_bio(q):
    q=q.lower()
    if " bp" in q: return ANS["hypertension"]
    for k in ANS:
        if k in q: return ANS[k]
    return None
QUIZ1=[("Malaria?",["Bacteria","Plasmodium parasite","Virus","Fungus"],"Plasmodium parasite"),("DNA A?",["G","C","T","A"],"T"),("Quercetin?",["Moringa","Rice","Yam","Maize"],"Moringa"),("Cholera?",["Dehydration","Hair","Blind","Cough"],"Dehydration"),("Insulin?",["Blood sugar","BP","Temp","Breath"],"Blood sugar")]
QUIZ2=[("ADMET A?",["Absorption","Antibody","Atom","Amino"],"Absorption"),("Curcumin?",["Turmeric","Garlic","Neem","Zobo"],"Turmeric"),("Dogonyaro?",["Azadirachta indica","Moringa","Curcuma","Allium"],"Azadirachta indica"),("Insulin ID?",["P01308","P68871","Q9","P04637"],"P01308"),("Artemisinin?",["Malaria","Cholera","Typhoid","Diabetes"],"Malaria")]
QUIZ3=[("Quercetin formula?",["C15H10O7","C21H20O6","C6H12O6","H2O"],"C15H10O7"),("Zobo?",["Hibiscus sabdariffa","Moringa","Neem","Turmeric"],"Hibiscus sabdariffa"),("DNA G?",["C","A","T","G"],"C"),("Vibrio?",["Cholera","Malaria","Typhoid","Lassa"],"Cholera"),("MW?",["500","100","1000","50"],"500")]
QUIZ4=[("AS+AS?",["AA","SS sickle cell","None","AB"],"SS sickle cell"),("TB weeks?",["2 weeks","2 days","6 months","1 year"],"2 weeks"),("HIV?",["Bone","Hair","Body defence / immune system","Teeth"],"Body defence / immune system"),("Ulcer?",["Plasmodium","H. pylori","Vibrio","Salmonella"],"H. pylori"),("Hypertension?",["Silent killer","Sugar","Cough","Rat"],"Silent killer")]
QUIZ5=[("BMI normal?",["10-15","18.5-24.9","30-35","40-45"],"18.5-24.9"),("BP normal below?",["140/90","120/80","180/120","160/100"],"120/80"),("70kg water?",["0.5 litres","1 litre","2.3 litres","10 litres"],"2.3 litres"),("Sachet water?",["10cl","50cl","1 litre","5 litres"],"50cl"),("BMI 22.9?",["Underweight","Normal","Overweight","Obesity"],"Normal")]
PLANTS=[["Vernonia amygdalina","Bitter leaf","Vernodalin"],["Azadirachta indica","Neem","Azadirachtin"],["Curcuma longa","Turmeric","Curcumin"],["Moringa oleifera","Moringa","Quercetin"],["Hibiscus sabdariffa","Zobo","Cyanidin"]]
menu=st.sidebar.selectbox("Menu",["Dashboard","Health Score","About BIO","Share BIO","Feedback","Ask BIO","Quiz","Flashcards","BMI Calculator","BP Checker","Water Calculator","Compound","Compare","Protein","DNA","Papers","African Plants","Library","Health"])
if menu=="Dashboard":
    st.success("BIO v4.0 LAUNCH - Built in Nigeria, for the World!")
    tip=TIPS[datetime.date.today().timetuple().tm_yday%len(TIPS)]
    st.info("Daily Health Tip: "+tip)
    a,b,c,d=st.columns(4); a.metric("Ask BIO","Pidgin+4"); b.metric("Quiz","Level 1-5"); c.metric("Health Score","/100"); d.metric("Version","4.0")
    st.write("Use Menu left: **Ask BIO** question, **Quiz** test yourself, **Health Score** check body, **Compound** search quercetin")
    st.code("https://miracle-bio-app.streamlit.app/")
    if st.button("Celebrate v4.0"): st.balloons()
elif menu=="Health Score":
    st.header("Daily Health Score")
    weight=st.number_input("Weight (kg)",30.0,200.0,70.0); height=st.number_input("Height (m)",1.0,2.5,1.75)
    sys=st.number_input("Systolic BP",70,250,110); dia=st.number_input("Diastolic BP",40,150,70)
    water=st.number_input("Water today (litres)",0.0,10.0,2.3); sleep=st.number_input("Sleep (hours)",0.0,16.0,8.0)
    if st.button("Calculate Health Score"):
        bmi=weight/(height*height); bmi_s=25 if 18.5<=bmi<25 else 15 if bmi<30 else 5
        bp_s=25 if sys<120 and dia<80 else 20 if sys<130 and dia<80 else 10 if sys<140 and dia<90 else 5
        water_s=round(min(water/(weight*33/1000),1)*25); sleep_s=25 if 7<=sleep<=9 else 15 if 6<=sleep<=10 else 5
        total=bmi_s+bp_s+water_s+sleep_s
        st.success(f"Health Score: {total}/100"); st.progress(total/100)
        a,b,c,d=st.columns(4); a.metric("BMI",f"{bmi:.1f}",f"{bmi_s}/25"); b.metric("BP",f"{sys}/{dia}",f"{bp_s}/25"); c.metric("Water",f"{water}L",f"{water_s}/25"); d.metric("Sleep",f"{sleep}h",f"{sleep_s}/25")
        st.info("My King your body balance well!" if total>=85 else "Take care small small My King.")
        if total>=85: st.balloons()
        msg=f"My BIO Health Score na {total}/100! BMI {bmi:.1f} BP {sys}/{dia}\nCheck your own: https://miracle-bio-app.streamlit.app/"
        st.code(msg); st.write("Share for WhatsApp: https://wa.me/?text="+urllib.parse.quote(msg))
        st.download_button("Download Health Score",msg,"BIO_HealthScore.txt")
elif menu=="About BIO": st.success("BIO v4.0 Built in Nigeria. Ask, Quiz 1-5, Health Score, ADMET")
elif menu=="Share BIO":
    msg="BIO v4.0 Ask Pidgin + Quiz + Health Score /100\nhttps://miracle-bio-app.streamlit.app/"; st.code(msg); st.write("https://wa.me/?text="+urllib.parse.quote(msg))
elif menu=="Feedback":
    name=st.text_input("Name","My King"); rating=st.slider("Rate BIO v4.0",1,5,5)
    if st.button("Submit Feedback"): st.success(f"Thank you {name} {rating}/5"); st.balloons()
elif menu=="Ask BIO":
    lang=st.selectbox("Language",["Pidgin","Hausa","English","Yoruba","Igbo"]); q=st.text_input("Question","wetin be malaria")
    if st.button("Ask"):
        ans=ask_bio(q); st.success(ans) if ans else show_papers(q)
elif menu=="Quiz":
    name=st.text_input("Name","My King"); level=st.selectbox("Level",["Level 1","Level 2","Level 3","Level 4","Level 5"])
    QUIZ={"Level 1":QUIZ1,"Level 2":QUIZ2,"Level 3":QUIZ3,"Level 4":QUIZ4,"Level 5":QUIZ5}[level]
    with st.form("quiz"):
        picks=[st.radio(f"{i+1}. {q}",o,key=f"{level}{i}") for i,(q,o,a) in enumerate(QUIZ)]; done=st.form_submit_button("Submit Quiz")
    if done:
        score=sum(p==a for p,(q,o,a) in zip(picks,QUIZ)); st.success(f"{name} {score}/5 {level}")
        if score==5: st.balloons()
elif menu=="Flashcards":
    i=st.session_state.card%len(PLANTS); st.subheader(PLANTS[i][1])
    if st.button("Show Answer"): st.success(PLANTS[i][0])
    if st.button("Next Card"): st.session_state.card+=1; st.rerun()
elif menu=="BMI Calculator":
    w=st.number_input("Weight (kg)",30.0,200.0,70.0); h=st.number_input("Height (m)",1.0,2.5,1.75)
    if st.button("Calculate BMI"): st.success(f"BMI {w/(h*h):.1f}")
elif menu=="BP Checker":
    sys=st.number_input("Systolic",70,250,110); dia=st.number_input("Diastolic",40,150,70)
    if st.button("Check BP"): st.success(f"BP {sys}/{dia} {'Normal' if sys<120 and dia<80 else 'Check'}")
elif menu=="Water Calculator":
    w=st.number_input("Weight (kg)",30.0,200.0,70.0)
    if st.button("Calculate Water"): st.success(f"{w*33/1000:.1f} litres = {w*33/1000/0.5:.1f} sachets")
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
    if st.button("Analyze"): st.write(len(dna))
elif menu=="Papers":
    q=st.text_input("Topic","malaria Nigeria")
    if st.button("Search"): show_papers(q)
elif menu=="African Plants": st.dataframe(pd.DataFrame(PLANTS,columns=["Plant","Common","Compound"]))
elif menu=="Library": st.dataframe(pd.DataFrame(st.session_state.lib)) if st.session_state.lib else st.info("Empty")
else: st.write(TIPS[0])
