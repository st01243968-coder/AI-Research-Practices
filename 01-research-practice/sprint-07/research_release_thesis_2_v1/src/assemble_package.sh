#!/bin/bash
set -e
ROOT=/home/thesis2; P=$ROOT/package; rm -rf $P; mkdir -p $P; cd $ROOT; python3 code/build_sprint_docs.py; cp -r sprints/* $P/
S4=$P/Sprint_04; S5=$P/Sprint_05; S6=$P/Sprint_06; S7=$P/Sprint_07
mkdir -p $S4/src $S4/tests $S4/results $S5/src $S5/results/raw $S6/src $S6/results $S7/src $S7/figures
cd $ROOT/code; cp channel.py features.py sphinx_asr.py build_features.py rerun_r2.py train_eval.py $S4/src/; cp $ROOT/tests/test_pipeline.py $S4/tests/; cp $ROOT/results/environment.json $S4/results/
cp analyze.py latency.py $S5/src/; cp repro_check.py $S6/src/; cp build_manuscript2.py build_sprint_docs.py assemble_package.sh $S7/src/
cd $ROOT/results; cp acc_by_condition.csv acc_by_speaker.csv comparisons.csv verdicts.json latency.json environment.json fig_*.png $S5/results/
cp raw/labels.npy raw/speakers.npy raw/pred_R1.npy raw/pred_R1_meta.json raw/sphinx_*.npy $S5/results/raw/
cp repro_check.json repro_check_first_pass.json $S6/results/; cp -r raw_R2_stateful_decoder $S6/results/
cp fig_codecs.png fig_loss.png fig_training.png $S7/figures/
cp $ROOT/out/Research_Manuscript_Thesis2.docx $S7/Short_Manuscript_v1.docx; cp $ROOT/out/Research_Manuscript_Thesis2.docx $S7/research_release_v1/Short_Manuscript_v1.docx
cd $P; python3 - <<'PY'
import csv, hashlib, os
roles={"Research_Problem_Statement.md":"Research Problem Statement","Research_Proposal_v1.md":"Research Proposal","Literature_Review_Matrix.md":"Literature Review Matrix","references.bib":"Bibliography (BibTeX)","Experimental_Protocol_v1.md":"Experimental Protocol (UA)","Protocol.md":"Protocol fixed before the main run (EN)","Implementation_Report_v1.md":"Implementation Report","Experimental_Results_v1.md":"Experimental Results","Reproducibility_Report_v1.md":"Reproducibility Report","Results_and_Discussion_v1.md":"Results and Discussion","Short_Manuscript_v1.docx":"Manuscript","Conference_Abstract_v1.md":"Conference abstract","Research_Release_v1_Checklist.md":"Release checklist","verdicts.json":"Verdicts","acc_by_condition.csv":"Accuracy table","comparisons.csv":"Paired differences","latency.json":"Latency","environment.json":"Environment","repro_check.json":"Reproducibility check","repro_check_first_pass.json":"Reproducibility check, first pass (before R2 fix)"}
rows=[]
for d,_,fs in os.walk("."):
    for f in fs:
        p=os.path.join(d,f)[2:]
        if p=="Sprint_07/artifact_manifest.csv": continue
        b=open(p,"rb").read()
        role=roles.get(f) or ("Code" if p.endswith((".py",".sh")) else "Figure" if p.endswith(".png") else "Raw / auxiliary output" if "raw" in p else "Supporting file")
        rows.append([role,p,"PRESENT",len(b),hashlib.sha256(b).hexdigest()])
rows.sort(key=lambda r:r[1])
with open("Sprint_07/artifact_manifest.csv","w",newline="") as fh:
    w=csv.writer(fh,lineterminator="\r\n"); w.writerow(["role","relative_path","status","size_bytes","sha256"]); w.writerows(rows)
print("manifest rows",len(rows))
PY
