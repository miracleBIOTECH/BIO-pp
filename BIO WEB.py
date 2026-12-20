import streamlit as st, urllib.parse, urllib.request, json, re, html, datetime
import pandas as pd
st.set_page_config(page_title="BIO v4.7", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")
TIPS=["MUAC below 11.5 red danger.","Immunization save pikin.","Antenatal early.","Fever 38C test malaria.","Know genotype AA AS SS.","Sleep under net."]
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/4.7"})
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
ANS={"muac":"Below 11.5 red, 11.5-12.4 yellow, 12.5+ green.","malnutrition":"MUAC check, clinic sharp if red.","immunization":"9 months measles.","pregnancy":"Due LMP+280.","fever":"38C fever.","genotype":"AA AS SS."}
QUIZ1=[("Malaria?",["Bacteria","Plasmodium parasite","Virus","Fungus"],"Plasmodium parasite"),("DNA A?",["G","C","T","A"],"T"),("Quercetin?",["Moringa","Rice","Yam","Maize"],"Moringa"),("Cholera?",["Dehydration","Hair","Blind","Cough"],"Dehydration"),("Insulin?",["Blood sugar","BP","Temp","Breath"],"Blood sugar")]
QUIZ5=[("MUAC red?",["Below 11.5 cm","15 cm","20 cm","12.5 cm"],"Below 11.5 cm"),("Measles?",["Birth","9 months","5 years","Never"],"9 months"),("Pregnancy?",["20","40 weeks","10","60"],"40 weeks"),("Fever?",["36C","38C","35C","40C"],"38C"),("O-?",["Universal donor","No","Only AB","Only O+"],"Universal donor")]
PLANTS=[["Moringa oleifera","Moringa","Quercetin"],["Azadirachta indica","Neem","Azadirachtin"],["Curcuma longa","Turmeric","Curcumin"],["Hibiscus sabdariffa","Zobo","Cyanidin"]]
RECEIVE={"O-":["O-"],"O+":["O-","O+"],"A-":["O-","A-"],"A+":["O-","O+","A-","A+"],"B-":["O-","B-"],"B+":["O-","O+","B-","B+"],"AB-":["O-","A-","B-","AB-"],"AB+":["O-","O+","A-","A+","B-","B+","AB-","AB+"]}
SCHEDULE=[(0,"Birth","BCG, OPV0, HepB0"),(42,"6 Weeks","Penta1, OPV1, PCV1, Rota1"),(70,"10 Weeks","Penta2, OPV2, PCV2, Rota2"),(98,"14 Weeks","Penta3, OPV3, PCV3, Rota3"),(270,"9 Months","Measles1, Yellow Fever"),(450,"15 Months","Measles2")]
menu=st.sidebar.selectbox("Menu",["Dashboard","MUAC Checker","Immunization Tracker","Pregnancy Calculator","Fever Checker","Sugar Checker","Blood Group Checker","Genotype Checker","Health Score","Share BIO","Ask BIO","Quiz","BMI Calculator","BP Checker","Water Calculator","Compound","Papers","African Plants","Feedback","About BIO"])
if menu=="Dashboard":
    st.success("BIO v4.7 MUAC Checker don land!")
    st.info("Daily Health Tip: "+TIPS[datetime.date.today().timetuple().tm_yday%len(TIPS)])
    a,b,c,d=st.columns(4); a.metric("MUAC Green","12.5cm+"); b.metric("Immunization","9 months"); c.metric("Fever","38C+"); d.metric("Version","4.7")
    st.code("https://miracle-bio-app.streamlit.app/")
elif menu=="MUAC Checker":
    st.header("MUAC Pikin Nutrition Checker")
    st.info("For pikin 6 months to 5 years. Measure middle of left upper arm, no tight, no loose.")
    name=st.text_input("Pikin Name","Baby Miracle")
    age=st.number_input("Age (months)",0,72,18)
    muac=st.number_input("MUAC (cm)",5.0,25.0,11.0,step=0.1)
    swelling=st.selectbox("Leg/foot swelling both sides?",["No","Yes"])
    if st.button("Check MUAC"):
        if muac<11.5: result="RED - Severe Malnutrition"
        elif muac<12.5: result="YELLOW - Moderate Malnutrition"
        else: result="GREEN - Normal"
        if swelling=="Yes": result="RED - Severe Malnutrition (Swelling)"
        a,b=st.columns(2); a.metric("MUAC",f"{muac:.1f} cm"); b.metric("Result",result)
        if "RED" in result:
            st.error(f"{name}: RED danger. Go hospital / nutrition centre TODAY. No wait. Pikin need therapeutic food and medical check.")
        elif "YELLOW" in result:
            st.warning(f"{name}: YELLOW. Go PHC clinic this week, add egg, beans, groundnut, milk, moringa to food, check again every week.")
        else:
            st.success(f"{name}: GREEN normal My King. Continue balanced food, immunization, deworm as clinic direct.")
        if age<6: st.warning("Under 6 months MUAC no be main test, go clinic for weight/breastfeeding check.")
        st.info("Danger signs: no appetite, vomit everything, fever, hard breathing, very weak, swelling = hospital sharp.")
        st.dataframe(pd.DataFrame({"MUAC cm":["Below 11.5","11.5 - 12.4","12.5 and above"],"Colour":["RED","YELLOW","GREEN"],"Meaning":["Severe","Moderate","Normal"]}))
        msg=f"BIO MUAC {name} {age} months {muac:.1f}cm {result}\nhttps://miracle-bio-app.streamlit.app/"
        st.code(msg); st.write("Share: https://wa.me/?text="+urllib.parse.quote(msg))
        st.download_button("Download MUAC Result",msg,"BIO_MUAC.txt")
elif menu=="Immunization Tracker":
    birth=st.date_input("Birth Date",value=datetime.date.today()-datetime.timedelta(days=42))
    if st.button("Check Immunization"):
        age=(datetime.date.today()-birth).days; st.success(f"Age {age//7} weeks")
        st.dataframe(pd.DataFrame([{"Age":l,"Vaccine":v,"Date":str(birth+datetime.timedelta(days=d))} for d,l,v in SCHEDULE]))
elif menu=="Pregnancy Calculator":
    lmp=st.date_input("LMP",value=datetime.date.today()-datetime.timedelta(days=84))
    if st.button("Calculate Due Date"):
        due=lmp+datetime.timedelta(days=280); days=(datetime.date.today()-lmp).days
        st.success(f"Due {due.strftime('%d %B %Y')} | {days//7} weeks")
elif menu=="Fever Checker":
    value=st.number_input("Temperature C",30.0,45.0,38.5)
    if st.button("Check Fever"): st.success(f"{value:.1f}C {'Fever' if value>=38 else 'Normal'}")
elif menu=="Sugar Checker":
    value=st.number_input("Fasting Sugar mg/dL",1.0,600.0,90.0)
    if st.button("Check Sugar"): st.success(f"{value:.0f} mg/dL {'Normal' if value<100 else 'Check'}")
elif menu=="Blood Group Checker":
    group=st.selectbox("Blood Group",list(RECEIVE.keys()),index=1)
    if st.button("Check Blood Group"): st.success(f"{group} Receive: {', '.join(RECEIVE[group])}")
elif menu=="Genotype Checker":
    father=st.selectbox("Father",["AA","AS","SS"],index=1); mother=st.selectbox("Mother",["AA","AS","SS"],index=1)
    if st.button("Check Genotype"):
        combos=["".join(sorted(a+b)) for a in father for b in mother]; counts={g:combos.count(g)*25 for g in ["AA","AS","SS"]}
        a,b,c=st.columns(3); a.metric("AA",f"{counts['AA']}%"); b.metric("AS",f"{counts['AS']}%"); c.metric("SS",f"{counts['SS']}%")
elif menu=="Health Score":
    weight=st.number_input("Weight",30.0,200.0,70.0); height=st.number_input("Height",1.0,2.5,1.75)
    sys=st.number_input("Systolic",70,250,110); dia=st.number_input("Diastolic",40,150,70)
    water=st.number_input("Water",0.0,10.0,2.3); sleep=st.number_input("Sleep",0.0,16.0,8.0)
    if st.button("Calculate Health Score"):
        bmi=weight/(height*height); total=(25 if 18.5<=bmi<25 else 10)+(25 if sys<120 and dia<80 else 10)+round(min(water/(weight*33/1000),1)*25)+(25 if 7<=sleep<=9 else 10)
        st.success(f"Health Score: {total}/100"); st.progress(total/100)
elif menu=="Share BIO":
    msg="BIO v4.7 MUAC + Immunization\nhttps://miracle-bio-app.streamlit.app/"; st.code(msg); st.write("https://wa.me/?text="+urllib.parse.quote(msg))
elif menu=="Ask BIO":
    q=st.text_input("Question","wetin be muac")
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
    q=st.text_input("Topic","malnutrition MUAC Nigeria")
    if st.button("Search"): show_papers(q)
elif menu=="African Plants": st.dataframe(pd.DataFrame(PLANTS,columns=["Plant","Common","Compound"]))
elif menu=="Feedback":
    name=st.text_input("Name","My King")
    if st.button("Submit Feedback"): st.success("Thank you "+name); st.balloons()
else: st.success("BIO v4.7 Built in Nigeria, for the World")
