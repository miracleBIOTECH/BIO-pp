import streamlit as st,requests,re,json,csv,io,time
import streamlit.components.v1 as components
st.set_page_config(page_title="BIO - Bio Intelligent Oracle",layout="wide",page_icon="🧬")
try:st.set_option("runner.magicEnabled",False)
except Exception:pass
st.markdown("""
<style>
.stApp{background:linear-gradient(180deg,#071a12,#0b2418);color:#eafff2}
section[data-testid="stSidebar"]{background:#062015}
h1,h2,h3{color:#7CFFB2!important}
.stButton>button{background:#00c853;color:white;border-radius:12px;font-weight:700;border:0}
.stTextInput input,.stTextArea textarea{background:#102e20;color:white;border-radius:10px}
div[data-testid="stMetric"]{background:#102e20;padding:15px;border-radius:15px;border:1px solid #00c853}
</style>""",unsafe_allow_html=True)

URL=st.secrets.get("SUPABASE_URL","").rstrip("/");KEY=st.secrets.get("SUPABASE_KEY","")
H={"apikey":KEY,"Authorization":f"Bearer {KEY}","Content-Type":"application/json","Prefer":"return=representation"}

GROUPS={
"Databases & Research":["Global Search","NCBI Gene","NCBI Nucleotide","NCBI Taxonomy","PubMed Research","UniProt Protein","RCSB PDB Structure","AlphaFold Structure","PubChem Compound","ChEMBL Drug","Ensembl Gene","Europe PMC Research","Crossref DOI","OpenAlex Research","Reactome Pathway","KEGG Pathway","AMR Resistance Search","Clinical Trials","BLAST Search","BIO AI Assistant"],
"DNA & Genetics":["DNA Sequence Analyzer","RNA Transcription Tool","Protein Translation Tool","GC Content Calculator","DNA Complement Finder","Mutation Detector","Codon Usage Analyzer","Sequence Alignment Tool","Primer Design Assistant"],
"Protein & Structure":["Protein Sequence Analyzer","Amino Acid Composition","Molecular Weight Calculator","Isoelectric Point Calculator","Protein Stability Checker","Motif Finder","Protein Structure Assistant"],
"CRISPR & Gene Editing":["CRISPR Guide RNA Designer","PAM Site Finder","Off Target Checker","Gene Knockout Assistant","Gene Knock In Assistant","CRISPR Experiment Records"],
"Microbiology & AMR":["Bacteria Identifier Assistant","Virus Information Assistant","AMR Resistance Tracker","Resistance Gene Finder","Antibiotic Sensitivity Records","Culture Media Assistant","Microbial Growth Calculator","Infection Outbreak Records"],
"Drug Discovery & Pharmacy":["Drug Candidate Records","Compound Analyzer","Drug Interaction Checker","Toxicity Risk Assistant","Dosage Calculator","Pharmacokinetics Assistant","Natural Product Finder"],
"Health Assistant":["Symptom Guidance Assistant","BMI and Wellness Calculator","Vital Signs Tracker","Health Records","Nutrition Assistant","Emergency Health Information"],
"Research & My Records":["Dashboard","Admin Dashboard","My Profile","My Records Search & Edit","Experiment Notebook","Research Project Tracker","Literature Assistant","Biology Quiz","Reports and Export"]}

CODON={"TTT":"F","TTC":"F","TTA":"L","TTG":"L","CTT":"L","CTC":"L","CTA":"L","CTG":"L","ATT":"I","ATC":"I","ATA":"I","ATG":"M","GTT":"V","GTC":"V","GTA":"V","GTG":"V","TCT":"S","TCC":"S","TCA":"S","TCG":"S","CCT":"P","CCC":"P","CCA":"P","CCG":"P","ACT":"T","ACC":"T","ACA":"T","ACG":"T","GCT":"A","GCC":"A","GCA":"A","GCG":"A","TAT":"Y","TAC":"Y","TAA":"*","TAG":"*","CAT":"H","CAC":"H","CAA":"Q","CAG":"Q","AAT":"N","AAC":"N","AAA":"K","AAG":"K","GAT":"D","GAC":"D","GAA":"E","GAG":"E","TGT":"C","TGC":"C","TGA":"*","TGG":"W","CGT":"R","CGC":"R","CGA":"R","CGG":"R","AGT":"S","AGC":"S","AGA":"R","AGG":"R","GGT":"G","GGC":"G","GGA":"G","GGG":"G"}
AA_MW={"A":89.1,"R":174.2,"N":132.1,"D":133.1,"C":121.2,"Q":146.2,"E":147.1,"G":75.1,"H":155.2,"I":131.2,"L":131.2,"K":146.2,"M":149.2,"F":165.2,"P":115.1,"S":105.1,"T":119.1,"W":204.2,"Y":181.2,"V":117.1}

def clean(s):return re.sub(r"[^A-Za-z]","",s or "").upper()
def translate(dna):return "".join(CODON.get(dna[i:i+3],"X") for i in range(0,len(dna)-2,3))
def api(m,p,data=None,params=None):return requests.request(m,f"{URL}{p}",headers=H,json=data,params=params,timeout=20)
def save_record(t,c,d,e=""):
    r=api("POST","/rest/v1/records",{"user_email":st.session_state.email,"name":t,"category":c,"details":d,"evidence":e})
    _=st.success("Saved ✅") if r.ok else st.error(r.text)
def records():
    r=api("GET","/rest/v1/records",params={"user_email":f"eq.{st.session_state.email}","select":"*","order":"id.desc"})
    return r.json() if r.ok else []
def get_json(u,params=None):
    r=requests.get(u,params=params,headers={"Accept":"application/json","User-Agent":"BIO-App"},timeout=30);r.raise_for_status();return r.json()
def get_text(u,params=None):
    r=requests.get(u,params=params,headers={"User-Agent":"BIO-App"},timeout=30);r.raise_for_status();return r.text
def ncbi(db,q):
    ids=get_json("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi",{"db":db,"term":q,"retmode":"json","retmax":5})["esearchresult"]["idlist"]
    if not ids:return {"message":"No result found"}
    return get_json("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi",{"db":db,"id":",".join(ids),"retmode":"json"})
def gene_sequence(x):
    g=(x.get("genomicinfo") or [{}])[0];acc=g.get("chraccver");a=g.get("chrstart");b=g.get("chrstop")
    if not acc or a is None or b is None:return "DNA sequence not available."
    return get_text("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi",
      {"db":"nuccore","id":acc,"seq_start":min(a,b)+1,"seq_stop":max(a,b)+1,"strand":2 if a>b else 1,"rettype":"fasta","retmode":"text"})[:8000]
def nucleotide_sequence(uid):
    return get_text("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi",
      {"db":"nuccore","id":uid,"rettype":"fasta","retmode":"text"})[:8000]

def search_database(module,q):
    q=q.strip()
    if module=="Global Search":
        out={}
        for name,mod in [("NCBI Gene","NCBI Gene"),("PubMed","PubMed Research"),("UniProt","UniProt Protein"),("PubChem","PubChem Compound"),("Europe PMC","Europe PMC Research")]:
            try:out[name]=search_database(mod,q)
            except Exception as e:out[name]={"error":str(e)}
        return out
    if module=="BIO AI Assistant":
        return {"question":q,"pubmed":ncbi("pubmed",q),
          "europepmc":get_json("https://www.ebi.ac.uk/europepmc/webservices/rest/search",{"query":q,"format":"json","pageSize":5,"resultType":"core"})}
    if module=="NCBI Gene":return ncbi("gene",q)
    if module=="NCBI Nucleotide":return ncbi("nucleotide",q)
    if module=="NCBI Taxonomy":return ncbi("taxonomy",q)
    if module=="PubMed Research":return ncbi("pubmed",q)
    if module=="AMR Resistance Search":return ncbi("gene",q+" antibiotic resistance")
    if module=="UniProt Protein":
        return get_json("https://rest.uniprot.org/uniprotkb/search",{"query":q,"format":"json","size":5,"fields":"accession,id,protein_name,gene_names,organism_name,length,sequence"})
    if module=="RCSB PDB Structure":return get_json(f"https://data.rcsb.org/rest/v1/core/entry/{q.upper()}")
    if module=="AlphaFold Structure":return get_json(f"https://alphafold.ebi.ac.uk/api/prediction/{q.upper()}")
    if module=="PubChem Compound":
        return get_json(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{requests.utils.quote(q)}/property/Title,MolecularFormula,MolecularWeight,CanonicalSMILES,IUPACName/JSON")
    if module=="ChEMBL Drug":return get_json("https://www.ebi.ac.uk/chembl/api/data/molecule/search.json",{"q":q,"limit":5})
    if module=="Ensembl Gene":return get_json(f"https://rest.ensembl.org/lookup/symbol/homo_sapiens/{requests.utils.quote(q)}",{"content-type":"application/json","expand":1})
    if module=="Europe PMC Research":return get_json("https://www.ebi.ac.uk/europepmc/webservices/rest/search",{"query":q,"format":"json","pageSize":5,"resultType":"core"})
    if module=="Crossref DOI":
        if q.startswith("10."):return get_json(f"https://api.crossref.org/works/{requests.utils.quote(q,safe='')}")
        return get_json("https://api.crossref.org/works",{"query":q,"rows":5})
    if module=="OpenAlex Research":return get_json("https://api.openalex.org/works",{"search":q,"per-page":5})
    if module=="Reactome Pathway":
        return get_json("https://reactome.org/ContentService/search/query",{"query":q,"species":"Homo sapiens","types":"Pathway"})
    if module=="KEGG Pathway":
        return {"text":get_text(f"https://rest.kegg.jp/find/pathway/{requests.utils.quote(q)}")}
    if module=="Clinical Trials":
        return get_json("https://clinicaltrials.gov/api/v2/studies",{"query.term":q,"pageSize":5,"format":"json"})
    return {"message":"Database not found"}

def card(title,lines):
    with st.container(border=True):
        st.subheader(str(title))
        for k,v in lines:
            if v not in [None,"",[],{}]:st.write(f"**{k}:** {v}")
def show_3d(pdb_url,title="Protein Structure"):
    st.write(f"**🧬 3D Structure: {title}**")
    components.html(f"""
    <script src="https://3Dmol.org/build/3Dmol-min.js"></script>
    <div id="viewer" style="width:100%;height:500px;position:relative;background:#071a12;border-radius:15px;"></div>
    <script>
    let viewer=$3Dmol.createViewer("viewer",{{backgroundColor:"#071a12"}});
    fetch("{pdb_url}").then(r=>r.text()).then(data=>{{
      viewer.addModel(data,"pdb");viewer.setStyle({{}},{{cartoon:{{color:"spectrum"}}}});
      viewer.zoomTo();viewer.render();viewer.spin(true);
    }}).catch(e=>document.getElementById("viewer").innerHTML="Structure failed to load");
    </script>""",height=520)

def show_result(module,d):
    try:
        if isinstance(d,dict) and d.get("message"):st.warning(d["message"]);return
        if module=="Global Search":
            for name,data in d.items():
                st.header(name)
                if isinstance(data,dict) and data.get("error"):st.warning(data["error"])
                else:
                    mod={"NCBI Gene":"NCBI Gene","PubMed":"PubMed Research","UniProt":"UniProt Protein","PubChem":"PubChem Compound","Europe PMC":"Europe PMC Research"}[name]
                    show_result(mod,data)
            return
        if module=="BIO AI Assistant":
            st.info("BIO answer based on research evidence below. Open the papers to verify.")
            show_result("PubMed Research",d.get("pubmed",{}))
            show_result("Europe PMC Research",d.get("europepmc",{}));return
        if module in ["NCBI Gene","NCBI Nucleotide","NCBI Taxonomy","PubMed Research","AMR Resistance Search"]:
            res=d.get("result",{})
            for uid in res.get("uids",[]):
                x=res.get(uid,{});org=x.get("organism",{})
                authors=", ".join(a.get("name","") for a in x.get("authors",[]))
                card(x.get("name") or x.get("title") or x.get("scientificname") or f"ID {uid}",[
                  ("Description",x.get("description")),("ID",uid),("Chromosome",x.get("chromosome")),
                  ("Organism",org.get("scientificname") if isinstance(org,dict) else org),
                  ("Rank",x.get("rank")),("Division",x.get("division")),
                  ("Accession",x.get("accessionversion")),("Length",x.get("slen")),
                  ("Journal",x.get("fulljournalname") or x.get("source")),("Published",x.get("pubdate")),
                  ("Authors",authors),("Summary",x.get("summary"))])
                if module in ["NCBI Gene","AMR Resistance Search"] and st.button("🧬 Retrieve Gene DNA Code",key=f"gene{module}{uid}"):
                    try:
                        with st.spinner("Retrieving DNA code..."):st.code(gene_sequence(x))
                    except Exception as e:st.error(str(e))
                if module=="NCBI Nucleotide" and st.button("🧬 Retrieve DNA Code",key=f"nuc{uid}"):
                    try:
                        with st.spinner("Retrieving DNA code..."):st.code(nucleotide_sequence(uid))
                    except Exception as e:st.error(str(e))
            return
        if module=="UniProt Protein":
            for x in d.get("results",[]):
                name=x.get("proteinDescription",{}).get("recommendedName",{}).get("fullName",{}).get("value","Protein")
                genes=", ".join(g.get("geneName",{}).get("value","") for g in x.get("genes",[]))
                card(name,[("Accession",x.get("primaryAccession")),("UniProt ID",x.get("uniProtkbId")),("Gene",genes),
                  ("Organism",x.get("organism",{}).get("scientificName")),("Length",x.get("sequence",{}).get("length"))])
                seq=x.get("sequence",{}).get("value","")
                if seq:st.write("**Protein Code:**");st.code(seq)
                acc=x.get("primaryAccession")
                if acc and st.button("🧬 View 3D Structure",key=f"3d{acc}"):
                    show_3d(f"https://alphafold.ebi.ac.uk/files/AF-{acc}-F1-model_v4.pdb",acc)
            return
        if module=="RCSB PDB Structure":
            info=d.get("rcsb_entry_info",{})
            card(d.get("struct",{}).get("title","PDB Structure"),[("PDB ID",d.get("entry",{}).get("id")),
              ("Method",", ".join(info.get("experimental_method",[]))),("Resolution Å",info.get("resolution_combined")),
              ("Molecular Weight",info.get("molecular_weight")),("Released",d.get("rcsb_accession_info",{}).get("initial_release_date"))])
            pid=d.get("entry",{}).get("id")
            if pid:show_3d(f"https://files.rcsb.org/download/{pid}.pdb",pid)
            return
        if module=="AlphaFold Structure":
            for x in d if isinstance(d,list) else [d]:
                card(x.get("uniprotId","AlphaFold Protein"),[("UniProt Accession",x.get("uniprotAccession")),
                  ("Gene",x.get("gene")),("Organism",x.get("organismScientificName")),("Description",x.get("uniprotDescription"))])
                if x.get("pdbUrl"):show_3d(x["pdbUrl"],x.get("uniprotId","AlphaFold"))
            return
        if module=="PubChem Compound":
            for x in d.get("PropertyTable",{}).get("Properties",[]):
                card(x.get("Title","Compound"),[("PubChem CID",x.get("CID")),("Molecular Formula",x.get("MolecularFormula")),
                  ("Molecular Weight",x.get("MolecularWeight")),("SMILES",x.get("CanonicalSMILES")),("IUPAC Name",x.get("IUPACName"))])
                if x.get("CID"):
                    st.image(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{x['CID']}/PNG",caption="2D Compound Structure",width=420)
            return
        if module=="ChEMBL Drug":
            for x in d.get("molecules",[]):
                p=x.get("molecule_properties") or {};s=x.get("molecule_structures") or {}
                card(x.get("pref_name") or x.get("molecule_chembl_id","Drug"),[("ChEMBL ID",x.get("molecule_chembl_id")),
                  ("Formula",p.get("full_molformula")),("Molecular Weight",p.get("full_mwt")),
                  ("SMILES",s.get("canonical_smiles")),("Max Phase",x.get("max_phase"))])
                if x.get("molecule_chembl_id"):
                    st.image(f"https://www.ebi.ac.uk/chembl/api/data/image/{x['molecule_chembl_id']}.svg",caption="Compound Structure",width=420)
            return
        if module=="Ensembl Gene":
            card(d.get("display_name","Gene"),[("Ensembl ID",d.get("id")),("Description",d.get("description")),
              ("Chromosome",d.get("seq_region_name")),("Start",d.get("start")),("End",d.get("end")),
              ("Strand",d.get("strand")),("Biotype",d.get("biotype")),("Species",d.get("species"))]);return
        if module=="Europe PMC Research":
            for x in d.get("resultList",{}).get("result",[]):
                card(x.get("title","Paper"),[("Authors",x.get("authorString")),
                  ("Journal",x.get("journalInfo",{}).get("journal",{}).get("title")),("Year",x.get("pubYear")),
                  ("DOI",x.get("doi")),("PMID",x.get("pmid")),("Abstract",(x.get("abstractText") or "")[:1200])])
            return
        if module=="Crossref DOI":
            m=d.get("message",{})
            for x in m.get("items",[m]):
                authors=", ".join((a.get("given","")+" "+a.get("family","")).strip() for a in x.get("author",[]))
                card((x.get("title") or ["Paper"])[0],[("Authors",authors),("Journal",(x.get("container-title") or [""])[0]),
                  ("DOI",x.get("DOI")),("Publisher",x.get("publisher")),("Type",x.get("type"))])
            return
        if module=="OpenAlex Research":
            for x in d.get("results",[]):
                authors=", ".join(a.get("author",{}).get("display_name","") for a in x.get("authorships",[])[:8])
                card(x.get("display_name","Paper"),[("Authors",authors),("Year",x.get("publication_year")),
                  ("DOI",x.get("doi")),("Citations",x.get("cited_by_count")),("Type",x.get("type"))])
            return
        if module=="Reactome Pathway":
            for group in d.get("results",[]):
                for x in group.get("entries",[]):
                    card(re.sub("<[^>]+>","",x.get("name","Pathway")),[("Reactome ID",x.get("stId")),
                      ("Species",", ".join(x.get("species",[]))),("Summary",re.sub("<[^>]+>","",x.get("summation",""))[:1000])])
            return
        if module=="KEGG Pathway":
            for line in d.get("text","").strip().splitlines()[:20]:
                parts=line.split("\t");card(parts[1] if len(parts)>1 else line,[("KEGG ID",parts[0])])
            return
        if module=="Clinical Trials":
            for s in d.get("studies",[]):
                p=s.get("protocolSection",{});ident=p.get("identificationModule",{});status=p.get("statusModule",{})
                card(ident.get("briefTitle","Trial"),[("NCT ID",ident.get("nctId")),("Status",status.get("overallStatus")),
                  ("Start",status.get("startDateStruct",{}).get("date"))])
            return
    except Exception as e:st.warning(f"Clean display failed: {e}")
    with st.expander("Raw Data"):st.json(d)

def align(a,b):
    n,m=len(a),len(b);dp=[[0]*(m+1) for _ in range(n+1)]
    for i in range(n+1):dp[i][0]=-i
    for j in range(m+1):dp[0][j]=-j
    for i in range(1,n+1):
        for j in range(1,m+1):
            dp[i][j]=max(dp[i-1][j-1]+(2 if a[i-1]==b[j-1] else -1),dp[i-1][j]-2,dp[i][j-1]-2)
    i,j,aa,bb=n,m,"",""
    while i>0 or j>0:
        if i>0 and j>0 and dp[i][j]==dp[i-1][j-1]+(2 if a[i-1]==b[j-1] else -1):
            aa=a[i-1]+aa;bb=b[j-1]+bb;i-=1;j-=1
        elif i>0 and dp[i][j]==dp[i-1][j]-2:aa=a[i-1]+aa;bb="-"+bb;i-=1
        else:aa="-"+aa;bb=b[j-1]+bb;j-=1
    ident=sum(x==y for x,y in zip(aa,bb))/max(len(aa),1)*100
    return aa,bb,ident,dp[n][m]

for k,v in {"user":None,"email":"","name":"","edition":"Professional","db_result":None,"db_query":"","db_module":"","blast_rid":""}.items():
    if k not in st.session_state:st.session_state[k]=v
TOTAL=sum(len(v) for v in GROUPS.values())
st.title("🧬 BIO - Bio Intelligent Oracle")
st.caption(f"{TOTAL} Modules | {len(GROUPS)} Groups | Databases + 3D + AI Research | Built by ATTAH MIRACLE 👑")
if not URL or not KEY:st.error("Add SUPABASE_URL and SUPABASE_KEY in Streamlit Secrets.");st.stop()

if not st.session_state.user:
    t1,t2,t3=st.tabs(["Login","Sign Up","Forgot Password"])
    with t1:
        name=st.text_input("Full name",key="ln");email=st.text_input("Email",key="le")
        pw=st.text_input("Password",type="password",key="lp");ed=st.selectbox("Edition",["Public","Professional","Institution"],key="led")
        if st.button("Login"):
            r=requests.post(f"{URL}/auth/v1/token?grant_type=password",headers=H,json={"email":email,"password":pw},timeout=20)
            if r.ok:st.session_state.user=r.json();st.session_state.email=email;st.session_state.name=name;st.session_state.edition=ed;st.rerun()
            else:st.error("Login failed.")
    with t2:
        name=st.text_input("Full name",key="sn");email=st.text_input("Email",key="se")
        pw=st.text_input("Password",type="password",key="sp");ed=st.selectbox("Edition",["Public","Professional","Institution"],key="sed")
        if st.button("Create Account"):
            r=requests.post(f"{URL}/auth/v1/signup",headers=H,json={"email":email,"password":pw,"data":{"full_name":name,"edition":ed}},timeout=20)
            _=st.success("Account created ✅ Now login.") if r.ok else st.error(r.text)
    with t3:
        email=st.text_input("Email",key="fe")
        if st.button("Send Reset Email"):
            r=requests.post(f"{URL}/auth/v1/recover",headers=H,json={"email":email},timeout=20)
            _=st.success("Reset email sent ✅") if r.ok else st.error(r.text)
    st.stop()

st.sidebar.success(f"👑 {st.session_state.name}\n\n{st.session_state.email}")
group=st.sidebar.selectbox("BIO Groups",list(GROUPS.keys()));module=st.sidebar.selectbox("BIO Modules",GROUPS[group])
if st.sidebar.button("Logout"):st.session_state.user=None;st.rerun()
st.header(module);st.caption(group)

if module=="BLAST Search":
    program=st.selectbox("BLAST Program",["blastn","blastp"]);db="nt" if program=="blastn" else "nr"
    seq=st.text_area("Paste sequence","ATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAG")
    if st.button("Submit BLAST"):
        try:
            r=requests.post("https://blast.ncbi.nlm.nih.gov/Blast.cgi",
              data={"CMD":"Put","PROGRAM":program,"DATABASE":db,"QUERY":seq},timeout=30)
            m=re.search(r"RID = (\w+)",r.text)
            if m:st.session_state.blast_rid=m.group(1);st.success(f"BLAST submitted ✅ RID: {m.group(1)} Wait some minutes, then check result.")
            else:st.error("BLAST submission failed.")
        except Exception as e:st.error(str(e))
    rid=st.text_input("BLAST RID",st.session_state.blast_rid)
    if st.button("Check BLAST Result") and rid:
        txt=get_text("https://blast.ncbi.nlm.nih.gov/Blast.cgi",{"CMD":"Get","RID":rid,"FORMAT_TYPE":"Text"})
        st.code(txt[:12000] if "Status=WAITING" not in txt else "BLAST still running. Wait and check again.")

elif group=="Databases & Research":
    examples={"Global Search":"insulin","NCBI Gene":"TP53","NCBI Nucleotide":"BRCA1 human","NCBI Taxonomy":"Escherichia coli","PubMed Research":"CRISPR cancer","UniProt Protein":"insulin human","RCSB PDB Structure":"1CRN","AlphaFold Structure":"P01308","PubChem Compound":"aspirin","ChEMBL Drug":"aspirin","Ensembl Gene":"BRCA2","Europe PMC Research":"malaria vaccine","Crossref DOI":"10.1038/nature12373","OpenAlex Research":"gene editing","Reactome Pathway":"apoptosis","KEGG Pathway":"cancer","AMR Resistance Search":"blaTEM","Clinical Trials":"malaria vaccine","BIO AI Assistant":"How does CRISPR treat sickle cell disease?"}
    st.info(f"Example: {examples.get(module,'')}")
    q=st.text_input("Search database",examples.get(module,""))
    if st.button("🔎 Retrieve Data"):
        try:
            with st.spinner("Retrieving data..."):
                st.session_state.db_result=search_database(module,q);st.session_state.db_query=q;st.session_state.db_module=module
        except Exception as e:st.session_state.db_result=None;st.error(f"Retrieval failed: {e}")
    if st.session_state.db_result is not None and st.session_state.db_module==module:
        st.success("Data retrieved ✅");show_result(module,st.session_state.db_result)
        with st.expander("View Raw Data"):st.json(st.session_state.db_result)
        if st.button("💾 Save Result to My Records"):
            save_record(f"{module}: {st.session_state.db_query}",module,json.dumps(st.session_state.db_result,indent=2)[:8000],module)

elif module in ["Dashboard","Admin Dashboard"]:
    rows=records();c1,c2,c3,c4=st.columns(4)
    c1.metric("My Records",len(rows));c2.metric("BIO Modules",TOTAL);c3.metric("BIO Groups",len(GROUPS));c4.metric("Databases",20)
    cats={}
    for r in rows:cats[r.get("category","Other")]=cats.get(r.get("category","Other"),0)+1
    if cats:st.bar_chart(cats)
    for r in rows[:20]:card(r.get("name","Record"),[("Category",r.get("category")),("Details",(r.get("details") or "")[:500]),("Source",r.get("evidence"))])
    if not rows:st.info("No records yet.")

elif module=="Reports and Export":
    rows=records();st.metric("Records Ready",len(rows))
    if rows:
        out=io.StringIO();w=csv.DictWriter(out,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
        st.download_button("⬇️ Download CSV",out.getvalue(),"bio_records.csv","text/csv")
        report="\n\n".join(f"{r.get('name')}\nCategory: {r.get('category')}\n{r.get('details','')}\nSource: {r.get('evidence','')}" for r in rows)
        st.download_button("⬇️ Download Report",report,"bio_report.txt","text/plain")

elif module=="My Profile":
    name=st.text_input("Full name",st.session_state.name);st.text_input("Email",st.session_state.email,disabled=True)
    ed=st.selectbox("Edition",["Public","Professional","Institution"],index=["Public","Professional","Institution"].index(st.session_state.edition))
    if st.button("Save Profile"):
        r=api("POST","/rest/v1/profiles",{"email":st.session_state.email,"full_name":name,"edition":ed})
        if r.ok:st.session_state.name=name;st.session_state.edition=ed
        _=st.success("Profile saved ✅") if r.ok else st.error(r.text)

elif module=="My Records Search & Edit":
    q=st.text_input("Search records");rows=[r for r in records() if q.lower() in str(r).lower()]
    if not rows:st.info("No record found.")
    for r in rows:
        with st.expander(f"{r.get('name','Record')} | {r.get('category','')}"):
            n=st.text_input("Name",r.get("name",""),key=f"n{r['id']}");d=st.text_area("Details",r.get("details",""),key=f"d{r['id']}")
            e=st.text_area("Evidence",r.get("evidence",""),key=f"e{r['id']}");c1,c2=st.columns(2)
            if c1.button("Update Record",key=f"u{r['id']}"):
                x=api("PATCH",f"/rest/v1/records?id=eq.{r['id']}",{"name":n,"details":d,"evidence":e})
                _=st.success("Updated ✅") if x.ok else st.error(x.text)
            if c2.button("Delete Record",key=f"x{r['id']}"):
                x=api("DELETE",f"/rest/v1/records?id=eq.{r['id']}")
                _=st.success("Deleted ✅") if x.ok else st.error(x.text)

elif module=="Sequence Alignment Tool":
    a=clean(st.text_area("Sequence 1","ATGGCCATTGTAATGGGC"));b=clean(st.text_area("Sequence 2","ATGGCCATTGTAATGGAC"))
    if a and b and len(a)<=500 and len(b)<=500:
        aa,bb,ident,score=align(a,b)
        c1,c2=st.columns(2);c1.metric("Identity %",f"{ident:.2f}");c2.metric("Alignment Score",score)
        st.code(aa+"\n"+"".join("|" if x==y else " " for x,y in zip(aa,bb))+"\n"+bb)
    title=st.text_input("Record title",module)
    if st.button("Save Alignment"):save_record(title,module,f"{a}\n{b}")

elif group in ["DNA & Genetics","CRISPR & Gene Editing"]:
    seq=clean(st.text_area("Paste DNA sequence","ATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAG"))
    if seq:
        gc=(seq.count("G")+seq.count("C"))/len(seq)*100;comp=seq.translate(str.maketrans("ATGC","TACG"))
        c1,c2,c3=st.columns(3);c1.metric("Length",len(seq));c2.metric("GC %",f"{gc:.2f}");c3.metric("Protein Length",len(translate(seq)))
        st.bar_chart({b:seq.count(b) for b in "ATGC"})
        st.write("**RNA Code:**");st.code(seq.replace("T","U"))
        st.write("**Complement Code:**");st.code(comp)
        st.write("**Protein Code:**");st.code(translate(seq))
        st.write("**PAM Sites NGG:**",[m.start()+1 for m in re.finditer(r"(?=[ATGC]GG)",seq)])
        st.write("**Possible Guides:**",[seq[i:i+20] for i in range(max(0,len(seq)-22)) if seq[i+21:i+23]=="GG"][:10])
        st.write("**Primer Forward:**",seq[:20]);st.write("**Primer Reverse:**",comp[::-1][:20])
    title=st.text_input("Record title",module);notes=st.text_area("Notes")
    if st.button("Save Analysis"):save_record(title,module,f"DNA: {seq}\nProtein: {translate(seq)}\n{notes}")

elif group=="Protein & Structure":
    seq=clean(st.text_area("Paste protein sequence","MKTAYIAKQRQISFVKSHFSRQDILDLWIYHTQGYFP"))
    if seq:
        mw=sum(AA_MW.get(a,110) for a in seq)-(len(seq)-1)*18.015
        c1,c2=st.columns(2);c1.metric("Length",len(seq));c2.metric("Molecular Weight Da",f"{mw:.2f}")
        counts={a:seq.count(a) for a in sorted(set(seq))};st.bar_chart(counts);st.write(counts)
    title=st.text_input("Record title",module);notes=st.text_area("Notes")
    if st.button("Save Analysis"):save_record(title,module,f"Protein: {seq}\n{notes}")

elif module=="BMI and Wellness Calculator":
    w=st.number_input("Weight kg",1.0,300.0,70.0);h=st.number_input("Height metres",0.5,2.5,1.70);bmi=w/(h*h)
    st.metric("BMI",f"{bmi:.2f}");st.info("Underweight" if bmi<18.5 else "Normal" if bmi<25 else "Overweight" if bmi<30 else "Obese")
elif module=="Dosage Calculator":
    dose=st.number_input("Dose mg/kg",0.0,1000.0,10.0);w=st.number_input("Body weight kg",1.0,300.0,70.0)
    st.metric("Total Dose mg",dose*w);st.warning("Confirm dosage with a qualified professional.")
elif module=="Microbial Growth Calculator":
    n0=st.number_input("Starting cells",1.0,1e12,1000.0);t=st.number_input("Time hours",0.0,100.0,5.0);g=st.number_input("Generation time hours",0.1,10.0,0.5)
    st.metric("Estimated Cells",f"{n0*(2**(t/g)):,.0f}")
elif module=="Biology Quiz":
    ans=st.radio("Which organelle produces most ATP?",["Nucleus","Ribosome","Mitochondrion","Golgi body"])
    if st.button("Check Answer"):_=st.success("Correct ✅") if ans=="Mitochondrion" else st.error("Wrong. Answer: Mitochondrion")
else:
    st.info(f"{module} workspace. Enter your information and save it securely to your BIO records.")
    title=st.text_input("Title");details=st.text_area("Details");evidence=st.text_area("Evidence / Source")
    if st.button("Save Record"):save_record(title or module,module,details,evidence)
