import streamlit as st, urllib.parse, urllib.request, json, re, html, datetime
import pandas as pd
st.set_page_config(page_title="BIO v5.2", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")
def show_table(df):
    df=df.copy(); df.index=range(1,len(df)+1); df.index.name="No"; st.dataframe(df)
TIPS=["Check sugar, know number.","Know emergency sign.","Know your cycle.","Test malaria before drug.","ORS save pikin.","Waka 30 minutes."]
EMERGENCY={"No fit breathe":"Sit up, hospital NOW","Chest pain":"Rest, hospital NOW","Convulsion":"Turn side, no spoon","Heavy bleeding":"Press cloth hard","Snake bite":"Keep still, hospital","Burn":"Cool water 20 minutes"}
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/5.2"})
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
ANS={"sugar":"Fasting below 100 normal.","diabetes":"Check sugar, clinic follow up.","emergency":"Go hospital sharp.","period":"Cycle 21-35 days.","malaria":"Test RDT first.","ors":"1 sachet + 1 litre."}
QUIZ=[("Fasting sugar normal?",["Below 100","200","300","500"],"Below 100"),("Convulsion?",["Spoon","Turn side","Water","Hold tongue"],"Turn side"),("Burn?",["Toothpaste","Cool water","Oil","Ice"],"Cool water"),("Malaria?",["Plasmodium","Bacteria","Virus","Fungus"],"Plasmodium"),("ORS?",["1 sachet 1 litre","1 cup","No water","Coke"],"1 sachet 1 litre")]
PLANTS=[["Moringa oleifera","Moringa","Quercetin"],["Azadirachta indica","Neem","Azadirachtin"],["Curcuma longa","Turmeric","Curcumin"],["Hibiscus sabdariffa","Zobo","Cyanidin"]]
menu=st.sidebar.selectbox("Menu",["Dashboard","Sugar Checker","Emergency Checker","Period Calculator","Malaria Checker","ORS Checker","MUAC Checker","Immunization Tracker","Pregnancy Calculator","Fever Checker","Genotype Checker","Share BIO","Ask BIO","Quiz","BMI Calculator","BP Checker","Compound","Papers","African Plants","Feedback","About BIO"])
if menu=="Dashboard":
    st.success("BIO v5.2 Sugar Checker don land!")
    st.info("Daily Health Tip: "+TIPS[datetime.date.today().timetuple().tm_yday%len(TIPS)])
    a,b,c,d=st.columns(4); a.metric("Emergency","Go Hospital"); b.metric("Sugar","Fasting <100"); c.metric("Malaria","Test first"); d.metric("Version","5.2")
    show_table(pd.DataFrame({"Feature":["Sugar Checker","Emergency Checker","Period Calculator","Malaria Checker"],"Use":["Diabetes","First aid","Cycle","Test first"]}))
elif menu=="Sugar Checker":
    st.header("Sugar / Diabetes Checker")
    st.info("Education only. Confirm for clinic/lab. No change drug dose by yourself.")
    name=st.text_input("Name","My King")
    kind=st.selectbox("Test Type",["Fasting Sugar mg/dL","Random Sugar mg/dL","HbA1c %"])
    value=st.number_input("Your Result",1.0,600.0,90.0 if "HbA1c" not in kind else 5.4,step=0.1)
    symptoms=st.selectbox("Symptoms",["None","Very thirsty / urine plenty / weak","Shaking / sweat / hungry / confused"])
    if st.button("Check Sugar"):
        if kind.startswith("Fasting"):
            result="GREEN Normal" if value<100 else "YELLOW Prediabetes Range" if value<126 else "RED Diabetes Range"
            guide="Fasting: below 100 normal, 100-125 yellow, 126+ red"
        elif kind.startswith("Random"):
            result="GREEN Normal" if value<140 else "YELLOW High" if value<200 else "RED Diabetes Range"
            guide="Random: below 140 normal, 140-199 yellow, 200+ red with symptoms"
        else:
            result="GREEN Normal" if value<5.7 else "YELLOW Prediabetes Range" if value<6.5 else "RED Diabetes Range"
            guide="HbA1c: below 5.7 normal, 5.7-6.4 yellow, 6.5+ red"
        low=kind!="HbA1c %" and value<70
        if low: result="RED Low Sugar"
        a,b=st.columns(2); a.metric(kind,f"{value:g}"); b.metric("Result",result)
        st.info(guide)
        if low: st.error(f"{name}: Low sugar danger. If e fit swallow, fast sugar drink/glucose, then clinic sharp. If confused/no fit swallow, hospital NOW, no force drink.")
        elif "RED" in result: st.error(f"{name}: RED range. Clinic soon for confirm test, eye, kidney, foot check.")
        elif "YELLOW" in result: st.warning(f"{name}: YELLOW range. Reduce sugary drink, waka daily, recheck clinic.")
        else: st.success(f"{name}: GREEN range. Continue healthy food, waka, check again as clinic advise.")
        if symptoms!="None": st.warning("Symptoms dey: "+symptoms+" - no ignore, clinic check.")
        show_table(pd.DataFrame({"Test":["Fasting","Random","HbA1c"],"Green":["Below 100","Below 140","Below 5.7"],"Yellow":["100-125","140-199","5.7-6.4"],"Red":["126+","200+","6.5+"]}))
        msg=f"BIO Sugar {name} {kind} {value:g} {result}\nhttps://miracle-bio-app.streamlit.app/"
        st.code(msg); st.write("Share: https://wa.me/?text="+urllib.parse.quote(msg))
        st.download_button("Download Sugar Result",msg,"BIO_Sugar.txt")
elif menu=="Emergency Checker":
    problem=st.selectbox("Wetin dey happen?",list(EMERGENCY.keys()))
    if st.button("Check Emergency"):
        st.error(f"RED {problem}: {EMERGENCY[problem]}")
        show_table(pd.DataFrame({"Emergency":list(EMERGENCY.keys()),"First Action":list(EMERGENCY.values())}))
elif menu=="Period Calculator":
    lmp=st.date_input("Last Period Start",value=datetime.date.today()-datetime.timedelta(days=14)); cycle=st.number_input("Cycle Length",21,40,28)
    if st.button("Calculate Period"):
        nxt=lmp+datetime.timedelta(days=int(cycle)); st.success(f"Next {nxt.strftime('%d %B %Y')} Ovulation {(nxt-datetime.timedelta(days=14)).strftime('%d %B %Y')}")
elif menu=="Malaria Checker":
    temp=st.number_input("Temperature C",30.0,45.0,38.5)
    if st.button("Check Malaria"): st.warning("Fever, test RDT first") if temp>=38 else st.success("No fever")
elif menu=="ORS Checker":
    if st.button("Check ORS"): st.success("ORS 1 sachet + 1 litre")
elif menu=="MUAC Checker":
    muac=st.number_input("MUAC cm",5.0,25.0,11.0,step=0.1)
    if st.button("Check MUAC"): st.success(f"{muac}cm {'RED' if muac<11.5 else 'YELLOW' if muac<12.5 else 'GREEN'}")
elif menu=="Immunization Tracker":
    if st.button("Check Immunization"): show_table(pd.DataFrame({"Age":["Birth","6 Weeks","10 Weeks","14 Weeks","9 Months"],"Vaccine":["BCG","Penta1","Penta2","Penta3","Measles"]}))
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
    msg="BIO v5.2 Sugar + Emergency\nhttps://miracle-bio-app.streamlit.app/"; st.code(msg); st.write("https://wa.me/?text="+urllib.parse.quote(msg))
elif menu=="Ask BIO":
    q=st.text_input("Question","wetin be sugar")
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
    q=st.text_input("Topic","diabetes Nigeria")
    if st.button("Search"): show_papers(q)
elif menu=="African Plants": show_table(pd.DataFrame(PLANTS,columns=["Plant","Common","Compound"]))
elif menu=="Feedback":
    name=st.text_input("Name","My King")
    if st.button("Submit Feedback"): st.success("Thank you "+name); st.balloons()
else: st.success("BIO v5.2 Built in Nigeria, for the World")
