import streamlit as st, urllib.parse, urllib.request, json, re, html, datetime
import pandas as pd
st.set_page_config(page_title="BIO v4.1", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")
if "lib" not in st.session_state: st.session_state.lib=[]
if "card" not in st.session_state: st.session_state.card=1
TIPS=["Test malaria before treatment.","70kg water 2.3 litres/day.","BP below 120/80 normal.","Sleep 7-9 hours.","Know genotype AA AS SS.","Cough 2 weeks test TB.","Wash hand cholera.","BMI 18.5-24.9 normal."]
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/4.1"})
    with urllib.request.urlopen(req,timeout=25) as r: return json.loads(r.read().decode())
def clean(t): return re.sub(r"<[^>]+>","",html.unescape(t or "")).strip()
@st.cache_data(ttl=3600)
def pubchem(name):
    s=urllib.parse.quote(name.strip()); props="MolecularFormula,MolecularWeight,XLogP,HBondDonorCount,HBondAcceptorCount,TPSA,SMILES,IUPACName"
    p=get_json(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{s}/property/{props}/JSON")["PropertyTable"]["Properties"][0]
    cid=get_json(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{s}/cids/JSON")["IdentifierList"]["CID"][0]
    return p,cid
def admet(p):
    s=100
    if float(p["MolecularWeight"])>500: s-=20
    if not 0<=float(p.get("XLogP") or 0)<=5: s-=20
    if p["HBondDonorCount"]>5: s-=15
    if p["HBondAcceptorCount"]>10: s-=15
    return max(s,0)
def show_compound(name):
    p,cid=pubchem(name); st.success(f"{name} CID {cid} ADMET {admet(p)}/100"); st.image(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{cid}/PNG")
    for k,v in p.items(): st.write(k,":",v)
@st.cache_data(ttl=3600)
def papers(q): return get_json(f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={urllib.parse.quote(q)}&format=json&pageSize=10")["resultList"]["result"]
def show_papers(q):
    for r in papers(q): st.subheader(clean(r.get("title"))); st.write(clean(r.get("authorString")),r.get("pubYear",""))
ANS={"malaria":"Malaria Plasmodium test first.","dna":"DNA A-T G-C.","diabetes":"Diabetes sugar.","hiv":"HIV body defence.","tuberculosis":"TB cough 2 weeks.","genotype":"AA AS SS. Try Genotype Checker for menu.","hypertension":"BP below 120/80.","bmi":"BMI 18.5-24.9.","water":"70kg=2.3 litres.","sleep":"Sleep 7-9 hours."}
QUIZ5=[("BMI normal?",["10-15","18.5-24.9","30-35","40-45"],"18.5-24.9"),("BP below?",["140/90","120/80","180/120","160/100"],"120/80"),("70kg water?",["0.5 litres","1 litre","2.3 litres","10 litres"],"2.3 litres"),("Sachet?",["10cl","50cl","1 litre","5 litres"],"50cl"),("BMI 22.9?",["Underweight","Normal","Overweight","Obesity"],"Normal")]
QUIZ1=[("Malaria?",["Bacteria","Plasmodium parasite","Virus","Fungus"],"Plasmodium parasite"),("DNA A?",["G","C","T","A"],"T"),("Quercetin?",["Moringa","Rice","Yam","Maize"],"Moringa"),("Cholera?",["Dehydration","Hair","Blind","Cough"],"Dehydration"),("Insulin?",["Blood sugar","BP","Temp","Breath"],"Blood sugar")]
PLANTS=[["Moringa oleifera","Moringa","Quercetin"],["Azadirachta indica","Neem","Azadirachtin"],["Curcuma longa","Turmeric","Curcumin"],["Hibiscus sabdariffa","Zobo","Cyanidin"]]
menu=st.sidebar.selectbox("Menu",["Dashboard","Genotype Checker","Health Score","Share BIO","Ask BIO","Quiz","BMI Calculator","BP Checker","Water Calculator","Compound","Compare","Protein","Papers","African Plants","Feedback","About BIO"])
if menu=="Dashboard":
    st.success("BIO v4.1 Genotype Checker don land!")
    st.info("Daily Health Tip: "+TIPS[datetime.date.today().timetuple().tm_yday%len(TIPS)])
    a,b,c,d=st.columns(4); a.metric("Ask BIO","Pidgin+4"); b.metric("Quiz","Level 1-5"); c.metric("Health Score","/100"); d.metric("Version","4.1")
    st.code("https://miracle-bio-app.streamlit.app/")
elif menu=="Genotype Checker":
    st.header("Genotype Checker - AA AS SS")
    st.info("Example: AS + AS fit born SS. Check before marriage, talk to doctor/counsellor.")
    father=st.selectbox("Father Genotype",["AA","AS","SS"],index=1)
    mother=st.selectbox("Mother Genotype",["AA","AS","SS"],index=1)
    if st.button("Check Genotype"):
        combos=[]
        for a in father:
            for b in mother:
                combos.append("".join(sorted(a+b)))
        counts={g:combos.count(g)*25 for g in ["AA","AS","SS"]}
        st.success(f"{father} + {mother} pikin chance:")
        a,b,c=st.columns(3); a.metric("AA",f"{counts['AA']}%"); b.metric("AS",f"{counts['AS']}%"); c.metric("SS",f"{counts['SS']}%")
        df=pd.DataFrame({"Genotype":["AA","AS","SS"],"Chance %":[counts["AA"],counts["AS"],counts["SS"]]})
        st.bar_chart(df.set_index("Genotype"))
        if counts["SS"]>0: st.warning(f"SS chance {counts['SS']}% for every pikin. No fear, get genetic counselling before decision My King.")
        else: st.info("No SS chance for this combination. Still confirm genotype for hospital lab.")
        st.write("Punnett combinations:",", ".join(combos))
        msg=f"BIO Genotype {father}+{mother}: AA {counts['AA']}% AS {counts['AS']}% SS {counts['SS']}%\nhttps://miracle-bio-app.streamlit.app/"
        st.code(msg); st.write("Share: https://wa.me/?text="+urllib.parse.quote(msg))
        st.download_button("Download Genotype Result",msg,"BIO_Genotype.txt")
elif menu=="Health Score":
    weight=st.number_input("Weight (kg)",30.0,200.0,70.0); height=st.number_input("Height (m)",1.0,2.5,1.75)
    sys=st.number_input("Systolic",70,250,110); dia=st.number_input("Diastolic",40,150,70)
    water=st.number_input("Water litres",0.0,10.0,2.3); sleep=st.number_input("Sleep hours",0.0,16.0,8.0)
    if st.button("Calculate Health Score"):
        bmi=weight/(height*height); total=(25 if 18.5<=bmi<25 else 10)+(25 if sys<120 and dia<80 else 10)+round(min(water/(weight*33/1000),1)*25)+(25 if 7<=sleep<=9 else 10)
        st.success(f"Health Score: {total}/100"); st.progress(total/100)
        if total>=85: st.balloons()
elif menu=="Share BIO":
    msg="BIO v4.1 Genotype Checker + Health Score\nhttps://miracle-bio-app.streamlit.app/"; st.code(msg); st.write("https://wa.me/?text="+urllib.parse.quote(msg))
elif menu=="Ask BIO":
    lang=st.selectbox("Language",["Pidgin","Hausa","English","Yoruba","Igbo"]); q=st.text_input("Question","wetin be genotype")
    if st.button("Ask"):
        ans=next((v for k,v in ANS.items() if k in q.lower()),None); st.success(ans) if ans else show_papers(q)
elif menu=="Quiz":
    name=st.text_input("Name","My King"); level=st.selectbox("Level",["Level 1","Level 5"]); QUIZ=QUIZ1 if level=="Level 1" else QUIZ5
    with st.form("quiz"):
        picks=[st.radio(f"{i+1}. {q}",o,key=i) for i,(q,o,a) in enumerate(QUIZ)]; done=st.form_submit_button("Submit Quiz")
    if done:
        score=sum(p==a for p,(q,o,a) in zip(picks,QUIZ)); st.success(f"{name} {score}/5")
        if score==5: st.balloons()
elif menu=="BMI Calculator":
    w=st.number_input("Weight",30.0,200.0,70.0); h=st.number_input("Height",1.0,2.5,1.75)
    if st.button("Calculate BMI"): st.success(f"BMI {w/(h*h):.1f}")
elif menu=="BP Checker":
    sys=st.number_input("Systolic",70,250,110); dia=st.number_input("Diastolic",40,150,70)
    if st.button("Check BP"): st.success(f"{sys}/{dia} {'Normal' if sys<120 and dia<80 else 'Check'}")
elif menu=="Water Calculator":
    w=st.number_input("Weight",30.0,200.0,70.0)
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
elif menu=="Papers":
    q=st.text_input("Topic","sickle cell Nigeria")
    if st.button("Search"): show_papers(q)
elif menu=="African Plants": st.dataframe(pd.DataFrame(PLANTS,columns=["Plant","Common","Compound"]))
elif menu=="Feedback":
    name=st.text_input("Name","My King")
    if st.button("Submit Feedback"): st.success("Thank you "+name); st.balloons()
else: st.success("BIO v4.1 Built in Nigeria, for the World")
