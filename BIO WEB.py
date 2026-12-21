import streamlit as st, urllib.parse, urllib.request, json, re, html, datetime
import pandas as pd
from collections import Counter
st.set_page_config(page_title="BIO v7.6", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")
def show_table(df):
    df=df.copy(); df.index=range(1,len(df)+1); df.index.name="No"; st.dataframe(df)
def money(n): return f"N{n:,.0f}"
TIPS=["Calculate profit before you start business.","Plant tree cool environment.","Goat need clean water.","Check BP weekly.","No take drug anyhow."]
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/7.6"})
    with urllib.request.urlopen(req,timeout=25) as r: return json.loads(r.read().decode())
def clean(t): return re.sub(r"<[^>]+>","",html.unescape(t or "")).strip()
def show_compound(name):
    s=urllib.parse.quote(name.strip()); props="MolecularFormula,MolecularWeight,XLogP,TPSA,SMILES,IUPACName"
    p=get_json(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{s}/property/{props}/JSON")["PropertyTable"]["Properties"][0]
    cid=get_json(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{s}/cids/JSON")["IdentifierList"]["CID"][0]
    st.success(f"{name} CID {cid}"); st.image(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{cid}/PNG")
    show_table(pd.DataFrame({"Item":list(p.keys()),"Value":[str(v) for v in p.values()]}))
def show_papers(q):
    for r in get_json(f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={urllib.parse.quote(q)}&format=json&pageSize=10")["resultList"]["result"]:
        st.subheader(clean(r.get("title"))); st.write(clean(r.get("authorString")),r.get("pubYear",""))
def show_protein(name):
    fields="accession,protein_name,gene_names,organism_name,length,sequence"
    r=get_json(f"https://rest.uniprot.org/uniprotkb/search?query={urllib.parse.quote(name+' AND organism_id:9606')}&format=json&size=1&fields={fields}")["results"][0]
    acc=r["primaryAccession"]; seq=r["sequence"]["value"]; pname=r["proteinDescription"]["recommendedName"]["fullName"]["value"]
    st.success(f"{pname} | {acc} | {len(seq)} aa"); st.code(seq[:200])
    counts=Counter(seq); df=pd.DataFrame({"Amino Acid":list(counts.keys()),"Count":list(counts.values())})
    st.bar_chart(df.set_index("Amino Acid")["Count"],sort=False)
def bp_level(s,d): return "RED" if s>=140 or d>=90 else "YELLOW" if s>=130 or d>=85 else "GREEN"
ZONES={"North West":["Sahel Savannah","June to September","Millet sorghum"],"North Central":["Guinea Savannah","April to October","Maize yam"],"South West":["Rainforest","March to November","Cocoa cassava"]}
CITIES={"Kaduna":"North West","Abuja":"North Central","Lagos":"South West"}
ANIMALS={"Goat":["Capra aegagrus hircus","Grass","PPR"],"Chicken":["Gallus gallus","Mash","Newcastle"],"Catfish":["Clarias gariepinus","Feed","Poor water"]}
DRUGS={"Paracetamol":["Pain fever","Max 4000mg/day"]}
GENES={"INS":["Insulin","Chromosome 11","Diabetes"]}
QUIZ=[("Profit formula?",["Revenue-Cost","Cost-Revenue","Revenue+Cost","Cost only"],"Revenue-Cost"),("Kaduna zone?",["North West","South East","South South","North East"],"North West"),("Goat?",["Capra","Bos","Clarias","Gallus"],"Capra"),("INS?",["Insulin","Bone","Fat","Hair"],"Insulin"),("Break even?",["Profit zero","Loss big","Revenue zero","Cost zero"],"Profit zero")]
DAYS=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
def oracle(q):
    low=q.lower(); city=next((k for k in CITIES if k.lower() in low),None)
    if city: show_table(pd.DataFrame({"Item":["City","Zone","Vegetation","Rain","Crop"],"Result":[city,CITIES[city]]+ZONES[CITIES[city]]}))
    elif "poultry" in low or "chicken business" in low: st.success("Use BIO Business Poultry Profit Calculator")
    elif "insulin" in low: show_protein("Insulin")
    else: show_papers(q)
    st.balloons()
menu=st.sidebar.selectbox("Menu",["BIO Big Dashboard","BIO Business Intelligence","Environment & Climate Intelligence","Animal & Plant Intelligence","Medicine & Drug Intelligence","Gene & DNA Intelligence","Protein Intelligence","BP Weekly Tracker","Weekly BIO Tracker","Genotype Checker","Share BIO","Ask BIO","Quiz","BMI Calculator","BP Checker","Compound","Papers","Feedback","About BIO"])
if menu=="BIO Big Dashboard":
    st.success("BIO v7.6 Business Intelligence don land!")
    st.info("Daily BIO Tip: "+TIPS[datetime.date.today().timetuple().tm_yday%len(TIPS)])
    a,b,c,d=st.columns(4); a.metric("Business","Profit"); b.metric("Environment","Live"); c.metric("Animal","Live"); d.metric("Version","7.6")
    a,b,c,d=st.columns(4); a.metric("Medicine","Drug"); b.metric("Gene DNA","Live"); c.metric("Protein","UniProt"); d.metric("Food","Nutrition")
    show_table(pd.DataFrame({"Sector":["Business","Environment","Animal","Medicine","Gene DNA","Protein"],"Status":["Live"]*6}))
    q=st.text_input("Search BIO Anything","Kaduna")
    if st.button("Search BIO"):
        try: oracle(q)
        except Exception as e: st.error(str(e))
elif menu=="BIO Business Intelligence":
    tool=st.selectbox("Business Tool",["Poultry Profit Calculator","Catfish Profit Calculator","Maize Profit Calculator","General Profit Calculator"])
    if tool=="Poultry Profit Calculator":
        birds=st.number_input("Number of Birds",10,10000,100); chick=st.number_input("Chick Price N",0,10000,800)
        feed=st.number_input("Feed Cost Total N",0,10000000,250000); other=st.number_input("Drug/Other Cost N",0,10000000,30000)
        sell=st.number_input("Selling Price per Bird N",0,50000,6000); mortality=st.slider("Mortality %",0,50,5)
        if st.button("Calculate Poultry Profit"):
            cost=birds*chick+feed+other; alive=birds*(100-mortality)/100; revenue=alive*sell; profit=revenue-cost
            st.success(f"Profit {money(profit)} | Revenue {money(revenue)} | Cost {money(cost)}")
            show_table(pd.DataFrame({"Item":["Birds","Alive Birds","Total Cost","Revenue","Profit","Profit per Bird"],"Result":[birds,round(alive),money(cost),money(revenue),money(profit),money(profit/birds)]}))
            msg=f"BIO Poultry {birds} birds Profit {money(profit)}\nhttps://miracle-bio-app.streamlit.app/"
            st.code(msg); st.write("Share: https://wa.me/?text="+urllib.parse.quote(msg)); st.balloons()
    elif tool=="Catfish Profit Calculator":
        fish=st.number_input("Number of Fish",10,20000,500); finger=st.number_input("Fingerling Price N",0,5000,100)
        feed=st.number_input("Feed Cost Total N",0,20000000,400000); sell_kg=st.number_input("Selling Price per Kg N",0,20000,3500)
        weight=st.number_input("Average Weight Kg",0.1,5.0,1.0); mortality=st.slider("Mortality %",0,50,10)
        if st.button("Calculate Catfish Profit"):
            cost=fish*finger+feed; revenue=fish*(100-mortality)/100*weight*sell_kg; profit=revenue-cost
            st.success(f"Profit {money(profit)} Revenue {money(revenue)} Cost {money(cost)}")
            show_table(pd.DataFrame({"Item":["Fish","Total Cost","Revenue","Profit"],"Result":[fish,money(cost),money(revenue),money(profit)]})); st.balloons()
    elif tool=="Maize Profit Calculator":
        hectares=st.number_input("Hectares",0.1,100.0,1.0); cost_ha=st.number_input("Cost per Hectare N",0,5000000,450000)
        bags=st.number_input("Bags per Hectare",1,100,30); price=st.number_input("Price per Bag N",0,500000,60000)
        if st.button("Calculate Maize Profit"):
            cost=hectares*cost_ha; revenue=hectares*bags*price; profit=revenue-cost
            st.success(f"Profit {money(profit)} Revenue {money(revenue)} Cost {money(cost)}")
            show_table(pd.DataFrame({"Item":["Hectares","Total Cost","Revenue","Profit"],"Result":[hectares,money(cost),money(revenue),money(profit)]})); st.balloons()
    else:
        revenue=st.number_input("Revenue N",0,100000000,1000000); cost=st.number_input("Total Cost N",0,100000000,700000)
        if st.button("Calculate Profit"):
            profit=revenue-cost; margin=profit/revenue*100 if revenue else 0
            st.success(f"Profit {money(profit)} Margin {margin:.1f}%")
elif menu=="Environment & Climate Intelligence":
    city=st.selectbox("City",list(CITIES.keys()))
    if st.button("Check Climate"): show_table(pd.DataFrame({"Item":["City","Zone","Vegetation","Rain","Crop"],"Result":[city,CITIES[city]]+ZONES[CITIES[city]]}))
elif menu=="Animal & Plant Intelligence":
    animal=st.selectbox("Animal",list(ANIMALS.keys()))
    if st.button("Check Animal"): show_table(pd.DataFrame({"Item":["Animal","Scientific","Feed","Disease"],"Result":[animal]+ANIMALS[animal]}))
elif menu=="Medicine & Drug Intelligence":
    if st.button("Check Drug"): show_table(pd.DataFrame({"Item":["Drug","Use","Dose"],"Result":["Paracetamol"]+DRUGS["Paracetamol"]}))
elif menu=="Gene & DNA Intelligence":
    if st.button("Check Gene"): show_table(pd.DataFrame({"Item":["Gene","Name","Location","Disease"],"Result":["INS"]+GENES["INS"]}))
elif menu=="Protein Intelligence":
    name=st.text_input("Protein","Insulin")
    if st.button("Search Protein"): show_protein(name)
elif menu=="BP Weekly Tracker":
    defaults=[(128,84),(125,82),(122,80),(124,81),(120,79),(118,78),(119,78)]; readings=[]
    for i,day in enumerate(DAYS):
        a,b=st.columns(2); readings.append((a.number_input(f"{day} Systolic",70,250,defaults[i][0]),b.number_input(f"{day} Diastolic",40,150,defaults[i][1])))
    if st.button("Check BP Weekly"):
        avg_s=round(sum(x[0] for x in readings)/7); avg_d=round(sum(x[1] for x in readings)/7)
        df=pd.DataFrame({"Day":DAYS,"Systolic":[s for s,d in readings]}); st.success(f"{avg_s}/{avg_d} {bp_level(avg_s,avg_d)}"); show_table(df); st.line_chart(df.set_index("Day")["Systolic"])
elif menu=="Weekly BIO Tracker":
    scores=[st.slider(day,0,100,[81,75,68,80,72,85,78][i]) for i,day in enumerate(DAYS)]
    if st.button("Calculate Weekly Report"):
        df=pd.DataFrame({"Day":DAYS,"Score":scores}); st.success(f"{round(sum(scores)/7)}/100"); show_table(df); st.bar_chart(df.set_index("Day")["Score"],sort=False)
elif menu=="Genotype Checker":
    f=st.selectbox("Father",["AA","AS","SS"],index=1); m=st.selectbox("Mother",["AA","AS","SS"],index=1)
    if st.button("Check Genotype"):
        combos=["".join(sorted(a+b)) for a in f for b in m]
        show_table(pd.DataFrame({"Genotype":["AA","AS","SS"],"Chance %":[combos.count(g)*25 for g in ["AA","AS","SS"]]}))
elif menu=="Share BIO":
    msg="BIO v7.6 Business Environment Animal Medicine\nhttps://miracle-bio-app.streamlit.app/"; st.code(msg); st.write("https://wa.me/?text="+urllib.parse.quote(msg))
elif menu=="Ask BIO":
    q=st.text_input("Question","Kaduna")
    if st.button("Ask"): oracle(q)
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
    q=st.text_input("Topic","poultry business Nigeria profit")
    if st.button("Search"): show_papers(q)
elif menu=="Feedback":
    name=st.text_input("Name","My King")
    if st.button("Submit Feedback"): st.success("Thank you "+name); st.balloons()
else: st.success("BIO v7.6 Business All Life Sectors")
