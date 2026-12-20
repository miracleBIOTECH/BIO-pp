import streamlit as st, urllib.parse, urllib.request, json, re, html, datetime
import pandas as pd
st.set_page_config(page_title="BIO v4.8", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")
TIPS=["ORS save pikin for diarrhea.","MUAC below 11.5 red.","Immunization save pikin.","Fever 38C test malaria.","Know genotype AA AS SS.","Wash hand with soap."]
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/4.8"})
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
ANS={"ors":"1 sachet + 1 litre clean water, small sip.","diarrhea":"ORS, continue food, danger hospital.","cholera":"ORS sharp, hospital, clean water.","muac":"Below 11.5 red.","fever":"38C fever.","genotype":"AA AS SS."}
QUIZ1=[("Malaria?",["Bacteria","Plasmodium parasite","Virus","Fungus"],"Plasmodium parasite"),("DNA A?",["G","C","T","A"],"T"),("Quercetin?",["Moringa","Rice","Yam","Maize"],"Moringa"),("Cholera?",["Dehydration","Hair","Blind","Cough"],"Dehydration"),("Insulin?",["Blood sugar","BP","Temp","Breath"],"Blood sugar")]
QUIZ5=[("ORS mix?",["1 sachet 1 litre","1 sachet 1 cup","No water","Coke"],"1 sachet 1 litre"),("MUAC red?",["Below 11.5 cm","15 cm","20 cm","12.5 cm"],"Below 11.5 cm"),("Measles?",["Birth","9 months","5 years","Never"],"9 months"),("Fever?",["36C","38C","35C","40C"],"38C"),("O-?",["Universal donor","No","Only AB","Only O+"],"Universal donor")]
PLANTS=[["Moringa oleifera","Moringa","Quercetin"],["Azadirachta indica","Neem","Azadirachtin"],["Curcuma longa","Turmeric","Curcumin"],["Hibiscus sabdariffa","Zobo","Cyanidin"]]
RECEIVE={"O-":["O-"],"O+":["O-","O+"],"A-":["O-","A-"],"A+":["O-","O+","A-","A+"],"B-":["O-","B-"],"B+":["O-","O+","B-","B+"],"AB-":["O-","A-","B-","AB-"],"AB+":["O-","O+","A-","A+","B-","B+","AB-","AB+"]}
menu=st.sidebar.selectbox("Menu",["Dashboard","ORS Checker","MUAC Checker","Immunization Tracker","Pregnancy Calculator","Fever Checker","Sugar Checker","Genotype Checker","Health Score","Share BIO","Ask BIO","Quiz","BMI Calculator","BP Checker","Water Calculator","Compound","Papers","African Plants","Feedback","About BIO"])
if menu=="Dashboard":
    st.success("BIO v4.8 ORS Checker don land!")
    st.info("Daily Health Tip: "+TIPS[datetime.date.today().timetuple().tm_yday%len(TIPS)])
    a,b,c,d=st.columns(4); a.metric("ORS","1L water"); b.metric("MUAC Green","12.5cm+"); c.metric("Fever","38C+"); d.metric("Version","4.8")
    st.code("https://miracle-bio-app.streamlit.app/")
elif menu=="ORS Checker":
    st.header("ORS / Diarrhea Dehydration Checker")
    st.info("Education only. ORS: 1 sachet + 1 litre clean water. Small small sip, no rush.")
    name=st.text_input("Name","Baby Miracle")
    age=st.number_input("Age (years)",0.0,80.0,2.0)
    stools=st.number_input("Loose stool today",0,30,6)
    thirst=st.selectbox("Thirst",["Normal","Very thirsty","No fit drink"])
    eyes=st.selectbox("Eyes",["Normal","Sunken"])
    urine=st.selectbox("Urine",["Normal","Small","No urine 8 hours+"])
    weak=st.selectbox("Body",["Active","Restless/irritable","Very weak/sleepy"])
    blood=st.selectbox("Blood for stool?",["No","Yes"])
    vomit=st.selectbox("Vomit everything?",["No","Yes"])
    if st.button("Check ORS"):
        score=0
        score+=2 if thirst=="Very thirsty" else 4 if thirst=="No fit drink" else 0
        score+=3 if eyes=="Sunken" else 0
        score+=2 if urine=="Small" else 4 if urine.startswith("No urine") else 0
        score+=2 if weak=="Restless/irritable" else 4 if weak.startswith("Very") else 0
        if score>=6 or thirst=="No fit drink" or urine.startswith("No urine"): result="RED - Severe Dehydration"
        elif score>=3: result="YELLOW - Some Dehydration"
        else: result="GREEN - No Dehydration Sign"
        ors="50-100 ml after each loose stool" if age<2 else "100-200 ml after each loose stool" if age<=10 else "As much as e fit drink after each stool"
        a,b=st.columns(2); a.metric("Stool Today",stools); b.metric("Result",result)
        st.info(f"ORS guide: {ors}. Continue breastfeed/food small small. Zinc as clinic direct for pikin.")
        if "RED" in result: st.error(f"{name}: RED danger. Start ORS small sip if e fit drink, go hospital NOW. No wait.")
        elif "YELLOW" in result: st.warning(f"{name}: YELLOW. Give ORS for house, watch close, go PHC today.")
        else: st.success(f"{name}: GREEN. Give ORS/fluid after stool, continue food, wash hand.")
        if blood=="Yes" or vomit=="Yes": st.error("Blood for stool or vomit everything = hospital sharp, even if GREEN.")
        st.dataframe(pd.DataFrame({"Sign":["Thirst","Eyes","Urine","Body"],"Watch":["Very thirsty","Sunken","Small/no urine","Weak/sleepy"]}))
        msg=f"BIO ORS {name} age {age} stool {stools} {result} ORS {ors}\nhttps://miracle-bio-app.streamlit.app/"
        st.code(msg); st.write("Share: https://wa.me/?text="+urllib.parse.quote(msg))
        st.download_button("Download ORS Result",msg,"BIO_ORS.txt")
elif menu=="MUAC Checker":
    muac=st.number_input("MUAC cm",5.0,25.0,11.0,step=0.1)
    if st.button("Check MUAC"): st.success(f"{muac}cm {'RED Severe' if muac<11.5 else 'YELLOW Moderate' if muac<12.5 else 'GREEN Normal'}")
elif menu=="Immunization Tracker":
    birth=st.date_input("Birth Date",value=datetime.date.today()-datetime.timedelta(days=42))
    if st.button("Check Immunization"): st.success(f"Age {(datetime.date.today()-birth).days//7} weeks, 9 months measles")
elif menu=="Pregnancy Calculator":
    lmp=st.date_input("LMP",value=datetime.date.today()-datetime.timedelta(days=84))
    if st.button("Calculate Due Date"): st.success(f"Due {(lmp+datetime.timedelta(days=280)).strftime('%d %B %Y')}")
elif menu=="Fever Checker":
    value=st.number_input("Temperature C",30.0,45.0,38.5)
    if st.button("Check Fever"): st.success(f"{value:.1f}C {'Fever' if value>=38 else 'Normal'}")
elif menu=="Sugar Checker":
    value=st.number_input("Fasting Sugar",1.0,600.0,90.0)
    if st.button("Check Sugar"): st.success(f"{value:.0f} {'Normal' if value<100 else 'Check'}")
elif menu=="Genotype Checker":
    father=st.selectbox("Father",["AA","AS","SS"],index=1); mother=st.selectbox("Mother",["AA","AS","SS"],index=1)
    if st.button("Check Genotype"):
        combos=["".join(sorted(a+b)) for a in father for b in mother]
        st.success(str({g:combos.count(g)*25 for g in ["AA","AS","SS"]}))
elif menu=="Health Score":
    weight=st.number_input("Weight",30.0,200.0,70.0); height=st.number_input("Height",1.0,2.5,1.75)
    if st.button("Calculate Health Score"): st.success(f"BMI {weight/(height*height):.1f}")
elif menu=="Share BIO":
    msg="BIO v4.8 ORS + MUAC\nhttps://miracle-bio-app.streamlit.app/"; st.code(msg); st.write("https://wa.me/?text="+urllib.parse.quote(msg))
elif menu=="Ask BIO":
    q=st.text_input("Question","wetin be ors")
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
elif menu=="Papers":
    q=st.text_input("Topic","diarrhea ORS Nigeria")
    if st.button("Search"): show_papers(q)
elif menu=="African Plants": st.dataframe(pd.DataFrame(PLANTS,columns=["Plant","Common","Compound"]))
elif menu=="Feedback":
    name=st.text_input("Name","My King")
    if st.button("Submit Feedback"): st.success("Thank you "+name); st.balloons()
else: st.success("BIO v4.8 Built in Nigeria, for the World")
