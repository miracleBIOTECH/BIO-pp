# BIO REAL ONE - Bio Intelligent Oracle
# ONE APP - EVERYTHING REAL - INSTALLER + WEB
# Built in Abuja, Nigeria | Offline-First for Installer, Online for Web
# Real Sources: PubChem, UniProt, PubMed NCBI, AutoDock Vina, RDKit
# RULE: If it is not real, it is NOT here.

import streamlit as st
import urllib.request, urllib.parse, json, subprocess, os, csv, math, io
from collections import Counter

st.set_page_config(page_title="BIO REAL ONE", page_icon="🧬", layout="wide")
st.title("🧬 BIO REAL ONE — Bio Intelligent Oracle")
st.subheader("Unveiling the Mystery of Life. | Abuja, Nigeria")
st.caption("If it is not real, it is not here. | Sources: PubChem, UniProt, PubMed, Vina | Lab validation still required.")

def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "BIO-REAL/1.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode())

# ===== SIDEBAR - Choose Module =====
menu = st.sidebar.radio("Choose Module:", [
    "1. Real Compound (PubChem)",
    "2. Real Protein (UniProt)",
    "3. Real PubMed",
    "4. Real Docking (Vina)",
    "5. DNA / Protein Calculator (Real)",
    "6. Your Data -> Real Graph",
    "7. What Is NOT Here (Honest)"
])

# ===== 1. REAL COMPOUND =====
if menu.startswith("1."):
    st.header("1. Real Compound")
    name = st.text_input("Compound name:", "Curcumin")
    if st.button("FETCH REAL COMPOUND"):
        if not name.strip():
            st.warning("Type compound. Example: Curcumin, Quercetin, Acarbose")
        else:
            with st.spinner(f"Fetching REAL {name} from PubChem..."):
                try:
                    q = urllib.parse.quote(name)
                    url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{q}/property/MolecularFormula,MolecularWeight,CanonicalSMILES,IUPACName,XLogP,HydrogenBondDonorCount,HydrogenBondAcceptorCount,RotatableBondCount/JSON"
                    data = fetch_json(url)
                    p = data["PropertyTable"]["Properties"][0]
                    st.success("REAL RESULT - PubChem")
                    st.write(f"**Name:** {name}")
                    st.write(f"**IUPAC:** {p.get('IUPACName')}")
                    st.write(f"**Formula:** {p.get('MolecularFormula')}")
                    st.write(f"**Weight:** {p.get('MolecularWeight')}")
                    st.write(f"**SMILES:** {p.get('CanonicalSMILES')}")
                    st.write(f"**XLogP:** {p.get('XLogP')}")
                    st.write(f"**Donors:** {p.get('HydrogenBondDonorCount')} | **Acceptors:** {p.get('HydrogenBondAcceptorCount')} | **Rotatable:** {p.get('RotatableBondCount')}")
                    # REAL Lipinski
                    mw = float(p.get('MolecularWeight', 9999))
                    d = int(p.get('HydrogenBondDonorCount', 99))
                    a = int(p.get('HydrogenBondAcceptorCount', 99))
                    lp = p.get('XLogP')
                    v = 0
                    if mw > 500: v+=1
                    if d > 5: v+=1
                    if a > 10: v+=1
                    if lp is not None and float(lp) > 5: v+=1
                    st.info(f"REAL LIPINSKI (calculated): {'PASS' if v<=1 else 'FAIL'} - Violations {v}/4")
                    st.caption("Source: https://pubchem.ncbi.nlm.nih.gov")
                except Exception as e:
                    st.error(f"OFFLINE / NOT FOUND. Cannot reach PubChem.\nError: {e}\nBIO will NOT invent fake number.")

# ===== 2. REAL PROTEIN =====
elif menu.startswith("2."):
    st.header("2. Real Protein")
    name = st.text_input("Protein / Gene:", "TP53")
    if st.button("FETCH REAL PROTEIN"):
        with st.spinner(f"Fetching REAL {name} from UniProt..."):
            try:
                q = urllib.parse.quote(name)
                data = fetch_json(f"https://rest.uniprot.org/uniprotkb/search?query={q}&format=json&size=1")
                if not data.get("results"):
                    st.warning("Not found in UniProt. Try TP53, Insulin, EGFR")
                else:
                    r = data["results"][0]
                    seq = r.get("sequence",{}).get("value","")
                    st.success("REAL RESULT - UniProt")
                    st.write(f"**Accession:** {r.get('primaryAccession')}")
                    st.write(f"**Gene:** {r.get('genes',[{}])[0].get('geneName',{}).get('value','')}")
                    st.write(f"**Organism:** {r.get('organism',{}).get('scientificName','')}")
                    st.write(f"**Length:** {len(seq)} aa")
                    st.write(f"**Sequence (first 100):** {seq[:100]}")
                    st.caption("Source: https://rest.uniprot.org")
                    st.info("Docking, pocket, H-bonds NOT shown - no Vina engine in web yet. BIO will NOT invent them.")
            except Exception as e:
                st.error(f"OFFLINE. Cannot reach UniProt. Error: {e}")

# ===== 3. REAL PUBMED =====
elif menu.startswith("3."):
    st.header("3. Real PubMed")
    q_in = st.text_input("Search PubMed:", "curcumin p53")
    if st.button("SEARCH REAL PUBMED"):
        with st.spinner("Searching REAL PubMed..."):
            try:
                q = urllib.parse.quote(q_in)
                s = fetch_json(f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term={q}&retmax=5&retmode=json")
                ids = s["esearchresult"]["idlist"]
                if not ids:
                    st.warning("No real PubMed results.")
                else:
                    d = fetch_json(f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&id={','.join(ids)}&retmode=json")
                    for pid in ids:
                        info = d["result"][pid]
                        st.success(f"REAL PUBMED - ID {pid}")
                        st.write(f"**Title:** {info.get('title')}")
                        st.write(f"**Journal:** {info.get('fulljournalname')} | **Date:** {info.get('pubdate')}")
                        st.write(f"Link: https://pubmed.ncbi.nlm.nih.gov/{pid}/")
            except Exception as e:
                st.error(f"OFFLINE - Cannot reach PubMed. Error: {e}\nBIO will NOT show fake local papers as search results.")

# ===== 4. REAL DOCKING =====
elif menu.startswith("4."):
    st.header("4. Real Docking (Vina)")
    st.write("Vina runs offline on installer. On web, Vina needs server setup.")
    if st.button("CHECK VINA + RUN REAL DOCKING"):
        vina = "vina.exe" if os.path.exists("vina.exe") else "vina"
        try:
            r = subprocess.run([vina, "--help"], capture_output=True, text=True, timeout=10)
            st.success("Vina found. REAL Docking ready.")
            st.write("To run real docking you need: protein.pdbqt + ligand.pdbqt + center x,y,z")
            if os.path.exists("protein.pdbqt") and os.path.exists("ligand.pdbqt"):
                st.info("Found protein.pdbqt + ligand.pdbqt - Running REAL Vina...")
                res = subprocess.run([vina, "--receptor","protein.pdbqt","--ligand","ligand.pdbqt","--center_x","10","--center_y","10","--center_z","10","--size_x","20","--size_y","20","--size_z","20","--out","docked.pdbqt"], capture_output=True, text=True, timeout=300)
                st.code(res.stdout + res.stderr)
                st.caption("This score is REAL, from 3D shape. Different compounds MUST give different scores.")
            else:
                st.warning("No protein.pdbqt / ligand.pdbqt found. Upload them for installer version.")
        except:
            st.error("VINA NOT FOUND - Docking NOT available.\nDownload Vina from: https://vina.scripps.edu\nBIO will NOT show fake -8.2.")

# ===== 5. DNA / PROTEIN =====
elif menu.startswith("5."):
    st.header("5. DNA / Protein Calculator (Real, Offline)")
    CODON = {'TTT':'F','TTC':'F','TTA':'L','TTG':'L','CTT':'L','CTC':'L','CTA':'L','CTG':'L','ATT':'I','ATC':'I','ATA':'I','ATG':'M','GTT':'V','GTC':'V','GTA':'V','GTG':'V','TCT':'S','TCC':'S','TCA':'S','TCG':'S','CCT':'P','CCC':'P','CCA':'P','CCG':'P','ACT':'T','ACC':'T','ACA':'T','ACG':'T','GCT':'A','GCC':'A','GCA':'A','GCG':'A','TAT':'Y','TAC':'Y','TAA':'*','TAG':'*','CAT':'H','CAC':'H','CAA':'Q','CAG':'Q','AAT':'N','AAC':'N','AAA':'K','AAG':'K','GAT':'D','GAC':'D','GAA':'E','GAG':'E','TGT':'C','TGC':'C','TGA':'*','TGG':'W','CGT':'R','CGC':'R','CGA':'R','CGG':'R','AGT':'S','AGC':'S','AGA':'R','AGG':'R','GGT':'G','GGC':'G','GGA':'G','GGG':'G'}
    AA_WEIGHT = {'A':89.09,'R':174.20,'N':132.12,'D':133.10,'C':121.16,'Q':146.15,'E':147.13,'G':75.07,'H':155.16,'I':131.17,'L':131.17,'K':146.19,'M':149.21,'F':165.19,'P':115.13,'S':105.09,'T':119.12,'W':204.23,'Y':181.19,'V':117.15,'*':0}
    seq = st.text_area("Paste DNA (ATCG) or Protein:", "ATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAG")
    if st.button("CALCULATE REAL"):
        seq = seq.strip().upper().replace(" ","").replace("\n","")
        if set(seq) <= set("ATCG"):
            gc = (seq.count("G")+seq.count("C"))/len(seq)*100 if len(seq)>0 else 0
            st.success(f"REAL DNA: Length {len(seq)} | GC {gc:.2f}% | AT {100-gc:.2f}%")
            prot = "".join([CODON.get(seq[i:i+3], "?") for i in range(0, len(seq)-2, 3)])
            st.write(f"**REAL Translation:** {prot}")
        else:
            counts = Counter(seq)
            mw = sum(AA_WEIGHT.get(aa,0) for aa in seq) - (len(seq)-1)*18.015 if len(seq)>1 else 0
            st.success(f"REAL PROTEIN: Length {len(seq)} aa | Weight {mw:.2f} Da")
            st.write(f"Composition: {dict(counts)}")

# ===== 6. YOUR DATA =====
elif menu.startswith("6."):
    st.header("6. Your Data -> Real Graph")
    st.write("Upload YOUR CSV. BIO will calculate YOUR mean, SD, graph. No demo.")
    st.caption("Example CSV: Compound,Score / Curcumin,7.4 / Quercetin,8.1")
    file = st.file_uploader("Upload CSV", type=["csv"])
    if file:
        try:
            content = file.read().decode()
            reader = csv.DictReader(io.StringIO(content))
            cols = reader.fieldnames
            rows = list(reader)
            st.write(f"Columns: {cols} | Rows: {len(rows)}")
            for c in cols:
                vals = []
                for r in rows:
                    try: vals.append(float(r[c]))
                    except: pass
                if len(vals)>=2:
                    mean = sum(vals)/len(vals)
                    sd = math.sqrt(sum((x-mean)**2 for x in vals)/len(vals))
                    st.success(f"REAL STATS - {c}: Count {len(vals)} | Mean {mean:.3f} | Min {min(vals):.3f} | Max {max(vals):.3f} | SD {sd:.3f}")
                    st.bar_chart(vals)
                    st.caption(f"Graph above is YOUR data for {c}, not demo chart.")
        except Exception as e:
            st.error(f"Error: {e}")

# ===== 7. HONEST =====
else:
    st.header("What Is NOT Here (Honest)")
    st.write("""
    **NOT HERE because it was fake before:**
    - Fake Docking -8.2
    - Fake ADMET 88%
    - Fake MD RMSD 1.8A
    - Fake H-bonds / Pocket
    - Fake Toxicity / Vaccine
    - Fake Doctor Network

    **WILL BE ADDED ONLY WHEN REAL:**
    - Docking: When Vina is installed (Tab 4)
    - ADMET: When RDKit model is installed
    - Toxicity: When ProTox model is used

    This app is for research + education. Lab validation still required.
    """)

st.sidebar.markdown("---")
st.sidebar.write("**BIO REAL ONE**\nAbuja, Nigeria\nGitHub: github.com/miracleBIOTECH/BIO")





