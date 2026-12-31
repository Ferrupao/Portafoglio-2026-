from pathlib import Path
src=Path('android-v187/app/src/main/java/it/portafoglio2026/v3/MainActivity.java').read_text(encoding='utf-8')
lines=src.splitlines()
words=['Importazioni estratti conto','Importa estratto conto','Aggiornamento mensile','choosePortfolioForPdfImport','startStatementImport(','reportButtonV187','importButtonV187','reportV187','Apri storico annuale','renderImport','Importazioni','Situazione patrimoniale','Rendiconto e dati','importPdf','PDF / CSV']
for word in words:
    found=[i for i,line in enumerate(lines) if word in line]
    print('=== SEARCH '+word+' COUNT '+str(len(found))+' ===')
    for i in found[:5]:
        print('--- LINE '+str(i+1)+' ---')
        for n in range(max(0,i-5),min(len(lines),i+8)):
            print(str(n+1)+': '+lines[n][:350])
