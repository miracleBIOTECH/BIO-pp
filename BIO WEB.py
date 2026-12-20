import streamlit as st, urllib.parse, urllib.request, json, re, html, datetime
import pandas as pd
st.set_page_config(page_title="BIO v5.0", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")
def show_table(df):
    df=df.copy(); df.index=range(1,len(df)+1); df.index.name="No"; st.dataframe(df)
TIPS=["Know your cycle.","Test malaria before drug.","ORS save pikin.","MUAC below 11.5 red.","Sleep under net.","Wash hand with soap."]
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/5.0"})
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
ANS={"period":"Cycle 21-35 days normal for many.","ovulation":"About 14 days before next period.","malaria":"Test RDT first.","ors":"1 sachet + 1 litre.","muac":"Below 11.5 red.","pregnancy":"Due LMP+280."}
QUIZ=[("Ovulation?",["14 days before next period","Period day 1","After period end","Never"],"14 days before next period"),("Malaria?",["Plasmodium","Bacteria","Virus","Fungus"],"Plasmodium"),("ORS?",["1 sachet 1 litre","1 cup","No water","Coke"],"1 sachet 1 litre"),("MUAC red?",["Below 11.5 cm","15 cm","20 cm","12.5 cm"],"Below 11.5 cm"),("Fever?",["36C","38C","35C","40C"],"38C")]
PLANTS=[["Moringa oleifera","Moringa","Quercetin"],["Azadirachta indica","Neem","Azadirachtin"],["Curcuma longa","Turmeric","Curcumin"],["Hibiscus sabdariffa","Zobo","Cyanidin"]]
menu=st.sidebar.selectbox("Menu",["Dashboard","Period Calculator","Malaria Checker","ORS Checker","MUAC Checker","Immunization Tracker","Pregnancy Calculator","Fever Checker","Genotype Checker","Share BIO","Ask BIO","Quiz","BMI Calculator","BP Checker","Compound","Papers","African Plants","Feedback","About BIO"])
if menu=="Dashboard":
    st.success("BIO v5.0 Period Calculator don land!")
    st.info("Daily Health Tip: "+TIPS[datetime.date.today().timetuple().tm_yday%len(TIPS)])
    a,b,c,d=st.columns(4); a.metric("Cycle","21-35 days"); b.metric("Malaria","Test first"); c.metric("MUAC","12.5cm+"); d.metric("Version","5.0")
    show_table(pd.DataFrame({"Feature":["Period Calculator","Malaria Checker","ORS Checker","MUAC Checker"],"Use":["Cycle/ovulation","Test first","Diarrhea","Nutrition"]}))
elif menu=="Period Calculator":
    st.header("Period & Ovulation Calculator")
    st.info("Estimate only. No be 100% family planning. Irregular cycle fit change date.")
    name=st.text_input("Name","Queen")
    lmp=st.date_input("Last Period Start Date",value=datetime.date.today()-datetime.timedelta(days=14))
    cycle=st.number_input("Cycle Length (days)",21,40,28)
    period_days=st.number_input("Period Length (days)",2,10,5)
    if st.button("Calculate Period"):
        next_period=lmp+datetime.timedelta(days=int(cycle))
        ovulation=next_period-datetime.timedelta(days=14)
        fertile_start=ovulation-datetime.timedelta(days=5)
        fertile_end=ovulation+datetime.timedelta(days=1)
        a,b,c=st.columns(3)
        a.metric("Next Period",next_period.strftime("%d %b %Y"))
        b.metric("Ovulation",ovulation.strftime("%d %b %Y"))
        c.metric("Cycle",f"{int(cycle)} days")
        st.success(f"{name}: Fertile window {fertile_start.strftime('%d %B %Y')} to {fertile_end.strftime('%d %B %Y')}")
        st.info(f"Period suppose end around {(lmp+datetime.timedelta(days=int(period_days)-1)).strftime('%d %B %Y')}. {(next_period-datetime.date.today()).days} days to next period.")
        rows=[]
        for i in range(3):
            start=lmp+datetime.timedelta(days=int(cycle)*(i+1))
            rows.append({"Cycle":i+1,"Next Period":start.strftime("%d %b %Y"),"Ovulation":(start-datetime.timedelta(days=14)).strftime("%d %b %Y")})
        show_table(pd.DataFrame(rows))
        st.warning("Miss period 7 days+ : do pregnancy test. Heavy bleeding, severe pain, bleeding between period, period pass 7 days = clinic.")
        msg=f"BIO Period {name} Next {next_period} Ovulation {ovulation} Fertile {fertile_start} to {fertile_end}\nhttps://miracle-bio-app.streamlit.app/"
        st.code(msg); st.write("Share: https://wa.me/?text="+urllib.parse.quote(msg))
        st.download_button("Download Period Result",msg,"BIO_Period.txt")
elif menu=="Malaria Checker":
    temp=st.number_input("Temperature C",30.0,45.0,38.5); test=st.selectbox("Malaria Test",["Never test","Positive","Negative"])
    if st.button("Check Malaria"):
        st.warning(f"{temp:.1f}C Fever, test {test}. Test first before drug.") if temp>=38 else st.success("No fever")
        show_table(pd.DataFrame({"Step":["Test","Treat","Prevent"],"Action":["RDT first","Finish dose","Net"]}))
elif menu=="ORS Checker":
    stools=st.number_input("Loose stool today",0,30,6)
    if st.button("Check ORS"):
        st.success(f"Stool {stools} ORS 1 sachet + 1 litre")
        show_table(pd.DataFrame({"Sign":["Thirst","Eyes","Urine"],"Watch":["Very thirsty","Sunken","No urine"]}))
elif menu=="MUAC Checker":
    muac=st.number_input("MUAC cm",5.0,25.0,11.0,step=0.1)
    if st.button("Check MUAC"):
        st.success(f"{muac}cm {'RED' if muac<11.5 else 'YELLOW' if muac<12.5 else 'GREEN'}")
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
    msg="BIO v5.0 Period + Malaria\nhttps://miracle-bio-app.streamlit.app/"; st.code(msg); st.write("https://wa.me/?text="+urllib.parse.quote(msg))
elif menu=="Ask BIO":
    q=st.text_input("Question","wetin be ovulation")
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
    q=st.text_input("Topic","menstrual health Nigeria")
    if st.button("Search"): show_papers(q)
elif menu=="African Plants": show_table(pd.DataFrame(PLANTS,columns=["Plant","Common","Compound"]))
elif menu=="Feedback":
    name=st.text_input("Name","My King")
    if st.button("Submit Feedback"): st.success("Thank you "+name); st.balloons()
else: st.success("BIO v5.0 Built in Nigeria, for the World")
