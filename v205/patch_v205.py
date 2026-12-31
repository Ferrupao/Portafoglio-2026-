#!/usr/bin/env python3
"""Overlay V205 on the verified V204 Android sources (strict and non-destructive)."""
from pathlib import Path
import shutil

root = Path("android-v187")
java = root / "app/src/main/java/it/portafoglio2026/v3"

def one(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{label}: expected exactly one matching anchor, got {count}")
    return source.replace(old, new)

for filename in ("DirectaSnapshotData.java", "DirectaHistoricalActivity.java"):
    shutil.copyfile(Path("v205") / filename, java / filename)

gradle = root / "app/build.gradle"
source = gradle.read_text(encoding="utf-8")
source = one(source, "versionCode 204", "versionCode 205", "version code")
source = one(source, "3.4.111-v204-real-test", "3.4.112-v205-history-test", "version name")
gradle.write_text(source, encoding="utf-8")

manifest = root / "app/src/main/AndroidManifest.xml"
source = manifest.read_text(encoding="utf-8")
source = one(source, "Portafoglio V204 Test", "Portafoglio V205 Test", "app label")
source = one(source, "</application>",
             '    <activity android:name="it.portafoglio2026.v3.DirectaHistoricalActivity" android:exported="false"/>\n</application>',
             "register historical activity")
manifest.write_text(source, encoding="utf-8")

import_page = java / "PatrimonioImportActivity.java"
source = import_page.read_text(encoding="utf-8")
source = one(source, '"Importazione patrimonio Directa · V204"',
             '"Importazione patrimonio Directa · V205"', "import header")
source = one(
    source,
    'history.setOnClickListener(v->status.setText(getSharedPreferences("directa_historical_snapshots",MODE_PRIVATE).getString("last_summary","Nessuna fotografia salvata")));',
    'history.setText("Consulta i titoli dello storico");\n'
    '              history.setOnClickListener(v->startActivity(new Intent(this,DirectaHistoricalActivity.class)));',
    "open historical portfolio")
source = one(
    source,
    '.putString("snapshot_"+snap.date,details.toString()).putString("last_summary",summary).apply();',
    '.putString("snapshot_"+snap.date,details.toString())'
    '.putString("snapshot_meta_"+snap.date,snap.cash+"|"+snap.securities)'
    '.putString("last_summary",summary).apply();',
    "store cash and securities on future imports")
source = one(
    source, 'LinearLayout l=new LinearLayout(this);l.setOrientation(1);l.setPadding(24,36,24,24);',
    'getWindow().setStatusBarColor(0xff17191b);'
    'getWindow().setNavigationBarColor(0xff17191b);'
    'getWindow().getDecorView().setSystemUiVisibility(0);'
    'LinearLayout l=new LinearLayout(this);l.setOrientation(1);'
    'l.setBackgroundColor(0xff17191b);'
    'int pad=Math.round(18*getResources().getDisplayMetrics().density);'
    'l.setPadding(pad,pad*2,pad,pad);',
    "dark themed import layout")
source = one(source, 'title.setTextSize(22);l.addView(title);',
             'title.setTextSize(22);title.setTextColor(0xffffffff);l.addView(title);', "title colors")
source = one(source, 'l.addView(status);',
             'status.setTextColor(0xffb6c3c4);l.addView(status);', "status colors")
source = one(source, 'l.addView(pick);', 'TealButtons.style(pick);l.addView(pick);', "pick styling")
source = one(source, 'l.addView(history);', 'TealButtons.style(history);l.addView(history);', "history styling")
import_page.write_text(source, encoding="utf-8")

main = java / "MainActivity.java"
source = main.read_text(encoding="utf-8")
source = one(source, '"V204 · "', '"V205 · "', "main version")
anchor = 'reportV187.addView(importButtonV187,TealButtons.vertical(importButtonV187));'
new = anchor + '\n' + '''
                  Button historicalV205=primaryBtn("Patrimonio storico Directa");
                  reportV187.addView(historicalV205,TealButtons.vertical(historicalV205));
                  historicalV205.setOnClickListener(v->startActivity(new Intent(this,DirectaHistoricalActivity.class)));'''
source = one(source, anchor, new, "home historical portfolio button")
main.write_text(source, encoding="utf-8")
print("V205 overlay applied: historical viewer + legacy data compatibility; no live holdings modified.")
