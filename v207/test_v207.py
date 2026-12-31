from pathlib import Path
src=Path('android-v187/app/src/main/java/it/portafoglio2026/v3')
app=(src/'MainActivity.java').read_text(encoding="utf-8")
history=(src/'DirectaHistoricalActivity.java').read_text(encoding="utf-8")
gradle=Path('android-v187/app/build.gradle').read_text()
assert 'versionCode 207' in gradle
assert 'Composizione storica Directa' in app
assert 'STORICO — non è il patrimonio attuale' in app
assert 'HistoricalAssetGroups.values(snapshot)' in app
assert 'HistoricalAssetGroups.values(snapshot)' in history
assert 'String.format(Locale.ITALY,"%,.4f €",holding.price)' in history
assert 'android.view.WindowInsets.Type.systemBars()' in history
assert 'NETTO PROVENTI NON VERIFICATO' in app
assert 'Ritenute non attribuite' in app
assert 'fiscalReview?"Netto da verificare"' in app
assert 'showFiscalAuditV207(broker);' in app
assert 'showFiscalAuditV207(brokerFilter());' in app
assert 'db.isStatementImported(target,hash)' in app, "dedupe damaged"
assert 'startActivity(new Intent(this,DirectaHistoricalActivity.class))' in app
assert 'showStatementImportCenter()' in app, "single import hub damaged"
print("V207 source invariants passed; historical data and current balances separate.")
