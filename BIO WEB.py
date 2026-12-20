import streamlit as st, urllib.parse, urllib.request, json, re, html, datetime
import pandas as pd
st.set_page_config(page_title="BIO v5.1", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")
def show_table(df):
    df=df.copy(); df.index=range(1,len(df)+1); df.index.name="No"; st.dataframe(df)
TIPS=["Know emergency sign.","Know your cycle.","Test malaria before drug.","ORS save pikin.","MUAC below 11.5 red.","Sleep under net."]
EMERGENCY={
"No fit breathe":("Sit am up, loose cloth, hospital NOW, inhaler if asthma and e get own","No give food/water if breathing hard"),
"Chest pain":("Rest, no waka, hospital NOW","No drive yourself"),
"Convulsion":("Turn side, clear sharp thing, time am, hospital","No put spoon/hand for mouth"),
"Faint / no wake":("Lie side, check breathing, shout help, hospital","No pour water for face"),
"Heavy bleeding":("Press clean cloth hard, raise leg if leg bleed, hospital","No remove cloth, add another on top"),
"Snake bite":("Keep body still, remove ring, hospital sharp, remember snake colour","No cut, no suck, no tie tight rope"),
"Burn":("Cool running water 20 minutes, cover clean cloth, hospital if big","No put toothpaste, oil, ice"),
"Poison swallow":("Hospital sharp, carry container/label","No force vomit unless hospital talk"),
"Stroke sign":("Face droop, arm weak, speech hard = hospital NOW, note time","No wait make e pass"),
"None - I just dey learn":("Learn table below, save hospital number","No panic")
}
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/5.1"})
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
ANS={"emergency":"Hospital sharp, first aid table.","period":"Cycle 21-35 days.","malaria":"Test RDT first.","ors":"1 sachet + 1 litre.","snake":"No cut, hospital.","burn":"Cool water 20 minutes."}
QUIZ=[("Convulsion?",["Put spoon","Turn side","Pour water","Hold tongue"],"Turn side"),("Burn?",["Toothpaste","Cool water 20 min","Oil","Ice"],"Cool water 20 min"),("Snake bite?",["Cut am","Suck am","Keep still hospital","Tie rope"],"Keep still hospital"),("Ovulation?",["14 days before next period","Day 1","Never","After period"],"14 days before next period"),("Malaria?",["Plasmodium","Bacteria","Virus","Fungus"],"Plasmodium")]
PLANTS=[["Moringa oleifera","Moringa","Quercetin"],["Azadirachta indica","Neem","Azadirachtin"],["Curcuma longa","Turmeric","Curcumin"],["Hibiscus sabdariffa","Zobo","Cyanidin"]]
menu=st.sidebar.selectbox("Menu",["Dashboard","Emergency Checker","Period Calculator","Malaria Checker","ORS Checker","MUAC Checker","Immunization Tracker","Pregnancy Calculator","Fever Checker","Genotype Checker","Share BIO","Ask BIO","Quiz","BMI Calculator","BP Checker","Compound","Papers","African Plants","Feedback","About BIO"])
if menu=="Dashboard":
    st.success("BIO v5.1 Emergency Checker don land!")
    st.info("Daily Health Tip: "+TIPS[datetime.date.today().timetuple().tm_yday%len(TIPS)])
    a,b,c,d=st.columns(4); a.metric("Emergency","Hospital sharp"); b.metric("Cycle","21-35 days"); c.metric("Malaria","Test first"); d.metric("Version","5.1")
    show_table(pd.DataFrame({"Feature":["Emergency Checker","Period Calculator","Malaria Checker","ORS Checker"],"Use":["First aid","Cycle","Test first","Diarrhea"]}))
elif menu=="Emergency Checker":
    st.header("Emergency Danger Checker")
    st.error("If person dey danger now, no dey read long: shout help, go hospital sharp.")
    name=st.text_input("Patient Name","My King")
    place=st.text_input("Location / Area","Lagos")
    problem=st.selectbox("Wetin dey happen?",list(EMERGENCY.keys()))
    if st.button("Check Emergency"):
        do,dont=EMERGENCY[problem]
        if problem.startswith("None"): st.success(f"{name}: Learn am today, e fit save person tomorrow.")
        else: st.error(f"RED EMERGENCY: {problem} - {name} for {place}")
        a,b=st.columns(2); a.metric("Do First","See below"); b.metric("Result","RED" if not problem.startswith("None") else "LEARN")
        st.success("DO: "+do); st.warning("NO DO: "+dont)
        show_table(pd.DataFrame({"Emergency":list(EMERGENCY.keys())[:-1],"First Action":[v[0] for v in list(EMERGENCY.values())[:-1]],"No Do":[v[1] for v in list(EMERGENCY.values())[:-1]]}))
        msg=f"EMERGENCY BIO: {name} {problem} for {place}. DO: {do}. Need help/hospital now.\nhttps://miracle-bio-app.streamlit.app/"
        st.code(msg); st.write("Share help: https://wa.me/?text="+urllib.parse.quote(msg))
        st.download_button("Download Emergency Card",msg,"BIO_Emergency.txt")
elif menu=="Period Calculator":
    lmp=st.date_input("Last Period Start",value=datetime.date.today()-datetime.timedelta(days=14)); cycle=st.number_input("Cycle Length",21,40,28)
    if st.button("Calculate Period"):
        nxt=lmp+datetime.timedelta(days=int(cycle)); ovu=nxt-datetime.timedelta(days=14)
        st.success(f"Next Period {nxt.strftime('%d %B %Y')} Ovulation {ovu.strftime('%d %B %Y')}")
        show_table(pd.DataFrame({"Cycle":[1,2,3],"Next Period":[(lmp+datetime.timedelta(days=int(cycle)*i)).strftime('%d %b %Y') for i in [1,2,3]]}))
elif menu=="Malaria Checker":
    temp=st.number_input("Temperature C",30.0,45.0,38.5); test=st.selectbox("Malaria Test",["Never test","Positive","Negative"])
    if st.button("Check Malaria"): st.warning(f"{temp:.1f}C test {test}, test first") if temp>=38 else st.success("No fever")
elif menu=="ORS Checker":
    stools=st.number_input("Loose stool today",0,30,6)
    if st.button("Check ORS"): st.success(f"Stool {stools} ORS 1 sachet + 1 litre")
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
    msg="BIO v5.1 Emergency + Period\nhttps://miracle-bio-app.streamlit.app/"; st.code(msg); st.write("https://wa.me/?text="+urllib.parse.quote(msg))
elif menu=="Ask BIO":
    q=st.text_input("Question","wetin do for burn")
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
    q=st.text_input("Topic","emergency first aid Nigeria")
    if st.button("Search"): show_papers(q)
elif menu=="African Plants": show_table(pd.DataFrame(PLANTS,columns=["Plant","Common","Compound"]))
elif menu=="Feedback":
    name=st.text_input("Name","My King")
    if st.button("Submit Feedback"): st.success("Thank you "+name); st.balloons()
else: st.success("BIO v5.1 Built in Nigeria, for the World")
