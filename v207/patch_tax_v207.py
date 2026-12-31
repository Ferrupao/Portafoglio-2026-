#!/usr/bin/env python3
"""Read-only reconciliation of fiscal cost records; no mutation of tax rates or income."""
from pathlib import Path
import shutil

java=Path("android-v187/app/src/main/java/it/portafoglio2026/v3")
shutil.copyfile(Path("v207/FiscalCostCategories.java"),java/"FiscalCostCategories.java")
p=java/"MainActivity.java"
s=p.read_text(encoding="utf-8")

def once(old,new,name):
    global s
    found=s.count(old)
    if found!=1:
        raise AssertionError(f"{name}: expected one anchor; got {found}")
    s=s.replace(old,new)

methods=r'''    boolean hasUnassignedTaxesV207(String broker){
        try(Cursor c=db.costs(broker)){
            while(c.moveToNext()){
                String date=c.getString(c.getColumnIndexOrThrow("date"));
                if(date==null||!date.startsWith("2026-"))continue;
                String kind=c.getString(c.getColumnIndexOrThrow("cost_kind"));
                if(!"IMPOSTA".equalsIgnoreCase(kind))continue;
                String type=c.getString(c.getColumnIndexOrThrow("cost_type"));
                String notes=c.getString(c.getColumnIndexOrThrow("notes"));
                if(FiscalCostCategories.UNASSIGNED.equals(
                    FiscalCostCategories.classify(type,notes)))return true;
            }
        }catch(Exception ignored){}
        return false;
    }

    void showFiscalAuditV207(String broker){
        double stamp=0,gains=0,unassigned=0,other=0;
        int count=0;
        try(Cursor c=db.costs(broker)){
            while(c.moveToNext()){
                String date=c.getString(c.getColumnIndexOrThrow("date"));
                if(date==null||!date.startsWith("2026-"))continue;
                String kind=c.getString(c.getColumnIndexOrThrow("cost_kind"));
                if(!"IMPOSTA".equalsIgnoreCase(kind))continue;
                double amount=c.getDouble(c.getColumnIndexOrThrow("amount"));
                String type=c.getString(c.getColumnIndexOrThrow("cost_type"));
                String notes=c.getString(c.getColumnIndexOrThrow("notes"));
                String group=FiscalCostCategories.classify(type,notes);
                if(FiscalCostCategories.STAMP.equals(group))stamp+=amount;
                else if(FiscalCostCategories.GAINS.equals(group))gains+=amount;
                else if(FiscalCostCategories.UNASSIGNED.equals(group))unassigned+=amount;
                else other+=amount;
                count++;
            }
        }catch(Exception ignored){return;}
        if(count==0)return;
        LinearLayout panel=card();
        panel.addView(sectionTitle("Verifica ritenute 2026"));
        panel.addView(tv("Imposte registrate nell'estratto Directa, non tutte abbinate ai singoli proventi.",14,true));
        panel.addView(tv("Imposta di bollo: "+euro.format(stamp)+" €",13,false));
        panel.addView(tv("Ritenute su plusvalenze riconoscibili: "+euro.format(gains)+" €",13,false));
        panel.addView(tv("Ritenute non attribuite: "+euro.format(unassigned)+" €",13,false));
        panel.addView(tv("Altre imposte: "+euro.format(other)+" €",13,false));
        panel.addView(tv("Totale imposte registrate nel 2026: "+euro.format(stamp+gains+unassigned+other)+" €",14,true));
        if(unassigned>0.005){
            panel.addView(financeText("NETTO PROVENTI NON VERIFICATO: ritenute ancora da abbinare.",13,C_RED,true));
            panel.addView(tv("Bollo e ritenute su plusvalenze sono costi distinti. Non vengono sottratti automaticamente a cedole o dividendi.",12,false));
        }
        content.addView(panel);
    }

'''
once("    void showIncome(){",methods+"    void showIncome(){","add fiscal methods")
once('double monthNet=scopeIncomeMonth(curMonth,"net");',
     'double monthNet=scopeIncomeMonth(curMonth,"net");boolean fiscalReview=hasUnassignedTaxesV207(broker);',
     "show income fiscal review status")
once('netIncomplete?"Netto noto YTD":"Netto YTD"',
     'fiscalReview?"Netto da verificare":(netIncomplete?"Netto noto YTD":"Netto YTD")',
     "annual net status")
once('monthIncomplete?"Mese netto noto":"Mese netto"',
     'fiscalReview?"Mese netto da verificare":(monthIncomplete?"Mese netto noto":"Mese netto")',
     "monthly net status")
once('kpiValueColor("Tasse YTD",',
     'kpiValueColor("Tasse attribuite YTD",',
     "tax attribution label")
assert s.count('kpiValueColor("Tasse mese",')==2, "month tax KPI anchors changed"
s=s.replace('kpiValueColor("Tasse mese",','kpiValueColor("Tasse attribuite mese",')
start=s.index("    void showIncome(){")
end=s.index("    void showIncomeMonth(",start)
segment=s[start:end]
old='content.addView(summary);\n\n        LinkedHashMap<String,Double> groups='
new='content.addView(summary);\n        showFiscalAuditV207(broker);\n\n        LinkedHashMap<String,Double> groups='
assert segment.count(old)==1, "income summary anchor changed"
s=s[:start]+segment.replace(old,new)+s[end:]
once("    void addFinancialHistorySection(){",
     "    void addFinancialHistorySection(){\n        showFiscalAuditV207(brokerFilter());",
     "add fiscal disclosure to financial history")
p.write_text(s,encoding="utf-8")
print("V207: fiscal review flags and tax category breakdown added; no net figures adjusted without proof.")
