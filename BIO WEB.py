import streamlit as st, urllib.parse, urllib.request, json, re, html, datetime
import pandas as pd
from collections import Counter
st.set_page_config(page_title="BIO v7.0", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")
def show_table(df):
    df=df.copy(); df.index=range(1,len(df)+1); df.index.name="No"; st.dataframe(df)
TIPS=["Search anything for Dashboard.","Plant when rain stable.","Drink clean water.","Check BP weekly.","Protein na building block."]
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
def show_protein(name):
    r=uniprot(name); acc=r["primaryAccession"]; seq=r["sequence"]["value"]; length=r["sequence"]["length"]
    pname=r["proteinDescription"]["recommendedName"]["fullName"]["value"]; gene=r.get("genes",[{}])[0].get("geneName",{}).get("value","Not listed")
    func=next((c["texts"][0]["value"] for c in r.get("comments",[]) if c.get("commentType")=="FUNCTION"),"Not listed")
    st.success(f"{pname} | {acc} | {length} aa | Gene {gene}")
    show_table(pd.DataFrame({"Item":["Protein","Accession","Gene","Organism","Length","Function"],"Value":[pname,acc,gene,r["organism"]["scientificName"],str(length),func]}))
    counts=Counter(seq); df=pd.DataFrame({"Amino Acid":list(counts.keys()),"Count":list(counts.values())}); df["Percent"]=round(df["Count"]/length*100,1)
    show_table(df.sort_values("Count",ascending=False)); st.bar_chart(df.set_index("Amino Acid")["Count"],sort=False); st.code(seq[:200])
    st.download_button("Download FASTA",f">{acc} {pname}\n{seq}\n",acc+".fasta")
def bp_level(s,d): return "RED" if s>=140 or d>=90 else "YELLOW" if s>=130 or d>=85 else "GREEN"
CROPS={"Maize":["April to June","75cm x 25cm","2 to 3 months","NPK + Urea","2 to 4 tonnes/hectare"],"Cassava":["March to October","100cm x 100cm","9 to 12 months","NPK low nitrogen","15 to 25 tonnes/hectare"],"Yam":["February to April","100cm x 100cm mound","7 to 9 months","NPK + organic manure","10 to 20 tonnes/hectare"],"Rice":["June to July","20cm x 20cm","3 to 4 months","NPK + Urea","3 to 5 tonnes/hectare"],"Tomato":["October to February","60cm x 45cm","2 to 3 months","NPK + calcium","15 to 30 tonnes/hectare"],"Beans":["July to August","60cm x 30cm","2 to 3 months","Low nitrogen","1 to 2 tonnes/hectare"]}
PESTS={"Maize Fall Armyworm":["Leaf holes, caterpillar","Neem, hand pick, approved insecticide"],"Cassava Mosaic":["Yellow mosaic leaf","Clean stem, remove infected plant"]}
LIVESTOCK={"Goat":["PPR vaccine yearly","Grass, legume, concentrate"],"Chicken":["Newcastle, Gumboro","Starter, grower, layer feed"],"Cattle":["CBPP, FMD","Grass, hay, mineral lick"]}
RAIN={"North":["May to September","Plant early maize, millet, sorghum"],"Middle Belt":["April to October","Good for maize, yam, cassava, rice"],"South":["March to November","Cassava, plantain, oil palm"]}
WASTE={"Plastic":["Recycle, no burn","500 years"],"Food Waste":["Compost manure","1 month"],"Battery":["Hazardous collection","100 years"]}
FOOD={"Beans":[347,21,0.5,60,"Folate, iron, fiber"],"Egg":[155,13,11,1,"Vitamin D, choline"],"Moringa Leaf":[64,9,1,8,"Vitamin A, C, calcium"],"Groundnut":[567,26,49,16,"Healthy fat, protein"],"Sweet Potato":[86,1.6,0.1,20,"Vitamin A, fiber"],"Fish":[206,22,12,0,"Omega 3, protein"]}
MICROBE={"Plasmodium":["Parasite","Malaria","Mosquito bite, test before treatment"],"E. coli":["Bacteria","Diarrhea, UTI","Clean water, hand wash"],"HIV":["Virus","AIDS","Test, ARV treatment"],"Candida":["Fungus","Thrush","Keep dry, antifungal if doctor advice"],"TB Bacteria":["Bacteria","Tuberculosis","Cough 2 weeks, test clinic"]}
BIO_DIVERSITY={"Moringa":["Plant","Nigeria wide","Food, medicine, nutrition"],"Neem":["Plant","North and Middle Belt","Pesticide, medicine"],"African Elephant":["Animal","Yankari, protected area","Endangered, protect habitat"],"Pangolin":["Animal","Forest Nigeria","Endangered, no hunt"],"Baobab":["Plant","North Nigeria","Fruit, vitamin C"]}
ANS={"bp":"140/90 na high BP.","protein":"Protein na building block.","insulin":"Insulin control blood sugar.","maize":"Plant maize April to June, 75cm x 25cm.","rain":"Middle Belt rain April to October.","water":"Safe water pH 6.5 to 8.5.","beans":"Beans get 21g protein per 100g.","malaria":"Malaria na Plasmodium, test before treatment."}
QUIZ=[("Beans protein?",["21g","1g","50g","0g"],"21g"),("Safe water pH?",["6.5 to 8.5","1 to 2","12 to 14","0"],"6.5 to 8.5"),("Maize spacing?",["75cm x 25cm","10cm","2m","None"],"75cm x 25cm"),("Malaria cause?",["Plasmodium","E. coli","Candida","HIV"],"Plasmodium"),("High BP?",["140/90","90/60","100/70","110/75"],"140/90")]
PLANTS=[["Moringa oleifera","Moringa","Quercetin"],["Azadirachta indica","Neem","Azadirachtin"],["Curcuma longa","Turmeric","Curcumin"],["Hibiscus sabdariffa","Zobo","Cyanidin"]]
DAYS=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
menu=st.sidebar.selectbox("Menu",["Dashboard","Food Intelligence","Microbe Intelligence","Biodiversity","Environment Intelligence","Agriculture Intelligence","Protein Intelligence","BP Weekly Tracker","Symptom Diary Tracker","Clinic Appointment Tracker","Weight & Waist Tracker","Medicine Reminder Tracker","Habit Streak Tracker","Weekly BIO Tracker","Daily BIO Score","Food Plate Checker","Sleep Checker","Exercise Checker","Water Checker","Mood Checker","Health Passport","Sugar Checker","Emergency Checker","Period Calculator","Malaria Checker","ORS Checker","MUAC Checker","Immunization Tracker","Pregnancy Calculator","Fever Checker","Genotype Checker","Share BIO","Ask BIO","Quiz","BMI Calculator","BP Checker","Compound","Papers","African Plants","Feedback","About BIO"])
if menu=="Dashboard":
    st.success("BIO v7.0 Big Dashboard don land!")
    st.info("Daily BIO Tip: "+TIPS[datetime.date.today().timetuple().tm_yday%len(TIPS)])
    a,b,c,d=st.columns(4); a.metric("Health","Live"); b.metric("Agriculture","Live"); c.metric("Environment","Live"); d.metric("Version","7.0")
    a,b,c,d=st.columns(4); a.metric("Protein","UniProt"); b.metric("Food","Nutrition"); c.metric("Microbe","Live"); d.metric("Biodiversity","Live")
    show_table(pd.DataFrame({"Sector":["Human Health","Protein","Agriculture","Environment","Food","Microbe","Biodiversity"],"Status":["Live","Live","Live","Live","Live v7.0","Live v7.0","Live v7.0"]}))
    st.subheader("Universal BIO Search")
    q=st.text_input("Search Anything","insulin")
    if st.button("Search BIO"):
        key=q.strip().lower()
        try:
            if key.title() in CROPS:
                s=CROPS[key.title()]; st.success(key.title()); show_table(pd.DataFrame({"Item":["Crop","Season","Spacing","Harvest","Fertilizer","Yield"],"Result":[key.title()]+s}))
            elif key.title() in FOOD:
                f=FOOD[key.title()]; st.success(key.title()); show_table(pd.DataFrame({"Item":["Food","Calories","Protein g","Fat g","Carb g","Benefit"],"Result":[key.title()]+[str(x) for x in f]}))
            elif key in ANS: st.success(ANS[key])
            else: show_protein(q)
            st.balloons()
        except Exception:
            show_papers(q)
elif menu=="Food Intelligence":
    food=st.selectbox("Food",list(FOOD.keys())); grams=st.number_input("Grams",10,1000,100,step=10)
    if st.button("Check Food"):
        cal,protein,fat,carb,benefit=FOOD[food]; factor=grams/100
        st.success(f"{food} {grams}g Protein {protein*factor:.1f}g")
        show_table(pd.DataFrame({"Item":["Food","Amount","Calories","Protein","Fat","Carb","Benefit"],"Result":[food,f"{grams}g",f"{cal*factor:.0f}",f"{protein*factor:.1f}g",f"{fat*factor:.1f}g",f"{carb*factor:.1f}g",benefit]}))
        df=pd.DataFrame({"Nutrient":["Protein","Fat","Carb"],"Grams":[protein*factor,fat*factor,carb*factor]})
        st.bar_chart(df.set_index("Nutrient")["Grams"],sort=False); st.balloons()
elif menu=="Microbe Intelligence":
    microbe=st.selectbox("Microbe",list(MICROBE.keys()))
    if st.button("Check Microbe"):
        kind,disease,advice=MICROBE[microbe]; st.warning(microbe)
        show_table(pd.DataFrame({"Item":["Microbe","Type","Disease","Advice"],"Result":[microbe,kind,disease,advice]}))
elif menu=="Biodiversity":
    species=st.selectbox("Species",list(BIO_DIVERSITY.keys()))
    if st.button("Check Species"):
        kind,place,use=BIO_DIVERSITY[species]; st.success(species)
        show_table(pd.DataFrame({"Item":["Species","Type","Where","Use / Protection"],"Result":[species,kind,place,use]}))
elif menu=="Environment Intelligence":
    tool=st.selectbox("Tool",["Weather & Rain Checker","Water Quality Checker","Air Pollution Checker","Waste & Recycling","Climate & Flood Checker"])
    if tool=="Weather & Rain Checker":
        region=st.selectbox("Region",list(RAIN.keys()),index=1)
        if st.button("Check Rain"): show_table(pd.DataFrame({"Item":["Region","Rain Season","Advice"],"Result":[region]+RAIN[region]}))
    elif tool=="Water Quality Checker":
        ph=st.number_input("pH",3.0,10.0,7.0,step=0.1)
        if st.button("Check Water Quality"): st.success(f"pH {ph} {'GREEN Safe' if 6.5<=ph<=8.5 else 'YELLOW Treat'}")
    elif tool=="Air Pollution Checker":
        aqi=st.number_input("AQI",0,500,45)
        if st.button("Check Air"): st.success(f"AQI {aqi} {'GREEN' if aqi<=50 else 'YELLOW' if aqi<=100 else 'RED'}")
    elif tool=="Waste & Recycling":
        waste=st.selectbox("Waste",list(WASTE.keys()))
        if st.button("Check Waste"): show_table(pd.DataFrame({"Item":["Waste","Advice","Decay"],"Result":[waste]+WASTE[waste]}))
    else:
        area=st.selectbox("Area",["High ground","Low land","Near river"])
        if st.button("Check Flood Risk"): st.warning(area+" flood advice: clear gutter, move high")
elif menu=="Agriculture Intelligence":
    tool=st.selectbox("Farm Tool",["Crop Checker","Soil Checker","Pest & Disease","Livestock Checker","Farm Calculator"])
    if tool=="Crop Checker":
        crop=st.selectbox("Crop",list(CROPS.keys()))
        if st.button("Check Crop"): show_table(pd.DataFrame({"Item":["Crop","Season","Spacing","Harvest","Fertilizer","Yield"],"Result":[crop]+CROPS[crop]}))
    elif tool=="Soil Checker":
        ph=st.number_input("Soil pH",3.0,10.0,6.5,step=0.1)
        if st.button("Check Soil"): st.success(f"pH {ph}")
    elif tool=="Pest & Disease":
        pest=st.selectbox("Pest",list(PESTS.keys()))
        if st.button("Check Pest"): show_table(pd.DataFrame({"Item":["Problem","Sign","Control"],"Result":[pest]+PESTS[pest]}))
    elif tool=="Livestock Checker":
        animal=st.selectbox("Animal",list(LIVESTOCK.keys()))
        if st.button("Check Livestock"): show_table(pd.DataFrame({"Item":["Animal","Vaccine","Feed"],"Result":[animal]+LIVESTOCK[animal]}))
    else:
        crop=st.selectbox("Crop",list(CROPS.keys())); hectares=st.number_input("Hectare",0.1,1000.0,1.0,step=0.5)
        cost=st.number_input("Cost per Hectare",0,10000000,300000,step=10000); price=st.number_input("Sale per Hectare",0,20000000,800000,step=10000)
        if st.button("Calculate Farm"): st.success(f"{crop} Profit N{int((price-cost)*hectares):,}")
elif menu=="Protein Intelligence":
    name=st.text_input("Protein Name","Insulin")
    if st.button("Search Protein"):
        try: show_protein(name)
        except Exception as e: st.error("Protein no found. "+str(e))
elif menu=="BP Weekly Tracker":
    defaults=[(128,84),(125,82),(122,80),(124,81),(120,79),(118,78),(119,78)]; readings=[]
    for i,day in enumerate(DAYS):
        a,b=st.columns(2); readings.append((a.number_input(f"{day} Systolic",70,250,defaults[i][0]),b.number_input(f"{day} Diastolic",40,150,defaults[i][1])))
    if st.button("Check BP Weekly"):
        avg_s=round(sum(x[0] for x in readings)/7); avg_d=round(sum(x[1] for x in readings)/7)
        df=pd.DataFrame({"Day":DAYS,"Systolic":[s for s,d in readings]}); st.success(f"Average {avg_s}/{avg_d} {bp_level(avg_s,avg_d)}"); show_table(df); st.line_chart(df.set_index("Day")["Systolic"])
elif menu=="Symptom Diary Tracker":
    symptom=st.selectbox("Symptom",["Headache","Body Pain","Cough"]); scores=[st.slider(f"{day} Severity",0,10,[8,7,6,5,4,3,2][i]) for i,day in enumerate(DAYS)]
    if st.button("Check Symptom Diary"):
        df=pd.DataFrame({"Day":DAYS,"Severity":scores}); show_table(df); st.line_chart(df.set_index("Day")["Severity"])
elif menu=="Clinic Appointment Tracker":
    appt=st.date_input("Appointment",value=datetime.date.today()+datetime.timedelta(days=3))
    if st.button("Check Appointment"): st.success(f"{(appt-datetime.date.today()).days} days remain")
elif menu=="Weight & Waist Tracker":
    weights=[st.number_input(f"{day} Weight",30.0,250.0,[72.0,71.8,71.5,71.6,71.2,71.0,70.8][i],step=0.1) for i,day in enumerate(DAYS)]
    if st.button("Check Weight & Waist"):
        df=pd.DataFrame({"Day":DAYS,"Weight kg":weights}); show_table(df); st.line_chart(df.set_index("Day")["Weight kg"])
elif menu=="Medicine Reminder Tracker":
    done=[st.checkbox(x,value=i<2) for i,x in enumerate(["Morning","Afternoon","Night"])]
    if st.button("Check Medicine Reminder"): st.success(f"{sum(done)}/3")
elif menu=="Habit Streak Tracker":
    done=[st.checkbox(h,value=i<5) for i,h in enumerate(["Drink Water","Waka","Eat Vegetable","Sleep Early","No Soda","Fruit","No Smoking"])]
    if st.button("Check Habit Streak"): st.success(f"{sum(done)}/7")
elif menu=="Weekly BIO Tracker":
    scores=[st.slider(f"{day} Score",0,100,[81,75,68,80,72,85,78][i]) for i,day in enumerate(DAYS)]
    if st.button("Calculate Weekly Report"):
        df=pd.DataFrame({"Day":DAYS,"Score":scores}); st.success(f"Average {round(sum(scores)/7)}/100"); show_table(df); st.bar_chart(df.set_index("Day")["Score"],sort=False)
elif menu=="Daily BIO Score":
    sleep=st.number_input("Sleep",0.0,16.0,7.0,step=0.5); water=st.number_input("Water",0.0,6.0,1.5,step=0.5); steps=st.number_input("Steps",0,50000,7000)
    if st.button("Calculate Daily Score"): st.success(f"{sleep:g}h {water:g}L {steps} steps")
elif menu=="Food Plate Checker":
    main=st.selectbox("Food",["Rice","Beans","Swallow"])
    if st.button("Check Food Plate"): st.success(main)
elif menu=="Sleep Checker":
    bed=st.time_input("Sleep",value=datetime.time(23,0)); wake=st.time_input("Wake",value=datetime.time(6,0))
    if st.button("Check Sleep"):
        s=datetime.datetime.combine(datetime.date.today(),bed); e=datetime.datetime.combine(datetime.date.today(),wake)
        if e<=s: e+=datetime.timedelta(days=1)
        st.success(f"{(e-s).total_seconds()/3600:.1f} hours")
elif menu=="Exercise Checker":
    steps=st.number_input("Steps",0,50000,5000)
    if st.button("Check Exercise"): st.success(str(steps))
elif menu=="Water Checker":
    w=st.number_input("Weight",30.0,200.0,70.0)
    if st.button("Check Water"): st.success(f"{w*0.035:.1f}L")
elif menu=="Mood Checker":
    mood=st.slider("Mood",0,10,7)
    if st.button("Check Mood"): st.success(f"{mood}/10")
elif menu=="Health Passport":
    name=st.text_input("Name","My King"); g=st.selectbox("Genotype",["AA","AS","SS"]); b=st.selectbox("Blood",["O+","A+","B+","AB+"])
    if st.button("Create Health Passport"): show_table(pd.DataFrame({"Item":["Name","Genotype","Blood"],"Result":[name,g,b]}))
elif menu=="Sugar Checker":
    v=st.number_input("Sugar",40.0,600.0,90.0)
    if st.button("Check Sugar"): st.success(str(v))
elif menu=="Emergency Checker":
    p=st.selectbox("Emergency",["Convulsion","Burn","Snake bite","Chest pain"])
    if st.button("Check Emergency"): st.error(p+" Go Hospital")
elif menu=="Period Calculator":
    lmp=st.date_input("Last Period",value=datetime.date.today()-datetime.timedelta(days=14)); cycle=st.number_input("Cycle",21,40,28)
    if st.button("Calculate Period"): st.success(str(lmp+datetime.timedelta(days=int(cycle))))
elif menu=="Malaria Checker":
    t=st.number_input("Temp",30.0,45.0,38.5)
    if st.button("Check Malaria"): st.warning("Test first") if t>=38 else st.success("No fever")
elif menu=="ORS Checker":
    if st.button("Check ORS"): st.success("1 sachet + 1 litre")
elif menu=="MUAC Checker":
    m=st.number_input("MUAC",5.0,25.0,11.0,step=0.1)
    if st.button("Check MUAC"): st.success(str(m))
elif menu=="Immunization Tracker":
    if st.button("Check Immunization"): show_table(pd.DataFrame({"Age":["Birth","6 Weeks","9 Months"],"Vaccine":["BCG","Penta1","Measles"]}))
elif menu=="Pregnancy Calculator":
    lmp=st.date_input("LMP",value=datetime.date.today()-datetime.timedelta(days=84))
    if st.button("Calculate Due Date"): st.success(str(lmp+datetime.timedelta(days=280)))
elif menu=="Fever Checker":
    v=st.number_input("Temp",30.0,45.0,38.5)
    if st.button("Check Fever"): st.success(f"{v:.1f}C")
elif menu=="Genotype Checker":
    f=st.selectbox("Father",["AA","AS","SS"],index=1); m=st.selectbox("Mother",["AA","AS","SS"],index=1)
    if st.button("Check Genotype"):
        combos=["".join(sorted(a+b)) for a in f for b in m]
        show_table(pd.DataFrame({"Genotype":["AA","AS","SS"],"Chance %":[combos.count(g)*25 for g in ["AA","AS","SS"]]}))
elif menu=="Share BIO":
    msg="BIO v7.0 Health + Agriculture + Environment + Protein + Food\nhttps://miracle-bio-app.streamlit.app/"; st.code(msg); st.write("https://wa.me/?text="+urllib.parse.quote(msg))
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
    q=st.text_input("Topic","food nutrition Nigeria")
    if st.button("Search"): show_papers(q)
elif menu=="African Plants": show_table(pd.DataFrame(PLANTS,columns=["Plant","Common","Compound"]))
elif menu=="Feedback":
    name=st.text_input("Name","My King")
    if st.button("Submit Feedback"): st.success("Thank you "+name); st.balloons()
else: st.success("BIO v7.0 Health + Protein + Agriculture + Environment + Food + Microbe + Biodiversity. Built in Nigeria, for the World")
