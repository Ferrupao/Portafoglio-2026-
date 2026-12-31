#!/usr/bin/env python3
"""V207: historical composition and conservative tax warning. Never change current balances."""
from pathlib import Path
import shutil

root = Path("android-v187")
base = root / "app/src/main/java/it/portafoglio2026/v3"
def one(src,old,new,name):
    n=src.count(old)
    if n!=1: raise AssertionError(name+": expected one anchor; got "+str(n))
    return src.replace(old,new)

gradle=root/"app/build.gradle"
s=gradle.read_text(encoding="utf-8")
s=one(s,"versionCode 206","versionCode 207","versionCode")
s=one(s,"3.4.113-v206-imports-test","3.4.114-v207-history-tax-audit-test","versionName")
gradle.write_text(s,encoding="utf-8")

manifest=root/"app/src/main/AndroidManifest.xml"
s=manifest.read_text(encoding="utf-8")
s=one(s,"Portafoglio V206 Test","Portafoglio V207 Test","label")
manifest.write_text(s,encoding="utf-8")

shutil.copyfile(Path("v207/HistoricalAssetGroups.java"),base/"HistoricalAssetGroups.java")
p=base/"DirectaHistoricalActivity.java"
s=p.read_text(encoding="utf-8")
s=one(s,
    'getWindow().getDecorView().setSystemUiVisibility(0);\n        render();',
    'getWindow().getDecorView().setSystemUiVisibility(0);\n'
    '        if(android.os.Build.VERSION.SDK_INT>=30)getWindow().setDecorFitsSystemWindows(true);\n'
    '        render();',
    "system bar fits")
s=one(s,
    'scroll.setBackgroundColor(BG);\n        LinearLayout body =',
    'scroll.setBackgroundColor(BG);\n        scroll.setClipToPadding(true);\n'
    '        scroll.setOnApplyWindowInsetsListener((view,insets)->{\n'
    '            if(android.os.Build.VERSION.SDK_INT>=30){\n'
    '                android.graphics.Insets bars=insets.getInsets(android.view.WindowInsets.Type.systemBars()|android.view.WindowInsets.Type.displayCutout());\n'
    '                scroll.setPadding(0,bars.top,0,bars.bottom);\n'
    '            }else scroll.setPadding(0,insets.getSystemWindowInsetTop(),0,insets.getSystemWindowInsetBottom());\n'
    '            return insets;\n'
    '        });\n        LinearLayout body =',
    "insets")
s=one(s,
    '        line(body, "Elenco titoli · " + snapshot.positions.size(), 20, Color.WHITE, true, 24);',
    '''        LinearLayout breakdown=section(body);
        line(breakdown,"Composizione patrimonio storico",18,Color.WHITE,true,0);
        line(breakdown,"Classificazione indicativa per denominazione: verificare gli strumenti non riconosciuti.",12,0xffafbdbe,false,8);
        java.util.Map<String,Double> groups=HistoricalAssetGroups.values(snapshot);
        double total= snapshot.total==null ? snapshot.securities : snapshot.total;
        if(total>0){
            int row=0;
            for(java.util.Map.Entry<String,Double> group:groups.entrySet()){
                if(group.getValue()<0.005)continue;
                double percent=100*group.getValue()/total;
                line(breakdown,group.getKey()+"  ·  "+euro(group.getValue())+
                    "  ·  "+String.format(Locale.ITALY,"%.2f%%",percent),15,
                    row%2==0?TEAL:Color.WHITE,true,10);
                LinearLayout track=new LinearLayout(this);
                track.setOrientation(LinearLayout.HORIZONTAL);
                track.setBackground(background(0xff3d464a,6,0));
                LinearLayout.LayoutParams trackLp=new LinearLayout.LayoutParams(-1,dp(9));
                trackLp.topMargin=dp(4);
                breakdown.addView(track,trackLp);
                View filled=new View(this);
                filled.setBackground(background(0xff68d8c8,6,0));
                track.addView(filled,new LinearLayout.LayoutParams(0,dp(9),
                   (float)Math.max(0.001,Math.min(100,percent))));
                View remaining=new View(this);
                track.addView(remaining,new LinearLayout.LayoutParams(0,dp(9),
                   (float)Math.max(0.001,100-Math.min(100,percent))));
                row++;
            }
        }
        if(snapshot.cash==null)line(breakdown,"Percentuali riferite ai soli titoli: liquidità non disponibile.",12,0xffafbdbe,false,10);
        line(body, "Elenco titoli · " + snapshot.positions.size(), 20, Color.WHITE, true, 24);''',
    "history breakdown")
s=one(s,
    ' + "   ·   Prezzo " + euro(holding.price),',
    ' + "   ·   Prezzo " + String.format(Locale.ITALY,"%,.4f €",holding.price),',
    "four-digit price display")
p.write_text(s,encoding="utf-8")

main=base/"MainActivity.java"
s=main.read_text(encoding="utf-8")
s=one(s,'"V206 · "','"V207 · "',"version title")
anchor='historicalV205.setOnClickListener(v->startActivity(new Intent(this,DirectaHistoricalActivity.class)));content.addView(reportV187);'
addition=anchor+'''
        // Keep the live portfolio untouched; render the saved Directa snapshot with an explicit historical date.
        try{
            android.content.SharedPreferences h=getSharedPreferences("directa_historical_snapshots",MODE_PRIVATE);
            String summary=h.getString("last_summary","");
            if(summary.length()>=10 && !DirectaSnapshotData.sortKey(summary.substring(0,10)).isEmpty()){
                String date=summary.substring(0,10);
                DirectaSnapshotData.Snapshot snapshot=DirectaSnapshotData.read(date,
                   h.getString("snapshot_"+date,""),
                   h.getString("snapshot_meta_"+date,""),summary);
                LinearLayout histPanel=card();
                histPanel.addView(sectionTitle("Composizione storica Directa · "+date));
                histPanel.addView(tv("STORICO — non è il patrimonio attuale",13,true));
                histPanel.addView(tv("Titoli: "+euro.format(snapshot.securities)+" €"+
                   (snapshot.total==null?"":" · Patrimonio: "+euro.format(snapshot.total)+" €"),15,true));
                java.util.Map<String,Double> groups=HistoricalAssetGroups.values(snapshot);
                double denominator=snapshot.total==null?snapshot.securities:snapshot.total;
                for(java.util.Map.Entry<String,Double> group:groups.entrySet()){
                    if(group.getValue()<0.005)continue;
                    double pct=denominator>0?100*group.getValue()/denominator:0;
                    histPanel.addView(tv(group.getKey()+"  "+euro.format(group.getValue())+
                        " €  ·  "+String.format(java.util.Locale.ITALY,"%.2f%%",pct),14,false));
                }
                Button openHist=ghostBtn("Apri patrimonio storico");
                openHist.setOnClickListener(v->startActivity(new Intent(this,DirectaHistoricalActivity.class)));
                histPanel.addView(openHist);
                content.addView(histPanel);
            }
        }catch(Exception ignored){/* Never disrupt dashboard or mutate database due to an old snapshot */}'''
s=one(s,anchor,addition,"historical home composition")
main.write_text(s,encoding="utf-8")
print("V207: historical category breakdown and native four-decimal prices integrated.")
