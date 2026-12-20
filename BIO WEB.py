import streamlit as st, urllib.parse, urllib.request, json, re, html, datetime
import pandas as pd
from collections import Counter
st.set_page_config(page_title="BIO v7.0", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")
def show_table(df):
    df=df.copy(); df.index=range(1,len(df)+1); df.index.name="No"; st.dataframe(df)
TIPS=["Plant when rain stable.","Drink clean water.","Check BP weekly.","Eat beans for protein.","Protein na building block."]
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/7.0"})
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
@st.cache_data(ttl=3600)
def uniprot(name):
    fields="accession,id,protein_name,gene_names,organism_name,length,mass,cc_function,sequence"
    for query in [f"{name} AND organism_id:9606",name]:
        data=get_json(f"https://rest.uniprot.org/uniprotkb/search?query={urllib.parse.quote(query)}&format=json&size=1&fields={fields}")
        if data["results"]: return data["results"][0]
def bp_level(s,d): return "RED" if s>=140 or d>=90 else "YELLOW" if s>=130 or d>=85 else "GREEN"
CROPS={"Maize":["April to June","75cm x 25cm","2 to 3 months","NPK + Urea","2 to 4 tonnes/hectare"],"Cassava":["March to October","100cm x 100cm","9 to 12 months","NPK","15 to 25 tonnes/hectare"],"Yam":["February to April","100cm x 100cm","7 to 9 months","NPK + manure","10 to 20 tonnes/hectare"],"Rice":["June to July","20cm x 20cm","3 to 4 months","NPK + Urea","3 to 5 tonnes/hectare"],"Tomato":["October to February","60cm x 45cm","2 to 3 months","NPK + calcium","15 to 30 tonnes/hectare"]}
RAIN={"North":["May to September","Millet, sorghum, early maize"],"Middle Belt":["April to October","Maize, yam, cassava, rice"],"South":["March to November","Cassava, plantain, vegetables"]}
FOODS={"Beans":[132,9,0.5,24,"Protein + fibre, good for blood"],"Egg":[155,13,11,1,"Complete protein"],"Moringa":[64,9,1,8,"Vitamin A, calcium, iron"],"Groundnut":[567,26,49,16,"Protein + healthy fat, high calorie"],"Fish":[206,22,12,0,"Protein + omega 3"],"Rice":[130,2.7,0.3,28,"Energy, add beans and vegetable"],"Yam":[118,1.5,0.2,28,"Energy + potassium"],"Plantain":[122,1.3,0.4,32,"Potassium + vitamin B6"]}
MICROBES={"Plasmodium":["Parasite","Malaria","Mosquito bite","Test first, ACT medicine"],"E. coli":["Bacteria","Diarrhea, UTI","Dirty water/food","Clean water, clinic if severe"],"Mycobacterium tuberculosis":["Bacteria","Tuberculosis","Air cough","Clinic, long treatment"],"HIV":["Virus","HIV/AIDS","Blood, sex, mother to child","Test, ARV medicine"],"Candida":["Fungus","Thrush","Body normal fungus overgrow","Clinic antifungal"]}
SPECIES={"Moringa":["Plant","Moringa oleifera","Common","Food + medicine"],"Neem":["Plant","Azadirachta indica","Common","Pesticide + medicine"],"African Elephant":["Animal","Loxodonta africana","Endangered","Protect habitat"],"Cross River Gorilla":["Animal","Gorilla gorilla diehli","Critically Endangered","Nigeria/Cameroon forest"],"Baobab":["Plant","Adansonia digitata","Common","Fruit vitamin C"]}
ANS={"bp":"140/90 na high BP.","insulin":"Insulin control blood sugar.","maize":"Plant maize April to June, 75cm x 25cm.","rain":"Middle Belt rain April to October.","water":"Safe water pH 6.5 to 8.5.","beans":"Beans get protein 9g per 100g cooked.","malaria":"Malaria na Plasmodium, test first."}
QUIZ=[("Beans protein?",["9g","0g","50g","1g"],"9g"),("Malaria cause?",["Plasmodium","Virus","Fungus","Worm"],"Plasmodium"),("Maize spacing?",["75cm x 25cm","10cm","2m","None"],"75cm x 25cm"),("Safe water pH?",["6.5 to 8.5","1","12","0"],"6.5 to 8.5"),("Insulin?",["Control sugar","Carry oxygen","Digest fat","Bone"],"Control sugar")]
DAYS=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
menu=st.sidebar.selectbox("Menu",["BIO Big Dashboard","Food Intelligence","Microbe Intelligence","Biodiversity","Environment Intelligence","Agriculture Intelligence","Protein Intelligence","BP Weekly Tracker","Symptom Diary Tracker","Weekly BIO Tracker","Daily BIO Score","Health Passport","Genotype Checker","Share BIO","Ask BIO","Quiz","BMI Calculator","BP Checker","Compound","Papers","Feedback","About BIO"])
if menu=="BIO Big Dashboard":
    st.success("BIO v7.0 Big Dashboard don land!")
    st.info("Daily BIO Tip: "+TIPS[datetime.date.today().timetuple().tm_yday%len(TIPS)])
    a,b,c,d=st.columns(4); a.metric("Health","Trackers"); b.metric("Agriculture","Crop"); c.metric("Environment","Rain"); d.metric("Protein","UniProt")
    a,b,c,d=st.columns(4); a.metric("Food","Nutrition"); b.metric("Microbe","Disease"); c.metric("Biodiversity","Species"); d.metric("Version","7.0")
    show_table(pd.DataFrame({"Sector":["Human Health","Protein Intelligence","Agriculture","Environment","Food","Microbe","Biodiversity","Research Papers"],"Tool":["BP, Symptom, Sugar","UniProt, FASTA","Crop, Soil, Pest","Rain, Water, Flood","Protein, Calorie","Bacteria, Virus","Plant, Animal","Europe PMC"],"Status":["Live"]*8}))
    st.subheader("Search BIO Anything")
    q=st.text_input("Search","insulin")
    if st.button("Search BIO"):
        low=q.lower()
        if any(x in low for x in ["insulin","hemoglobin","albumin","protein","tp53"]): st.success("Go Protein Intelligence menu, search: "+q)
        elif any(x in low for x in ["maize","cassava","yam","rice","tomato","farm"]): st.success("Go Agriculture Intelligence menu, crop: "+q)
        elif any(x in low for x in ["rain","flood","water","pollution","climate"]): st.success("Go Environment Intelligence menu: "+q)
        elif any(x in low for x in ["beans","egg","fish","food","moringa"]): st.success("Go Food Intelligence menu: "+q)
        elif any(x in low for x in ["malaria","hiv","bacteria","virus","tb"]): st.success("Go Microbe Intelligence menu: "+q)
        else:
            ans=next((v for k,v in ANS.items() if k in low),None)
            if ans: st.success(ans)
            else: show_papers(q)
    msg="BIO v7.0 Health + Agriculture + Environment + Protein + Food\nhttps://miracle-bio-app.streamlit.app/"
    st.code(msg); st.write("Share: https://wa.me/?text="+urllib.parse.quote(msg))
elif menu=="Food Intelligence":
    food=st.selectbox("Food",list(FOODS.keys())); grams=st.number_input("Gram",10,1000,100,step=10)
    if st.button("Check Food"):
        cal,protein,fat,carb,benefit=FOODS[food]; factor=grams/100
        st.success(f"{food} {grams}g Protein {protein*factor:.1f}g Calorie {cal*factor:.0f}")
        show_table(pd.DataFrame({"Item":["Food","Amount","Calorie","Protein","Fat","Carbohydrate","Benefit"],"Result":[food,f"{grams}g",f"{cal*factor:.0f} kcal",f"{protein*factor:.1f}g",f"{fat*factor:.1f}g",f"{carb*factor:.1f}g",benefit]}))
        st.balloons()
elif menu=="Microbe Intelligence":
    microbe=st.selectbox("Microbe",list(MICROBES.keys()))
    if st.button("Check Microbe"):
        show_table(pd.DataFrame({"Item":["Microbe","Type","Disease","Transmission","Action"],"Result":[microbe]+MICROBES[microbe]}))
elif menu=="Biodiversity":
    species=st.selectbox("Species",list(SPECIES.keys()))
    if st.button("Check Species"):
        show_table(pd.DataFrame({"Item":["Common Name","Type","Scientific Name","Status","Importance"],"Result":[species]+SPECIES[species]}))
elif menu=="Environment Intelligence":
    tool=st.selectbox("Tool",["Weather & Rain Checker","Water Quality Checker","Air Pollution Checker","Climate & Flood Checker"])
    if tool=="Weather & Rain Checker":
        region=st.selectbox("Region",list(RAIN.keys()),index=1)
        if st.button("Check Rain"): show_table(pd.DataFrame({"Item":["Region","Rain Season","Farm Advice"],"Result":[region]+RAIN[region]}))
    elif tool=="Water Quality Checker":
        ph=st.number_input("pH",3.0,10.0,7.0,step=0.1); clarity=st.selectbox("Clarity",["Clear","Small cloudy","Very dirty"])
        if st.button("Check Water Quality"):
            score=(40 if 6.5<=ph<=8.5 else 15)+(60 if clarity=="Clear" else 30 if clarity=="Small cloudy" else 0)
            st.success(f"Water {score}/100 {'GREEN Safe' if score>=80 else 'YELLOW Treat' if score>=50 else 'RED No drink'}")
    elif tool=="Air Pollution Checker":
        aqi=st.number_input("AQI",0,500,45)
        if st.button("Check Air"): st.success(f"AQI {aqi} {'GREEN' if aqi<=50 else 'YELLOW' if aqi<=100 else 'RED'}")
    else:
        area=st.selectbox("Area",["High ground","Low land","Near river"]); rain=st.selectbox("Rain",["Small","Heavy","Very heavy"])
        if st.button("Check Flood Risk"):
            risk=20+(30 if area!="High ground" else 0)+(30 if rain=="Very heavy" else 15 if rain=="Heavy" else 0)
            st.warning(f"Flood Risk {risk}/100")
elif menu=="Agriculture Intelligence":
    crop=st.selectbox("Crop",list(CROPS.keys()))
    if st.button("Check Crop"):
        show_table(pd.DataFrame({"Item":["Crop","Planting Season","Spacing","Harvest","Fertilizer","Yield"],"Result":[crop]+CROPS[crop]}))
elif menu=="Protein Intelligence":
    name=st.text_input("Protein","Insulin")
    if st.button("Search Protein"):
        try:
            r=uniprot(name); acc=r["primaryAccession"]; seq=r["sequence"]["value"]; length=r["sequence"]["length"]
            pname=r["proteinDescription"]["recommendedName"]["fullName"]["value"]; gene=r.get("genes",[{}])[0].get("geneName",{}).get("value","Not listed")
            func=next((c["texts"][0]["value"] for c in r.get("comments",[]) if c.get("commentType")=="FUNCTION"),"Not listed")
            st.success(f"{pname} | {acc} | {length} aa | {gene}")
            show_table(pd.DataFrame({"Item":["Protein","Accession","Gene","Organism","Length","Function"],"Value":[pname,acc,gene,r["organism"]["scientificName"],str(length),func]}))
            counts=Counter(seq); df=pd.DataFrame({"Amino Acid":list(counts.keys()),"Count":list(counts.values())})
            show_table(df.sort_values("Count",ascending=False)); st.bar_chart(df.set_index("Amino Acid")["Count"],sort=False); st.code(seq[:200])
            st.download_button("Download FASTA",f">{acc} {pname}\n{seq}\n",acc+".fasta")
        except Exception as e: st.error(str(e))
elif menu=="BP Weekly Tracker":
    defaults=[(128,84),(125,82),(122,80),(124,81),(120,79),(118,78),(119,78)]; readings=[]
    for i,day in enumerate(DAYS):
        a,b=st.columns(2); readings.append((a.number_input(f"{day} Systolic",70,250,defaults[i][0]),b.number_input(f"{day} Diastolic",40,150,defaults[i][1])))
    if st.button("Check BP Weekly"):
        avg_s=round(sum(x[0] for x in readings)/7); avg_d=round(sum(x[1] for x in readings)/7)
        df=pd.DataFrame({"Day":DAYS,"Systolic":[s for s,d in readings]}); st.success(f"{avg_s}/{avg_d} {bp_level(avg_s,avg_d)}"); show_table(df); st.line_chart(df.set_index("Day")["Systolic"])
elif menu=="Symptom Diary Tracker":
    symptom=st.selectbox("Symptom",["Headache","Body Pain","Cough"]); scores=[st.slider(day,0,10,[8,7,6,5,4,3,2][i]) for i,day in enumerate(DAYS)]
    if st.button("Check Symptom Diary"):
        df=pd.DataFrame({"Day":DAYS,"Severity":scores}); show_table(df); st.line_chart(df.set_index("Day")["Severity"])
elif menu=="Weekly BIO Tracker":
    scores=[st.slider(day,0,100,[81,75,68,80,72,85,78][i]) for i,day in enumerate(DAYS)]
    if st.button("Calculate Weekly Report"):
        df=pd.DataFrame({"Day":DAYS,"Score":scores}); st.success(f"Average {round(sum(scores)/7)}/100"); show_table(df); st.bar_chart(df.set_index("Day")["Score"],sort=False)
elif menu=="Daily BIO Score":
    sleep=st.number_input("Sleep",0.0,16.0,7.0,step=0.5); water=st.number_input("Water",0.0,6.0,1.5,step=0.5); steps=st.number_input("Steps",0,50000,7000)
    if st.button("Calculate Daily Score"): st.success(f"{sleep:g}h {water:g}L {steps}")
elif menu=="Health Passport":
    name=st.text_input("Name","My King"); g=st.selectbox("Genotype",["AA","AS","SS"]); b=st.selectbox("Blood",["O+","A+","B+","AB+"])
    if st.button("Create Health Passport"): show_table(pd.DataFrame({"Item":["Name","Genotype","Blood"],"Result":[name,g,b]}))
elif menu=="Genotype Checker":
    f=st.selectbox("Father",["AA","AS","SS"],index=1); m=st.selectbox("Mother",["AA","AS","SS"],index=1)
    if st.button("Check Genotype"):
        combos=["".join(sorted(a+b)) for a in f for b in m]
        show_table(pd.DataFrame({"Genotype":["AA","AS","SS"],"Chance %":[combos.count(g)*25 for g in ["AA","AS","SS"]]}))
elif menu=="Share BIO":
    msg="BIO v7.0 Big Dashboard\nhttps://miracle-bio-app.streamlit.app/"; st.code(msg); st.write("https://wa.me/?text="+urllib.parse.quote(msg))
elif menu=="Ask BIO":
    q=st.text_input("Question","beans protein")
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
    s=st.number_input("Systolic",70,250,110); d=st.number_input("Diastolic",40,150,70)
    if st.button("Check BP"): st.success(f"{s}/{d} {bp_level(s,d)}")
elif menu=="Compound":
    name=st.text_input("Compound","Quercetin")
    if st.button("Search"): show_compound(name)
elif menu=="Papers":
    q=st.text_input("Topic","food security Nigeria")
    if st.button("Search"): show_papers(q)
elif menu=="Feedback":
    name=st.text_input("Name","My King")
    if st.button("Submit Feedback"): st.success("Thank you "+name); st.balloons()
else: st.success("BIO v7.0 Health + Protein + Agriculture + Environment + Food + Microbe + Biodiversity")
