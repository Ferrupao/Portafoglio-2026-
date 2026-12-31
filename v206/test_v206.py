from pathlib import Path
src=Path('android-v187/app/src/main/java/it/portafoglio2026/v3/MainActivity.java').read_text(encoding="utf-8")
app=Path('android-v187/app/build.gradle').read_text(encoding="utf-8")
assert "versionCode 206" in app
assert 'heading("Importazioni","Documenti dei portafogli")' in src
assert src.count('void pickStatementV206(')==1
for action in [
    "1 · Directa — Estratto conto e movimenti",
    "2 · Directa — Situazione patrimoniale",
    "3 · Trade Republic — Estratti PDF / CSV"
]:
    assert src.count(action)==1,action
assert 'Button importButtonV187=' not in src
assert 'Button imp=ghostBtn("Importa estratto conto")' not in src
assert 'heading("Backup e ripristino","Dati dell\'app")' in src
assert 'startActivityForResult(pick,42)' in src
assert 'startActivity(new Intent(this,DirectaHistoricalActivity.class))' in src
assert 'db.isStatementImported(target,hash)' in src, "PDF hash dedupe lost"
assert 'pendingImportPortfolio=broker' in src, "Broker selection lost"
report=src.split('LinearLayout reportV187=card();',1)[1].split('content.addView(reportV187);',1)[0]
assert 'Importa backup CSV' not in report
assert 'Esporta backup completo' not in report
print("V206 UI tests passed: 3 import document types, independent backup, historic unchanged.")
