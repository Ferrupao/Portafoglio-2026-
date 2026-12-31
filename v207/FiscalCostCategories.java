package it.portafoglio2026.v3;

import java.util.Locale;

/** Read-only assessment; never applies a hypothetical tax rate. */
public final class FiscalCostCategories {
  private FiscalCostCategories() {}
  public static final String STAMP="Imposta di bollo";
  public static final String GAINS="Ritenute su plusvalenze";
  public static final String UNASSIGNED="Ritenute non attribuite";
  public static final String OTHER="Altre imposte";

  public static String classify(String type,String notes) {
    String t=type==null?"":type.toUpperCase(Locale.ROOT);
    String n=notes==null?"":notes.toUpperCase(Locale.ROOT);
    if(t.contains("BOLLO")||n.contains("BOLLO"))return STAMP;
    if(t.contains("PLUSVALENZA")||n.contains("PLUSVALENZA")||
       n.contains("PLUSVAL."))return GAINS;
    if(t.contains("RITENUTA")||n.contains("RIT.DIV")||
       n.contains("RIT.PROVENTO"))return UNASSIGNED;
    return OTHER;
  }
}
