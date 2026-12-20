import streamlit as st, urllib.parse, urllib.request, json, re, html, datetime
import pandas as pd
st.set_page_config(page_title="BIO v4.5", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")
TIPS=["Antenatal early save mama pikin.","Fever 38C test malaria.","Fasting sugar below 100.","BP below 120/80.","Know genotype AA AS SS.","Sleep under mosquito net.","70kg water 2.3 litres."]
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/4.5"})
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
ANS={"pregnancy":"Due date LMP + 280 days. Antenatal early.","malaria":"Fever test malaria.","fever":"38C fever.","genotype":"AA AS SS.","blood":"O- universal donor.","diabetes":"Fasting sugar below 100.","hypertension":"BP below 120/80."}
QUIZ1=[("Malaria?",["Bacteria","Plasmodium parasite","Virus","Fungus"],"Plasmodium parasite"),("DNA A?",["G","C","T","A"],"T"),("Quercetin?",["Moringa","Rice","Yam","Maize"],"Moringa"),("Cholera?",["Dehydration","Hair","Blind","Cough"],"Dehydration"),("Insulin?",["Blood sugar","BP","Temp","Breath"],"Blood sugar")]
QUIZ5=[("Pregnancy weeks?",["20","40 weeks","10","60"],"40 weeks"),("Fever?",["36C","38C","35C","40C only"],"38C"),("Fasting sugar?",["200","100 mg/dL","300","50"],"100 mg/dL"),("O-?",["Universal donor","No","Only AB","Only O+"],"Universal donor"),("BMI?",["10-15","18.5-24.9","30-35","40-45"],"18.5-24.9")]
PLANTS=[["Moringa oleifera","Moringa","Quercetin"],["Azadirachta indica","Neem","Azadirachtin"],["Curcuma longa","Turmeric","Curcumin"],["Hibiscus sabdariffa","Zobo","Cyanidin"]]
RECEIVE={"O-":["O-"],"O+":["O-","O+"],"A-":["O-","A-"],"A+":["O-","O+","A-","A+"],"B-":["O-","B-"],"B+":["O-","O+","B-","B+"],"AB-":["O-","A-","B-","AB-"],"AB+":["O-","O+","A-","A+","B-","B+","AB-","AB+"]}
menu=st.sidebar.selectbox("Menu",["Dashboard","Pregnancy Calculator","Fever Checker","Sugar Checker","Blood Group Checker","Genotype Checker","Health Score","Share BIO","Ask BIO","Quiz","BMI Calculator","BP Checker","Water Calculator","Compound","Compare","Protein","Papers","African Plants","Feedback","About BIO"])
if menu=="Dashboard":
    st.success("BIO v4.5 Pregnancy Calculator don land!")
    st.info("Daily Health Tip: "+TIPS[datetime.date.today().timetuple().tm_yday%len(TIPS)])
    a,b,c,d=st.columns(4); a.metric("Pregnancy","40 weeks"); b.metric("Fever","38C+"); c.metric("Sugar","mg/dL"); d.metric("Version","4.5")
    st.code("https://miracle-bio-app.streamlit.app/")
elif menu=="Pregnancy Calculator":
    st.header("Pregnancy Due Date Calculator")
    st.info("Enter first day of last period (LMP). Education only, ultrasound/clinic fit adjust date.")
    lmp=st.date_input("First Day of Last Period (LMP)",value=datetime.date.today()-datetime.timedelta(days=84))
    if st.button("Calculate Due Date"):
        due=lmp+datetime.timedelta(days=280)
        days=(datetime.date.today()-lmp).days
        weeks=days//7; extra=days%7
        trimester="Trimester 1" if weeks<14 else "Trimester 2" if weeks<28 else "Trimester 3"
        remain=(due-datetime.date.today()).days
        st.success(f"Due Date: {due.strftime('%d %B %Y')}")
        a,b,c=st.columns(3); a.metric("Pregnant",f"{weeks} weeks {extra} days"); b.metric("Trimester",trimester); c.metric("Days Remaining",remain)
        st.progress(min(max(days/280,0),1))
        if weeks<0: st.warning("LMP date dey future, check date My King.")
        elif weeks<14: st.info("Trimester 1: start antenatal, folic acid as doctor direct, avoid alcohol/smoking, sleep under net.")
        elif weeks<28: st.info("Trimester 2: antenatal, check BP/sugar/blood, baby movement go start, eat iron food.")
        elif weeks<=42: st.info("Trimester 3: prepare hospital bag, watch baby movement, plan transport money, antenatal close close.")
        else: st.warning("Pass 42 weeks: go hospital today for check.")
        st.error("Danger signs: bleeding, severe headache, blur vision, swelling face/hand, baby no move, water break, convulsion = hospital sharp.")
        msg=f"BIO Pregnancy: {weeks} weeks {extra} days {trimester} Due {due.strftime('%d %B %Y')}\nhttps://miracle-bio-app.streamlit.app/"
        st.code(msg); st.write("Share: https://wa.me/?text="+urllib.parse.quote(msg))
        st.download_button("Download Pregnancy Result",msg,"BIO_Pregnancy.txt")
elif menu=="Fever Checker":
    unit=st.selectbox("Unit",["Celsius C","Fahrenheit F"]); value=st.number_input("Temperature",30.0,115.0,38.5)
    if st.button("Check Fever"):
        c=value if unit.startswith("C") else (value-32)*5/9
        result="Normal" if c<=37.5 else "Small rise" if c<38 else "Fever" if c<39.5 else "High Fever"
        st.success(f"{c:.1f}C = {c*9/5+32:.1f}F {result}")
elif menu=="Sugar Checker":
    test=st.selectbox("Test",["Fasting","Random"]); value=st.number_input("Sugar mg/dL",1.0,600.0,90.0)
    if st.button("Check Sugar"):
        result=("Normal" if value<100 else "Prediabetes range" if value<126 else "Diabetes range") if test=="Fasting" else ("Normal range" if value<140 else "High range" if value<200 else "Diabetes range")
        st.success(f"{value:.0f} mg/dL = {value/18.018:.1f} mmol/L {result}")
elif menu=="Blood Group Checker":
    group=st.selectbox("Blood Group",list(RECEIVE.keys()),index=1)
    if st.button("Check Blood Group"): st.success(f"{group} Receive: {', '.join(RECEIVE[group])} | Give: {', '.join([g for g in RECEIVE if group in RECEIVE[g]])}")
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
    msg="BIO v4.5 Pregnancy + Fever + Sugar\nhttps://miracle-bio-app.streamlit.app/"; st.code(msg); st.write("https://wa.me/?text="+urllib.parse.quote(msg))
elif menu=="Ask BIO":
    lang=st.selectbox("Language",["Pidgin","Hausa","English","Yoruba","Igbo"]); q=st.text_input("Question","wetin be pregnancy due date")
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
    q=st.text_input("Topic","pregnancy Nigeria")
    if st.button("Search"): show_papers(q)
elif menu=="African Plants": st.dataframe(pd.DataFrame(PLANTS,columns=["Plant","Common","Compound"]))
elif menu=="Feedback":
    name=st.text_input("Name","My King")
    if st.button("Submit Feedback"): st.success("Thank you "+name); st.balloons()
else: st.success("BIO v4.5 Built in Nigeria, for the World")
