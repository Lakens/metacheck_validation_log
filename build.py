"""Builds the website from the private repository metacheck_validation (the folder beside this one):
copies the four rendered reports, writes the lists of papers per module, and writes index.html.
python build.py"""
import csv, collections, html, os, shutil, re
V = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "metacheck_validation")
OUT = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(OUT, "reports"), exist_ok=True); os.makedirs(os.path.join(OUT, "papers"), exist_ok=True)

REPORTS = {"stat_p_nonsig": "stat_p_nonsig/interpretation/report.html", "stat_p_nonsig_finding": "stat_p_nonsig/README.html",
           "marginal": "marginal/v-0.6.1.38/report.html", "ethics_check": "ethics_check/README.html",
           "power": "power/v-03/validation_document/README.html"}
for name, path in REPORTS.items(): shutil.copyfile(os.path.join(V, path), os.path.join(OUT, "reports", name + ".html"))

# journal behind the name of a collection; a name that is not here is shown as it is
JOURNAL = {"animcog": "Animal Cognition", "bmcmed": "BMC Medicine", "bmcoral": "BMC Oral Health", "cognition": "Cognition",
  "cogpsych": "Cognitive Psychology", "collabra": "Collabra: Psychology", "commpsych": "Communications Psychology",
  "ece3": "Ecology and Evolution", "ejsp": "European Journal of Social Psychology", "elife": "eLife",
  "frontiers": "Frontiers in Psychology", "glasgow_spn": "University of Glasgow, School of Psychology and Neuroscience (papers of its researchers)",
  "ijos": "International Journal of Oral Science", "iperc": "i-Perception", "jdm": "Judgment and Decision Making",
  "jesp": "Journal of Experimental Social Psychology", "jml": "Journal of Memory and Language", "joc": "Journal of Cognition",
  "jsportsci": "Journal of Sports Sciences", "jssm": "Journal of Sports Science and Medicine", "metapsych": "Meta-Psychology",
  "natcomm": "Nature Communications", "openmind": "Open Mind", "plosbio": "PLOS Biology", "plosmed": "PLOS Medicine",
  "plosone": "PLOS ONE", "psychsci": "Psychological Science", "psychsci_oa": "Psychological Science (open access articles)",
  "scan": "Social Cognitive and Affective Neuroscience", "spps": "Social Psychological and Personality Science",
  "psyarxiv": "PsyArXiv (preprints)", "medrxiv": "medRxiv (preprints)", "metaarxiv": "MetaArXiv (preprints)",
  "edarxiv": "EdArXiv (preprints)", "socarxiv": "SocArXiv (preprints)", "ecoevorxiv": "EcoEvoRxiv (preprints)", "sportrxiv": "SportRxiv (preprints)"}
def base(c): return re.sub(r"(_xml)?(_publisher)?$", "", c)
def journal(c): return JOURNAL.get(base(c), base(c))

def rows(path, **kw): return list(csv.DictReader(open(os.path.join(V, path), encoding="utf-8-sig"), **kw))
LISTS = {}
r = rows("stat_p_nonsig/interpretation/data/sentences_final.csv")
LISTS["stat_p_nonsig"] = {(x["database"], x["paper_id"]) for x in r}
r = rows("ethics_check/papers/journal_articles/sample.csv")
LISTS["ethics_check"] = {(x["collection"], x["paper_id"]) for x in r}
r = rows("power/v-03/validation_document/data/paragraphs.csv")
LISTS["power"] = {(x["collection"], x["paper"]) for x in r}
m = set()
for f in ("sentences_rounds.csv", "sentences_missed.csv", "start_samples.csv"):
    m |= {(x["collection"], x["paper_id"]) for x in rows("marginal/v-0.6.1.38/data/" + f)}
LISTS["marginal"] = m
COUNTS = {}
for mod, s in LISTS.items():
    with open(os.path.join(OUT, "papers", mod + ".csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh); w.writerow(["module", "collection", "journal_or_source", "paper_id"])
        for c, p in sorted(s): w.writerow([mod, c, journal(c), p])
    COUNTS[mod] = collections.Counter(journal(c) for c, p in s)

def papers_table(mod):
    c = COUNTS[mod]; n = sum(c.values())
    body = "".join(f"<tr><td>{html.escape(j)}</td><td class='num'>{k:,}</td></tr>" for j, k in sorted(c.items(), key=lambda x: (-x[1], x[0])))
    return (f"<details><summary>The {n:,} papers by journal or source</summary><table><thead><tr><th>Journal or source</th><th class='num'>Papers</th></tr></thead>"
            f"<tbody>{body}</tbody></table><p><a href='papers/{mod}.csv'>Download the list of papers (CSV)</a></p></details>")

page = open(os.path.join(OUT, "index_template.html"), encoding="utf-8").read()
for mod in LISTS: page = page.replace("{{papers_" + mod + "}}", papers_table(mod)).replace("{{n_" + mod + "}}", f"{sum(COUNTS[mod].values()):,}")
assert "{{" not in page, re.findall(r"\{\{[^}]*\}\}", page)
open(os.path.join(OUT, "index.html"), "w", encoding="utf-8", newline="\n").write(page)
print({m: sum(c.values()) for m, c in COUNTS.items()})
print("names without a journal:", sorted({j for c in COUNTS.values() for j in c if j not in JOURNAL.values()}))
