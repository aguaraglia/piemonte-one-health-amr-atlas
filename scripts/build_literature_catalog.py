#!/usr/bin/env python3
"""Build public/data/literature-catalog.json for the Piemonte edition.

Input: raw/curation/rows.json (curated decisions, 2026-11-19, plus PMID
43106727 on 2026-12-11 and PMID 43122198 on 2026-12-20) and
raw/esummary_included.json (PubMed esummary for author initials and journal).
Only rows with decision == "include" enter the catalog. An optional
geographic_note is appended to geographic_link and is the place for caveats
that must not be shortened to the standard full-text phrase.
"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
SCOPE = {"healthcare_amr": "healthcare_amr", "uso_antibiotici_umano": "human_antimicrobial_use",
         "stewardship": "antimicrobial_stewardship", "veterinaria_amr": "veterinary_amr",
         "animali_compagnia": "companion_animal_amr", "ambientale_amr": "environmental_amr", "fauna_selvatica": "wildlife_amr", "alimentare": "foodborne_amr"}
SCALE = {"struttura": "struttura nominata", "comune": "comune", "provincia": "provincia",
         "regione": "regione", "area_nominata": "area nominata"}
rows = json.load(open(ROOT / "raw/curation/rows.json"))
es = json.load(open(ROOT / "raw/esummary_included.json"))["result"]
records = []
for r in rows:
    if r["decision"] != "include":
        continue
    s = es[r["pmid"]]
    link = f"{r['place']}. Scala: {SCALE[r['scale']]}."
    if r.get("fulltext_check"):
        link += " Luogo verificato sul testo integrale."
    note = (r.get("geographic_note") or "").strip()
    if note:
        link += " " + note
    records.append({
        "id": f"pubmed_{r['pmid']}", "year": int(r["year"]), "title": r["title"],
        "authors": f"{s['sortfirstauthor']} et al." if len(s.get("authors", [])) > 1 else s["sortfirstauthor"],
        "journal": s["source"], "scope": SCOPE[r["sector"]], "geographic_link": link,
        "pmid": r["pmid"], "doi": r["doi"] or None,
        "source_url": f"https://pubmed.ncbi.nlm.nih.gov/{r['pmid']}/"})
records.sort(key=lambda x: (-x["year"], x["id"]))
out = {"schema_version": "1.0", "edition": "pie_amr_atlas",
       "selection_note": ("Selezione curata il 2026-11-19, integrata il 2026-12-11 con PMID 43106727 e il 2026-12-20 con "
                          "PMID 43122198: studi regionali o locali con collegamento territoriale esplicito al Piemonte "
                          "(titolo/abstract, o testo integrale open access per i casi dubbi). Per PMID 43106727 il Piemonte "
                          "non compare nel testo e si pubblica solo il conteggio di isolati: i tassi di resistenza del paper "
                          "sono nazionali (Italia vs Spagna), la provenienza regionale deriva dai metadati NCBI BioSample "
                          "(geo_loc_name) citati nella Data Availability, e 14 isolati italiani non hanno regione dichiarata. "
                          "PMID 43122198 (Bellato et al., 2026, CC BY) è fauna selvatica: ricci ricoverati al centro di "
                          "recupero di Torino. L'afferenza degli autori da sola non basta. Esclusi per ora gli studi di sola "
                          "resistenza antifungina e ai biocidi (decisione di ambito aperta). Non equivale a una revisione "
                          "sistematica e gli studi locali non sono trasformati in stime regionali."),
       "records": records}
(ROOT / "public/data/literature-catalog.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(len(records))
