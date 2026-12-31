from pathlib import Path
src=Path('android-v187/app/src/main/java/it/portafoglio2026/v3/MainActivity.java').read_text(encoding="utf-8")
db=Path('android-v187/app/src/main/java/it/portafoglio2026/v3/DbHelper.java').read_text(encoding="utf-8")
report=Path('android-v187/app/src/main/java/it/portafoglio2026/v3/MonthlyReportActivity.java').read_text(encoding="utf-8")
for filename,s,terms in [
("MainActivity",src,["void showIncome","void showProvent","Proventi di","sumIncomeTaxes","hasIncompleteNet","void addFinancialHistorySection","Contabilità: costi","IMPOSTA","parseDirectaMonthly","RENDIMENTO","void showDashboard"]),
("DbHelper",db,["sumIncomeTaxes","sumKnownNet","hasIncompleteNet","sumCosts","income","tax","movements","CREATE TABLE","addCost","listCosts"]),
("MonthlyReportActivity",report,["tax","income","sumIncomeTaxes","Proventi","Ritenute","net"])]: 
    lines=s.splitlines()
    print("### FILE",filename,len(lines),"LINES ###")
    out=set()
    for term in terms:
        found=[i for i,l in enumerate(lines) if term.lower() in l.lower()]
        print("--- TERM",term, "COUNT",len(found),"---")
        for i in found[:5]:
            for n in range(max(0,i-2),min(len(lines),i+4)):out.add(n)
    for n in sorted(out):
        print(f"{n+1}: {lines[n][:850]}")
