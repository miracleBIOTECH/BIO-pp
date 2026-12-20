import streamlit as st, urllib.parse, urllib.request, json, re, html, datetime
import pandas as pd
st.set_page_config(page_title="BIO v5.3", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")
def show_table(df):
    df=df.copy(); df.index=range(1,len(df)+1); df.index.name="No"; st.dataframe(df)
TIPS=["Carry your Health Passport.","Check sugar, know number.","Know emergency sign.","Know your cycle.","Test malaria before drug.","Waka 30 minutes."]
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/5.3"})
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
ANS={"passport":"Health Passport na your card.","sugar":"Fasting below 100 normal.","emergency":"Go hospital sharp.","period":"Cycle 21-35 days.","malaria":"Test RDT first."}
QUIZ=[("Fasting sugar?",["Below 100","200","300","500"],"Below 100"),("BP normal?",["Below 120/80","160/100","180/120","140/90"],"Below 120/80"),("BMI normal?",["18.5-24.9","30+","10","40"],"18.5-24.9"),("Malaria?",["Plasmodium","Bacteria","Virus","Fungus"],"Plasmodium"),("Genotype risk?",["AS + AS","AA + AA","AA + AS","None"],"AS + AS")]
PLANTS=[["Moringa oleifera","Moringa","Quercetin"],["Azadirachta indica","Neem","Azadirachtin"],["Curcuma longa","Turmeric","Curcumin"],["Hibiscus sabdariffa","Zobo","Cyanidin"]]
menu=st.sidebar.selectbox("Menu",["Dashboard","Health Passport","Sugar Checker","Emergency Checker","Period Calculator","Malaria Checker","ORS Checker","MUAC Checker","Immunization Tracker","Pregnancy Calculator","Fever Checker","Genotype Checker","Share BIO","Ask BIO","Quiz","BMI Calculator","BP Checker","Compound","Papers","African Plants","Feedback","About BIO"])
if menu=="Dashboard":
    st.success("BIO v5.3 Health Passport don land!")
    st.info("Daily Health Tip: "+TIPS[datetime.date.today().timetuple().tm_yday%len(TIPS)])
    a,b,c,d=st.columns(4); a.metric("Passport","One Card"); b.metric("Emergency","Go Hospital"); c.metric("Sugar","Fasting <100"); d.metric("Version","5.3")
    show_table(pd.DataFrame({"Feature":["Health Passport","Sugar Checker","Emergency Checker","Period Calculator"],"Use":["One card","Diabetes","First aid","Cycle"]}))
elif menu=="Health Passport":
    st.header("BIO Health Passport")
    st.info("Fill am, download am, keep for phone. Confirm genotype/blood group for lab.")
    name=st.text_input("Full Name","My King"); age=st.number_input("Age",1,120,30)
    sex=st.selectbox("Sex",["Male","Female"]); genotype=st.selectbox("Genotype",["AA","AS","SS","AC","No know"])
    blood=st.selectbox("Blood Group",["O+","O-","A+","A-","B+","B-","AB+","AB-","No know"])
    w=st.number_input("Weight kg",20.0,200.0,70.0); h=st.number_input("Height m",1.0,2.5,1.75)
    sys=st.number_input("BP Systolic",70,250,110); dia=st.number_input("BP Diastolic",40,150,70)
    sugar=st.number_input("Fasting Sugar mg/dL",40.0,600.0,90.0)
    allergy=st.text_input("Allergy","None known"); emergency=st.text_input("Emergency Contact","Mama - 0800")
    if st.button("Create Health Passport"):
        bmi=w/(h*h)
        bmi_s="GREEN" if 18.5<=bmi<25 else "YELLOW" if bmi<30 else "RED"
        bp_s="GREEN" if sys<120 and dia<80 else "YELLOW" if sys<140 and dia<90 else "RED"
        sugar_s="GREEN" if 70<=sugar<100 else "YELLOW" if sugar<126 else "RED"
        geno_s="GREEN" if genotype=="AA" else "YELLOW" if genotype in ["AS","AC","No know"] else "RED"
        rows=[["Name",name,"-"],["Age / Sex",f"{age} / {sex}","-"],["Genotype",genotype,geno_s],["Blood Group",blood,"-"],["BMI",f"{bmi:.1f}",bmi_s],["BP",f"{sys}/{dia}",bp_s],["Fasting Sugar",f"{sugar:g}",sugar_s],["Allergy",allergy,"-"],["Emergency Contact",emergency,"-"]]
        st.success(f"BIO HEALTH PASSPORT - {name}")
        a,b,c=st.columns(3); a.metric("BMI",f"{bmi:.1f}",bmi_s); b.metric("BP",f"{sys}/{dia}",bp_s); c.metric("Sugar",f"{sugar:g}",sugar_s)
        show_table(pd.DataFrame(rows,columns=["Item","Result","Status"]))
        if "RED" in [bmi_s,bp_s,sugar_s,geno_s]: st.warning("RED dey inside: clinic follow up, no panic, confirm result.")
        else: st.success("No RED for passport. Continue healthy life, check again regular.")
        card="BIO HEALTH PASSPORT\n"+"\n".join(f"{i}. {r[0]}: {r[1]} {r[2]}" for i,r in enumerate(rows,1))+"\nhttps://miracle-bio-app.streamlit.app/"
        st.code(card); st.write("Share: https://wa.me/?text="+urllib.parse.quote(card))
        st.download_button("Download Health Passport",card,"BIO_Health_Passport.txt")
elif menu=="Sugar Checker":
    value=st.number_input("Fasting Sugar",40.0,600.0,90.0)
    if st.button("Check Sugar"): st.success(f"{value:g} {'GREEN' if value<100 else 'YELLOW' if value<126 else 'RED'}")
elif menu=="Emergency Checker":
    problem=st.selectbox("Emergency",["Convulsion","Burn","Snake bite","Chest pain"])
    if st.button("Check Emergency"): st.error(problem+": Go Hospital sharp")
elif menu=="Period Calculator":
    lmp=st.date_input("Last Period",value=datetime.date.today()-datetime.timedelta(days=14)); cycle=st.number_input("Cycle",21,40,28)
    if st.button("Calculate Period"): st.success(f"Next {(lmp+datetime.timedelta(days=int(cycle))).strftime('%d %B %Y')}")
elif menu=="Malaria Checker":
    temp=st.number_input("Temperature C",30.0,45.0,38.5)
    if st.button("Check Malaria"): st.warning("Fever test first") if temp>=38 else st.success("No fever")
elif menu=="ORS Checker":
    if st.button("Check ORS"): st.success("1 sachet + 1 litre")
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
    if st.button("Check Fever"): st.success(f"{value:.1f}C")
elif menu=="Genotype Checker":
    father=st.selectbox("Father",["AA","AS","SS"],index=1); mother=st.selectbox("Mother",["AA","AS","SS"],index=1)
    if st.button("Check Genotype"):
        combos=["".join(sorted(a+b)) for a in father for b in mother]
        show_table(pd.DataFrame({"Genotype":["AA","AS","SS"],"Chance %":[combos.count(g)*25 for g in ["AA","AS","SS"]]}))
elif menu=="Share BIO":
    msg="BIO v5.3 Health Passport\nhttps://miracle-bio-app.streamlit.app/"; st.code(msg); st.write("https://wa.me/?text="+urllib.parse.quote(msg))
elif menu=="Ask BIO":
    q=st.text_input("Question","wetin be passport")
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
    if st.button("Check BP"): st.success(f"{sys}/{dia}")
elif menu=="Compound":
    name=st.text_input("Compound","Quercetin")
    if st.button("Search"): show_compound(name)
elif menu=="Papers":
    q=st.text_input("Topic","health passport Nigeria")
    if st.button("Search"): show_papers(q)
elif menu=="African Plants": show_table(pd.DataFrame(PLANTS,columns=["Plant","Common","Compound"]))
elif menu=="Feedback":
    name=st.text_input("Name","My King")
    if st.button("Submit Feedback"): st.success("Thank you "+name); st.balloons()
else: st.success("BIO v5.3 Built in Nigeria, for the World")
