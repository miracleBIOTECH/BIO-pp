import streamlit as st, urllib.parse, urllib.request, json, re, html, datetime
import pandas as pd
st.set_page_config(page_title="BIO v4.3", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")
TIPS=["Test malaria first.","70kg water 2.3 litres.","BP below 120/80.","Sleep 7-9 hours.","Know genotype AA AS SS.","Know blood group.","Fasting sugar below 100 normal."]
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/4.3"})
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
ANS={"malaria":"Malaria test first.","genotype":"AA AS SS.","blood":"O- universal donor.","diabetes":"Fasting sugar below 100 normal. Try Sugar Checker.","sugar":"Fasting below 100 mg/dL normal.","hypertension":"BP below 120/80.","bmi":"BMI 18.5-24.9.","water":"70kg=2.3 litres."}
QUIZ1=[("Malaria?",["Bacteria","Plasmodium parasite","Virus","Fungus"],"Plasmodium parasite"),("DNA A?",["G","C","T","A"],"T"),("Quercetin?",["Moringa","Rice","Yam","Maize"],"Moringa"),("Cholera?",["Dehydration","Hair","Blind","Cough"],"Dehydration"),("Insulin?",["Blood sugar","BP","Temp","Breath"],"Blood sugar")]
QUIZ5=[("BMI?",["10-15","18.5-24.9","30-35","40-45"],"18.5-24.9"),("BP?",["140/90","120/80","180/120","160/100"],"120/80"),("Fasting sugar normal below?",["200","100 mg/dL","300","50"],"100 mg/dL"),("O-?",["Universal donor","No","Only AB","Only O+"],"Universal donor"),("70kg water?",["0.5","1","2.3 litres","10"],"2.3 litres")]
PLANTS=[["Moringa oleifera","Moringa","Quercetin"],["Azadirachta indica","Neem","Azadirachtin"],["Curcuma longa","Turmeric","Curcumin"],["Hibiscus sabdariffa","Zobo","Cyanidin"]]
RECEIVE={"O-":["O-"],"O+":["O-","O+"],"A-":["O-","A-"],"A+":["O-","O+","A-","A+"],"B-":["O-","B-"],"B+":["O-","O+","B-","B+"],"AB-":["O-","A-","B-","AB-"],"AB+":["O-","O+","A-","A+","B-","B+","AB-","AB+"]}
menu=st.sidebar.selectbox("Menu",["Dashboard","Sugar Checker","Blood Group Checker","Genotype Checker","Health Score","Share BIO","Ask BIO","Quiz","BMI Calculator","BP Checker","Water Calculator","Compound","Compare","Protein","Papers","African Plants","Feedback","About BIO"])
if menu=="Dashboard":
    st.success("BIO v4.3 Sugar Checker don land!")
    st.info("Daily Health Tip: "+TIPS[datetime.date.today().timetuple().tm_yday%len(TIPS)])
    a,b,c,d=st.columns(4); a.metric("Sugar","mg/dL"); b.metric("Genotype","AA AS SS"); c.metric("Blood","O- to AB+"); d.metric("Version","4.3")
    st.code("https://miracle-bio-app.streamlit.app/")
elif menu=="Sugar Checker":
    st.header("Sugar / Diabetes Checker")
    st.info("Fasting = no food 8 hours. Education only, no be diagnosis.")
    test=st.selectbox("Test Type",["Fasting","Random / Anytime","2 Hours After Food"])
    unit=st.selectbox("Unit",["mg/dL","mmol/L"])
    value=st.number_input("Sugar Value",1.0,600.0,90.0 if unit=="mg/dL" else 5.0)
    if st.button("Check Sugar"):
        mg=value if unit=="mg/dL" else value*18.018
        mmol=mg/18.018
        if test=="Fasting":
            result="Normal" if mg<100 else "Prediabetes range" if mg<126 else "Diabetes range"
        else:
            result="Normal range" if mg<140 else "High / Prediabetes range" if mg<200 else "Diabetes range"
        st.success(f"{test} Sugar: {mg:.0f} mg/dL = {mmol:.1f} mmol/L")
        a,b=st.columns(2); a.metric("Result",result); b.metric("mmol/L",f"{mmol:.1f}")
        if "Normal" in result: st.info("Sugar balance well My King. Continue waka, reduce soft drink small.")
        elif "Prediabetes" in result or "High" in result: st.warning("Sugar don dey rise. Reduce sugar/soft drink, waka 30 min, repeat test, see doctor.")
        else: st.error("Diabetes range. Repeat fasting test for hospital, see doctor soon. No panic, early care dey help.")
        if mg<70: st.warning("Below 70 na low sugar hypoglycemia. If you dey shake/sweat, take fast sugar and seek care.")
        df=pd.DataFrame({"Level mg/dL":[70,100,126,200],"Meaning":["Low below","Normal fasting below","Diabetes fasting from","Random diabetes from"]})
        st.dataframe(df)
        msg=f"BIO Sugar {test}: {mg:.0f} mg/dL ({mmol:.1f} mmol/L) {result}\nhttps://miracle-bio-app.streamlit.app/"
        st.code(msg); st.write("Share: https://wa.me/?text="+urllib.parse.quote(msg))
        st.download_button("Download Sugar Result",msg,"BIO_Sugar.txt")
elif menu=="Blood Group Checker":
    group=st.selectbox("Blood Group",list(RECEIVE.keys()),index=1)
    if st.button("Check Blood Group"):
        receive=RECEIVE[group]; give=[g for g in RECEIVE if group in RECEIVE[g]]
        st.success(f"{group} Receive: {', '.join(receive)} | Give: {', '.join(give)}")
elif menu=="Genotype Checker":
    father=st.selectbox("Father",["AA","AS","SS"],index=1); mother=st.selectbox("Mother",["AA","AS","SS"],index=1)
    if st.button("Check Genotype"):
        combos=["".join(sorted(a+b)) for a in father for b in mother]; counts={g:combos.count(g)*25 for g in ["AA","AS","SS"]}
        a,b,c=st.columns(3); a.metric("AA",f"{counts['AA']}%"); b.metric("AS",f"{counts['AS']}%"); c.metric("SS",f"{counts['SS']}%")
        st.bar_chart(pd.DataFrame({"Chance %":[counts["AA"],counts["AS"],counts["SS"]]},index=["AA","AS","SS"]))
elif menu=="Health Score":
    weight=st.number_input("Weight (kg)",30.0,200.0,70.0); height=st.number_input("Height (m)",1.0,2.5,1.75)
    sys=st.number_input("Systolic",70,250,110); dia=st.number_input("Diastolic",40,150,70)
    water=st.number_input("Water litres",0.0,10.0,2.3); sleep=st.number_input("Sleep hours",0.0,16.0,8.0)
    if st.button("Calculate Health Score"):
        bmi=weight/(height*height); total=(25 if 18.5<=bmi<25 else 10)+(25 if sys<120 and dia<80 else 10)+round(min(water/(weight*33/1000),1)*25)+(25 if 7<=sleep<=9 else 10)
        st.success(f"Health Score: {total}/100"); st.progress(total/100)
        if total>=85: st.balloons()
elif menu=="Share BIO":
    msg="BIO v4.3 Sugar + Blood + Genotype\nhttps://miracle-bio-app.streamlit.app/"; st.code(msg); st.write("https://wa.me/?text="+urllib.parse.quote(msg))
elif menu=="Ask BIO":
    lang=st.selectbox("Language",["Pidgin","Hausa","English","Yoruba","Igbo"]); q=st.text_input("Question","wetin be diabetes")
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
    if st.button("Calculate Water"): st.success(f"{w*33/1000:.1f} litres")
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
    q=st.text_input("Topic","diabetes Nigeria")
    if st.button("Search"): show_papers(q)
elif menu=="African Plants": st.dataframe(pd.DataFrame(PLANTS,columns=["Plant","Common","Compound"]))
elif menu=="Feedback":
    name=st.text_input("Name","My King")
    if st.button("Submit Feedback"): st.success("Thank you "+name); st.balloons()
else: st.success("BIO v4.3 Built in Nigeria, for the World")
