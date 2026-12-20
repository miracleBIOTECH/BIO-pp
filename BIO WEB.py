import streamlit as st, urllib.parse, urllib.request, json, re, html, datetime
import pandas as pd
st.set_page_config(page_title="BIO v5.4", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")
def show_table(df):
    df=df.copy(); df.index=range(1,len(df)+1); df.index.name="No"; st.dataframe(df)
TIPS=["Rest mind, rest body.","Carry Health Passport.","Check sugar.","Know emergency sign.","Waka for sun small.","Talk to person wey you trust."]
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/5.4"})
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
ANS={"mood":"Sleep, waka, talk to trusted person.","stress":"Breathe 4-4-4, rest.","sleep":"7-9 hours for adult.","passport":"One health card.","sugar":"Fasting below 100.","malaria":"Test first."}
QUIZ=[("Adult sleep?",["7-9 hours","2 hours","20 hours","No sleep"],"7-9 hours"),("Stress help?",["Breathe slow","Alcohol","Isolate","No food"],"Breathe slow"),("Fasting sugar?",["Below 100","200","300","500"],"Below 100"),("BP normal?",["Below 120/80","160/100","180/120","150/95"],"Below 120/80"),("Malaria?",["Plasmodium","Bacteria","Virus","Fungus"],"Plasmodium")]
PLANTS=[["Moringa oleifera","Moringa","Quercetin"],["Azadirachta indica","Neem","Azadirachtin"],["Curcuma longa","Turmeric","Curcumin"],["Hibiscus sabdariffa","Zobo","Cyanidin"]]
menu=st.sidebar.selectbox("Menu",["Dashboard","Mood Checker","Health Passport","Sugar Checker","Emergency Checker","Period Calculator","Malaria Checker","ORS Checker","MUAC Checker","Immunization Tracker","Pregnancy Calculator","Fever Checker","Genotype Checker","Share BIO","Ask BIO","Quiz","BMI Calculator","BP Checker","Compound","Papers","African Plants","Feedback","About BIO"])
if menu=="Dashboard":
    st.success("BIO v5.4 Mood Checker don land!")
    st.info("Daily Health Tip: "+TIPS[datetime.date.today().timetuple().tm_yday%len(TIPS)])
    a,b,c,d=st.columns(4); a.metric("Mood","Rest Mind"); b.metric("Passport","One Card"); c.metric("Emergency","Go Hospital"); d.metric("Version","5.4")
    show_table(pd.DataFrame({"Feature":["Mood Checker","Health Passport","Sugar Checker","Emergency Checker"],"Use":["Mind health","One card","Diabetes","First aid"]}))
elif menu=="Mood Checker":
    st.header("Mood & Stress Checker")
    st.info("No shame for mind health. This na check-in, no be diagnosis.")
    name=st.text_input("Name","My King")
    sleep=st.number_input("Sleep last night (hours)",0.0,16.0,7.0,step=0.5)
    stress=st.slider("Stress level 0-10",0,10,4)
    mood=st.selectbox("Mood today",["Happy","Okay","Sad","Very sad / empty"])
    appetite=st.selectbox("Appetite",["Normal","Small","No appetite / too much"])
    energy=st.selectbox("Energy",["Good","Tired","Very weak"])
    support=st.selectbox("Person to talk to?",["Yes","No"])
    harm=st.selectbox("Thought to harm yourself?",["No","Yes"])
    if st.button("Check Mood"):
        score=0
        if sleep<6: score+=2
        elif sleep<7: score+=1
        score+=2 if stress>=8 else 1 if stress>=5 else 0
        score+=2 if mood.startswith("Very") else 1 if mood=="Sad" else 0
        score+=1 if appetite!="Normal" else 0
        score+=1 if energy!="Good" else 0
        score+=1 if support=="No" else 0
        result="RED" if harm=="Yes" or score>=6 else "YELLOW" if score>=3 else "GREEN"
        a,b=st.columns(2); a.metric("Score",f"{score}/9"); b.metric("Result",result)
        if harm=="Yes":
            st.error(f"{name}, abeg no stay alone now. Tell trusted person near you sharp, go nearest hospital/emergency, or call local emergency. Your life matter, help dey.")
        elif result=="RED": st.error(f"{name}: Mind don heavy. Talk to trusted person today, clinic/counsellor soon, rest, no alcohol.")
        elif result=="YELLOW": st.warning(f"{name}: Stress dey show. Sleep, waka, reduce load small, talk to person.")
        else: st.success(f"{name}: GREEN check-in. Continue sleep, waka, good people around you.")
        st.info("Breathing 4-4-4: breathe in 4 seconds, hold 4, breathe out 4. Repeat 4 times.")
        rows=[["Sleep",f"{sleep:g} hours","Aim 7-9 hours"],["Stress",str(stress)+"/10","Breathe, rest, one task at a time"],["Mood",mood,"Talk, sun, waka"],["Appetite",appetite,"Small regular food, water"],["Energy",energy,"Rest, check fever/sugar if weak"],["Support",support,"Trusted person na medicine too"]]
        show_table(pd.DataFrame(rows,columns=["Area","Your Answer","Advice"]))
        msg=f"BIO Mood {name} Score {score}/9 {result} Sleep {sleep:g}h Stress {stress}/10\nhttps://miracle-bio-app.streamlit.app/"
        st.code(msg); st.write("Share: https://wa.me/?text="+urllib.parse.quote(msg))
        st.download_button("Download Mood Result",msg,"BIO_Mood.txt")
elif menu=="Health Passport":
    name=st.text_input("Name","My King"); genotype=st.selectbox("Genotype",["AA","AS","SS"]); blood=st.selectbox("Blood",["O+","A+","B+","AB+"])
    if st.button("Create Health Passport"):
        show_table(pd.DataFrame({"Item":["Name","Genotype","Blood"],"Result":[name,genotype,blood]}))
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
    msg="BIO v5.4 Mood + Passport\nhttps://miracle-bio-app.streamlit.app/"; st.code(msg); st.write("https://wa.me/?text="+urllib.parse.quote(msg))
elif menu=="Ask BIO":
    q=st.text_input("Question","wetin be stress")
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
    q=st.text_input("Topic","mental health Nigeria")
    if st.button("Search"): show_papers(q)
elif menu=="African Plants": show_table(pd.DataFrame(PLANTS,columns=["Plant","Common","Compound"]))
elif menu=="Feedback":
    name=st.text_input("Name","My King")
    if st.button("Submit Feedback"): st.success("Thank you "+name); st.balloons()
else: st.success("BIO v5.4 Built in Nigeria, for the World")
