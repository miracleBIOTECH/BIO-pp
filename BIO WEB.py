import streamlit as st, urllib.parse, urllib.request, json, re, html, datetime
import pandas as pd
st.set_page_config(page_title="BIO v5.5", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")
def show_table(df):
    df=df.copy(); df.index=range(1,len(df)+1); df.index.name="No"; st.dataframe(df)
TIPS=["Drink water before thirst.","Rest mind, rest body.","Carry Health Passport.","Check sugar.","Know emergency sign.","Waka 30 minutes."]
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/5.5"})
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
ANS={"water":"About 35ml per kg, adjust heat/activity.","mood":"Sleep, waka, talk.","stress":"Breathe 4-4-4.","sugar":"Fasting below 100.","malaria":"Test first.","ors":"1 sachet + 1 litre."}
QUIZ=[("Urine good colour?",["Pale yellow","Dark brown","Red","No urine"],"Pale yellow"),("Adult sleep?",["7-9 hours","2 hours","20 hours","None"],"7-9 hours"),("Fasting sugar?",["Below 100","200","300","500"],"Below 100"),("ORS?",["1 sachet 1 litre","1 cup","No water","Coke"],"1 sachet 1 litre"),("Malaria?",["Plasmodium","Bacteria","Virus","Fungus"],"Plasmodium")]
PLANTS=[["Moringa oleifera","Moringa","Quercetin"],["Azadirachta indica","Neem","Azadirachtin"],["Curcuma longa","Turmeric","Curcumin"],["Hibiscus sabdariffa","Zobo","Cyanidin"]]
menu=st.sidebar.selectbox("Menu",["Dashboard","Water Checker","Mood Checker","Health Passport","Sugar Checker","Emergency Checker","Period Calculator","Malaria Checker","ORS Checker","MUAC Checker","Immunization Tracker","Pregnancy Calculator","Fever Checker","Genotype Checker","Share BIO","Ask BIO","Quiz","BMI Calculator","BP Checker","Compound","Papers","African Plants","Feedback","About BIO"])
if menu=="Dashboard":
    st.success("BIO v5.5 Water Checker don land!")
    st.info("Daily Health Tip: "+TIPS[datetime.date.today().timetuple().tm_yday%len(TIPS)])
    a,b,c,d=st.columns(4); a.metric("Water","Drink Daily"); b.metric("Mood","Rest Mind"); c.metric("Passport","One Card"); d.metric("Version","5.5")
    show_table(pd.DataFrame({"Feature":["Water Checker","Mood Checker","Health Passport","Sugar Checker"],"Use":["Hydration","Mind health","One card","Diabetes"]}))
elif menu=="Water Checker":
    st.header("Water / Hydration Checker")
    st.info("Estimate for healthy adult. Kidney/heart patient follow doctor water limit.")
    name=st.text_input("Name","My King")
    weight=st.number_input("Weight kg",30.0,200.0,70.0)
    activity=st.selectbox("Activity",["Normal day","Active / waka plenty","Sport / hard work"])
    heat=st.selectbox("Heat",["Normal","Hot Lagos sun","Very hot / sweat plenty"])
    urine=st.selectbox("Urine Colour",["Pale yellow","Yellow","Dark yellow","Very dark / no urine"])
    drank=st.number_input("Water wey you don drink today (litres)",0.0,10.0,1.0,step=0.25)
    if st.button("Check Water"):
        litres=weight*0.035
        litres+=0.5 if activity.startswith("Active") else 1.0 if activity.startswith("Sport") else 0
        litres+=0.5 if heat.startswith("Hot") else 1.0 if heat.startswith("Very") else 0
        cups=litres/0.25; sachets=litres/0.5; remaining=max(0,litres-drank)
        result="RED" if urine.startswith("Very") else "YELLOW" if urine in ["Yellow","Dark yellow"] or drank<litres*0.5 else "GREEN"
        a,b,c=st.columns(3); a.metric("Target",f"{litres:.1f} L"); b.metric("Sachets 50cl",f"{sachets:.0f}"); c.metric("Result",result)
        st.info(f"{name}: About {cups:.0f} cups (250ml) today. You don drink {drank:g}L, remain about {remaining:.1f}L.")
        if result=="RED": st.error("Very dark/no urine danger: drink water if you fit, clinic sharp especially if weak, dizzy, vomit, fever.")
        elif result=="YELLOW": st.warning("Body dey ask water. Drink small small, check urine colour later.")
        else: st.success("GREEN hydration. Continue drink spread for day, no force too much at once.")
        per=litres/6
        rows=[["Morning wake",f"{per:.2f} L"],["Breakfast",f"{per:.2f} L"],["Midday",f"{per:.2f} L"],["Afternoon",f"{per:.2f} L"],["Evening",f"{per:.2f} L"],["Night small",f"{per:.2f} L"]]
        show_table(pd.DataFrame(rows,columns=["Time","Drink"]))
        msg=f"BIO Water {name} Target {litres:.1f}L Sachets {sachets:.0f} Urine {urine} {result}\nhttps://miracle-bio-app.streamlit.app/"
        st.code(msg); st.write("Share: https://wa.me/?text="+urllib.parse.quote(msg))
        st.download_button("Download Water Result",msg,"BIO_Water.txt")
elif menu=="Mood Checker":
    sleep=st.number_input("Sleep hours",0.0,16.0,7.0); stress=st.slider("Stress",0,10,4)
    if st.button("Check Mood"): st.success(f"Sleep {sleep:g}h Stress {stress}/10 {'GREEN' if sleep>=7 and stress<5 else 'YELLOW'}")
elif menu=="Health Passport":
    name=st.text_input("Name","My King"); genotype=st.selectbox("Genotype",["AA","AS","SS"]); blood=st.selectbox("Blood",["O+","A+","B+","AB+"])
    if st.button("Create Health Passport"): show_table(pd.DataFrame({"Item":["Name","Genotype","Blood"],"Result":[name,genotype,blood]}))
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
    msg="BIO v5.5 Water + Mood\nhttps://miracle-bio-app.streamlit.app/"; st.code(msg); st.write("https://wa.me/?text="+urllib.parse.quote(msg))
elif menu=="Ask BIO":
    q=st.text_input("Question","how much water")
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
    q=st.text_input("Topic","hydration Nigeria heat")
    if st.button("Search"): show_papers(q)
elif menu=="African Plants": show_table(pd.DataFrame(PLANTS,columns=["Plant","Common","Compound"]))
elif menu=="Feedback":
    name=st.text_input("Name","My King")
    if st.button("Submit Feedback"): st.success("Thank you "+name); st.balloons()
else: st.success("BIO v5.5 Built in Nigeria, for the World")
