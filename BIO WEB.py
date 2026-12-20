import streamlit as st, urllib.parse, urllib.request, json, re, html, datetime
import pandas as pd
st.set_page_config(page_title="BIO v4.9", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")
def show_table(df):
    df=df.copy(); df.index=range(1,len(df)+1); df.index.name="No"; st.dataframe(df)
TIPS=["Test malaria before drug.","ORS save pikin.","MUAC below 11.5 red.","Sleep under net.","Fever 38C test malaria.","Wash hand with soap."]
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/4.9"})
    with urllib.request.urlopen(req,timeout=25) as r: return json.loads(r.read().decode())
def clean(t): return re.sub(r"<[^>]+>","",html.unescape(t or "")).strip()
@st.cache_data(ttl=3600)
def pubchem(name):
    s=urllib.parse.quote(name.strip()); props="MolecularFormula,MolecularWeight,XLogP,HBondDonorCount,HBondAcceptorCount,TPSA,SMILES,IUPACName"
    p=get_json(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{s}/property/{props}/JSON")["PropertyTable"]["Properties"][0]
    cid=get_json(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{s}/cids/JSON")["IdentifierList"]["CID"][0]
    return p,cid
def show_compound(name):
    p,cid=pubchem(name); st.success(f"{name} CID {cid}"); st.image(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{cid}/PNG")
    show_table(pd.DataFrame({"Item":list(p.keys()),"Value":[str(v) for v in p.values()]}))
@st.cache_data(ttl=3600)
def papers(q): return get_json(f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={urllib.parse.quote(q)}&format=json&pageSize=10")["resultList"]["result"]
def show_papers(q):
    for r in papers(q): st.subheader(clean(r.get("title"))); st.write(clean(r.get("authorString")),r.get("pubYear",""))
ANS={"malaria":"Test RDT first, no assume.","ors":"1 sachet + 1 litre water.","muac":"Below 11.5 red.","fever":"38C fever.","genotype":"AA AS SS."}
QUIZ=[("Malaria parasite?",["Bacteria","Plasmodium","Virus","Fungus"],"Plasmodium"),("ORS mix?",["1 sachet 1 litre","1 cup","No water","Coke"],"1 sachet 1 litre"),("MUAC red?",["Below 11.5 cm","15 cm","20 cm","12.5 cm"],"Below 11.5 cm"),("Fever?",["36C","38C","35C","40C"],"38C"),("Measles?",["Birth","9 months","5 years","Never"],"9 months")]
PLANTS=[["Moringa oleifera","Moringa","Quercetin"],["Azadirachta indica","Neem","Azadirachtin"],["Curcuma longa","Turmeric","Curcumin"],["Hibiscus sabdariffa","Zobo","Cyanidin"]]
menu=st.sidebar.selectbox("Menu",["Dashboard","Malaria Checker","ORS Checker","MUAC Checker","Immunization Tracker","Pregnancy Calculator","Fever Checker","Genotype Checker","Share BIO","Ask BIO","Quiz","BMI Calculator","BP Checker","Compound","Papers","African Plants","Feedback","About BIO"])
if menu=="Dashboard":
    st.success("BIO v4.9 Malaria Checker + Table from 1 don land!")
    st.info("Daily Health Tip: "+TIPS[datetime.date.today().timetuple().tm_yday%len(TIPS)])
    a,b,c,d=st.columns(4); a.metric("Malaria","Test first"); b.metric("ORS","1L water"); c.metric("MUAC","12.5cm+"); d.metric("Version","4.9")
    show_table(pd.DataFrame({"Feature":["Malaria Checker","ORS Checker","MUAC Checker","Immunization"],"Use":["Test first","Diarrhea","Nutrition","Vaccine date"]}))
elif menu=="Malaria Checker":
    st.header("Malaria Test Checker")
    st.info("Education only. No test, no assume. RDT or lab test first before malaria drug.")
    name=st.text_input("Name","My King"); temp=st.number_input("Temperature C",30.0,45.0,38.5)
    chills=st.selectbox("Chills/shivering?",["Yes","No"]); headache=st.selectbox("Headache/body pain?",["Yes","No"])
    test=st.selectbox("Malaria Test (RDT/Lab)",["Never test","Positive","Negative"])
    danger=st.selectbox("Danger sign? Convulsion, no fit drink, very weak, yellow eye, dark urine",["No","Yes"])
    pregnant=st.selectbox("Pregnant?",["No","Yes"])
    if st.button("Check Malaria"):
        fever=temp>=38
        if danger=="Yes" or (pregnant=="Yes" and fever): result="RED - Hospital Sharp"
        elif test=="Positive" and fever: result="YELLOW - Malaria Positive, Clinic Treatment"
        elif test=="Negative" and fever: result="YELLOW - Fever No Be Malaria, Check Other Cause"
        elif fever: result="YELLOW - Fever, Go Test Today"
        else: result="GREEN - No Fever"
        a,b=st.columns(2); a.metric("Temperature",f"{temp:.1f}C"); b.metric("Result",result)
        if "RED" in result: st.error(f"{name}: RED danger. Hospital NOW.")
        elif "Positive" in result: st.warning(f"{name}: Test positive. Go clinic/pharmacy wey get health worker for correct ACT dose by weight/age. Finish dose.")
        elif "Negative" in result: st.warning(f"{name}: Test negative but fever dey. No take malaria drug anyhow, clinic check typhoid, urine, chest, ear.")
        elif "YELLOW" in result: st.warning(f"{name}: Fever dey, go do RDT test today before drug.")
        else: st.success(f"{name}: No fever. Sleep under net, clear stagnant water.")
        show_table(pd.DataFrame({"Step":["1. Test","2. Treat","3. Prevent"],"Action":["RDT/lab first","Correct dose, finish am","Net + clear water"]}))
        msg=f"BIO Malaria {name} {temp:.1f}C Test {test} {result}\nhttps://miracle-bio-app.streamlit.app/"
        st.code(msg); st.write("Share: https://wa.me/?text="+urllib.parse.quote(msg))
        st.download_button("Download Malaria Result",msg,"BIO_Malaria.txt")
elif menu=="ORS Checker":
    stools=st.number_input("Loose stool today",0,30,6); eyes=st.selectbox("Eyes",["Normal","Sunken"]); urine=st.selectbox("Urine",["Normal","Small","No urine 8 hours+"])
    if st.button("Check ORS"):
        result="RED Severe" if eyes=="Sunken" and urine.startswith("No") else "GREEN No Dehydration"
        st.success(f"Stool {stools} {result} ORS 1 sachet + 1 litre")
        show_table(pd.DataFrame({"Sign":["Thirst","Eyes","Urine","Body"],"Watch":["Very thirsty","Sunken","Small/no urine","Weak/sleepy"]}))
elif menu=="MUAC Checker":
    muac=st.number_input("MUAC cm",5.0,25.0,11.0,step=0.1)
    if st.button("Check MUAC"):
        st.success(f"{muac}cm {'RED Severe' if muac<11.5 else 'YELLOW Moderate' if muac<12.5 else 'GREEN Normal'}")
        show_table(pd.DataFrame({"MUAC":["Below 11.5","11.5-12.4","12.5+"],"Colour":["RED","YELLOW","GREEN"]}))
elif menu=="Immunization Tracker":
    birth=st.date_input("Birth Date",value=datetime.date.today()-datetime.timedelta(days=42))
    if st.button("Check Immunization"):
        show_table(pd.DataFrame({"Age":["Birth","6 Weeks","10 Weeks","14 Weeks","9 Months"],"Vaccine":["BCG","Penta1","Penta2","Penta3","Measles"]}))
elif menu=="Pregnancy Calculator":
    lmp=st.date_input("LMP",value=datetime.date.today()-datetime.timedelta(days=84))
    if st.button("Calculate Due Date"): st.success(f"Due {(lmp+datetime.timedelta(days=280)).strftime('%d %B %Y')}")
elif menu=="Fever Checker":
    value=st.number_input("Temperature C",30.0,45.0,38.5)
    if st.button("Check Fever"): st.success(f"{value:.1f}C {'Fever' if value>=38 else 'Normal'}")
elif menu=="Genotype Checker":
    father=st.selectbox("Father",["AA","AS","SS"],index=1); mother=st.selectbox("Mother",["AA","AS","SS"],index=1)
    if st.button("Check Genotype"):
        combos=["".join(sorted(a+b)) for a in father for b in mother]
        show_table(pd.DataFrame({"Genotype":["AA","AS","SS"],"Chance %":[combos.count(g)*25 for g in ["AA","AS","SS"]]}))
elif menu=="Share BIO":
    msg="BIO v4.9 Malaria + ORS\nhttps://miracle-bio-app.streamlit.app/"; st.code(msg); st.write("https://wa.me/?text="+urllib.parse.quote(msg))
elif menu=="Ask BIO":
    q=st.text_input("Question","wetin be malaria")
    if st.button("Ask"):
        ans=next((v for k,v in ANS.items() if k in q.lower()),None); st.success(ans) if ans else show_papers(q)
elif menu=="Quiz":
    name=st.text_input("Name","My King")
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
elif menu=="Compound":
    name=st.text_input("Compound","Quercetin")
    if st.button("Search"): show_compound(name)
elif menu=="Papers":
    q=st.text_input("Topic","malaria Nigeria")
    if st.button("Search"): show_papers(q)
elif menu=="African Plants": show_table(pd.DataFrame(PLANTS,columns=["Plant","Common","Compound"]))
elif menu=="Feedback":
    name=st.text_input("Name","My King")
    if st.button("Submit Feedback"): st.success("Thank you "+name); st.balloons()
else: st.success("BIO v4.9 Built in Nigeria, for the World")
