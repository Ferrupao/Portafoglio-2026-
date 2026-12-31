#!/usr/bin/env python3
"""V206: one document-import hub; backup stays separate from the rendiconto."""
from pathlib import Path
import re

root = Path("android-v187")
java = root / "app/src/main/java/it/portafoglio2026/v3"
main = java / "MainActivity.java"

def once(src, old, new, description):
    n = src.count(old)
    if n != 1:
        raise AssertionError(f"{description}: expected one occurrence, got {n}")
    return src.replace(old, new)

gradle = root / "app/build.gradle"
text = gradle.read_text(encoding="utf-8")
text = once(text, "versionCode 205", "versionCode 206", "versionCode")
text = once(text, "3.4.112-v205-history-test", "3.4.113-v206-imports-test", "versionName")
gradle.write_text(text, encoding="utf-8")

manifest = root / "app/src/main/AndroidManifest.xml"
text = manifest.read_text(encoding="utf-8")
text = once(text, "Portafoglio V205 Test", "Portafoglio V206 Test", "Android label")
manifest.write_text(text, encoding="utf-8")

text = main.read_text(encoding="utf-8")
text = once(text, '"V205 · "', '"V206 · "', "main version")
text = once(text, 'sectionTitle("Rendiconto e dati")', 'sectionTitle("Rendiconto")', "report section heading")
text = once(text, 'heading("Importazioni estratti conto","Tutti i portafogli");',
            'heading("Importazioni","Documenti dei portafogli");', "hub heading")
text = once(text,
            'LinearLayout intro=card();intro.addView(tv("Aggiornamento mensile • PDF / CSV / immagini (selezione multipla)",17,true));content.addView(intro);',
            'LinearLayout intro=card();intro.addView(tv("Scegli il documento da importare. Una sola area per gli estratti conto e le situazioni patrimoniali.",16,true));'
            'intro.addView(tv("Documenti già acquisiti: gli estratti conto vengono verificati per evitare doppie importazioni; le fotografie patrimoniali sono conservate per data.",13,false));'
            'content.addView(intro);',
            "hub guidance")
old_loop = 'for(String b:db.portfolioNames(true)){LinearLayout c=card();c.addView(tv(b+" • "+db.getBrokerProfile(b),16,true));Button x=btn("Importa estratto conto • "+b);x.setOnClickListener(v->startStatementImport(b));c.addView(x);content.addView(c);}'
new_loop = '''for(String b:db.portfolioNames(true)){
            String profile=db.getBrokerProfile(b);
            boolean directa="Directa".equalsIgnoreCase(profile)||b.toLowerCase(java.util.Locale.ITALY).contains("directa");
            boolean trade="Trade Republic".equalsIgnoreCase(profile)||b.toLowerCase(java.util.Locale.ITALY).contains("trade republic");
            LinearLayout c=card();
            c.addView(sectionTitle(b+" · "+profile));
            if(directa){
                Button movements=btn("1 · Directa — Estratto conto e movimenti");
                movements.setOnClickListener(v->pickStatementV206(b));
                c.addView(movements);
                Button historical=btn("2 · Directa — Situazione patrimoniale");
                historical.setOnClickListener(v->startActivity(new Intent(this,PatrimonioImportActivity.class)));
                c.addView(historical);
                c.addView(tv("Le situazioni patrimoniali vengono salvate con la data del PDF: non sostituiscono le quotazioni attuali.",12,false));
            }else if(trade){
                Button movements=btn("3 · Trade Republic — Estratti PDF / CSV");
                movements.setOnClickListener(v->pickStatementV206(b));
                c.addView(movements);
            }else{
                Button movements=btn("Estratto conto — "+b);
                movements.setOnClickListener(v->pickStatementV206(b));
                c.addView(movements);
            }
            content.addView(c);
        }
        LinearLayout historicLink=card();
        Button seeHistory=ghostBtn("Consulta il patrimonio storico Directa");
        seeHistory.setOnClickListener(v->startActivity(new Intent(this,DirectaHistoricalActivity.class)));
        historicLink.addView(seeHistory);
        content.addView(historicLink);'''
text = once(text,old_loop,new_loop,"three explicit import document types")

# Use existing readStatementFile, hash deduplication and pending portfolio fields.
anchor = '    void startStatementImport(String broker){'
helper = '''    void pickStatementV206(String broker){
        if(broker==null||!db.portfolioExists(broker)){
            toast("Portafoglio non valido");return;
        }
        pendingImportPortfolio=broker;
        pendingDirectaImport=null;
        pendingStatementHash="";
        pendingStatementName="";
        openPortfolioStatement();
    }

'''
text = once(text,anchor,helper+anchor,"shared broker-specific file picker")

# All previous scattered import entry points navigate to the hub.
text = once(text,
            'Button imp=ghostBtn("Importa estratto conto");imp.setOnClickListener(v->showStatementImportCenter());manage.addView(imp);',
            '',"home portfolio management duplicate importer")
text = once(text,
            'Button imp=ghostBtn("Importa estratto conto");imp.setOnClickListener(v->startStatementImport(current));',
            '',"dashboard duplicate importer")
text = once(text,'a2.addView(imp,new LinearLayout.LayoutParams(0,dp(54),1));gap(a2,6);',
            '',"remove dashboard import button")
text = once(text,'final String[] opts={"INSERIMENTO MANUALE","IMPORTA DA FILE"};',
            'final String[] opts={"INSERIMENTO MANUALE","APRI IMPORTAZIONI"};',
            "update wealth options")
text = once(text,'else startStatementImport(broker);',
            'else showStatementImportCenter();',
            "route wealth updates to import hub")

# Keep the report read-only; move backup & restore into Altro.
backup_start = text.index('        Button backupButtonV187=btn("Esporta backup completo");')
history_start = text.index('Button historicalV205=primaryBtn("Patrimonio storico Directa");',backup_start)
assert 'Button importButtonV187=btn("Importa backup CSV");' in text[backup_start:history_start]
text = text[:backup_start] + '        ' + text[history_start:]

# Altro must be accessible from both Home and other portfolio screens.
text = once(text,
  'String[] a={"Esporta backup completo","Aggiungi portafoglio","Aggiorna patrimonio","Importa estratto conto","Impostazioni","Novità DEV","Avvertenza"};',
  'String[] a={"Importazioni","Backup e ripristino","Aggiungi portafoglio","Aggiorna patrimonio","Impostazioni","Novità DEV","Avvertenza"};',
  "more menu home")
text = once(text,
  'if(w==0)exportCsv();else if(w==1)addPortfolioDialog();else if(w==2)choosePortfolioForWealthUpdate();else if(w==3)showStatementImportCenter();else if(w==4)showGeneralSettings();else if(w==5)showBetaNotes();',
  'if(w==0)showStatementImportCenter();else if(w==1)showBackupCenterV206();else if(w==2)addPortfolioDialog();else if(w==3)choosePortfolioForWealthUpdate();else if(w==4)showGeneralSettings();else if(w==5)showBetaNotes();',
  "home menu destinations")
text = once(text,
  'String[] a={"Dashboard","Performance","Rendimento","Storico","Impostazioni"};',
  'String[] a={"Dashboard","Performance","Rendimento","Storico","Importazioni","Backup e ripristino","Impostazioni"};',
  "more menu other portfolios")
text = once(text,
  'if(w==0)showDashboard();else if(w==1)showPerformance(1,Calendar.getInstance().get(Calendar.MONTH)+1,null);else if(w==2)showReturns();else if(w==3)showHistory();else showSettings();',
  'if(w==0)showDashboard();else if(w==1)showPerformance(1,Calendar.getInstance().get(Calendar.MONTH)+1,null);else if(w==2)showReturns();else if(w==3)showHistory();else if(w==4)showStatementImportCenter();else if(w==5)showBackupCenterV206();else showSettings();',
  "other menu destinations")

# No changes to backup CSV format or to SQLite statement import logic.
backup = '''    void showBackupCenterV206(){
        current=TOTAL;menuGrid.setVisibility(View.VISIBLE);
        heading("Backup e ripristino","Dati dell'app");
        LinearLayout box=card();
        box.addView(sectionTitle("Archivio Portafoglio"));
        box.addView(tv("I backup CSV sono diversi dagli estratti conto Directa e Trade Republic.",14,false));
        Button export=btn("Esporta backup completo");
        export.setOnClickListener(v->exportCsv());
        box.addView(export);
        Button restore=btn("Importa backup CSV");
        restore.setOnClickListener(v->{
            android.content.Intent pick=new android.content.Intent(android.content.Intent.ACTION_OPEN_DOCUMENT);
            pick.addCategory(android.content.Intent.CATEGORY_OPENABLE);
            pick.setType("*/*");
            startActivityForResult(pick,42);
        });
        box.addView(restore);
        content.addView(box);
        scheduleItalianUiV3470();
    }

'''
text = once(text,'    void showStatementImportCenter(){',
            backup+'    void showStatementImportCenter(){',
            "separate backup view")
assert 'Button importButtonV187=' not in text
assert 'Button imp=ghostBtn("Importa estratto conto")' not in text
assert text.count('void pickStatementV206(')==1
assert all(x in text for x in ('1 · Directa','2 · Directa','3 · Trade Republic'))
main.write_text(text, encoding="utf-8")
print("V206 import hub ready: three file types, one document entry center, separate backup.")
