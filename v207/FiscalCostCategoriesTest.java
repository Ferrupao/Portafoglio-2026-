package it.portafoglio2026.v3;

public final class FiscalCostCategoriesTest {
  private static void is(String actual,String expected) {
    if(!expected.equals(actual))throw new AssertionError("Expected "+expected+" got "+actual);
  }
  public static void main(String[] args) {
    is(FiscalCostCategories.classify("Imposta di bollo","Bollo titoli"),FiscalCostCategories.STAMP);
    is(FiscalCostCategories.classify("Ritenuta","Directa rif. 999 • Ritenuta Su Plusvalenza"),
      FiscalCostCategories.GAINS);
    is(FiscalCostCategories.classify("Ritenuta","Directa rif. 111 • Rit.div. ISHARES"),
      FiscalCostCategories.UNASSIGNED);
    is(FiscalCostCategories.classify("Ritenuta","Directa rif. 333 • Rit.provento"),
      FiscalCostCategories.UNASSIGNED);
    is(FiscalCostCategories.classify("Tobin Tax",""),FiscalCostCategories.OTHER);
    is(FiscalCostCategories.classify("Ritenuta su plusvalenza 26%",""),FiscalCostCategories.GAINS);
    System.out.println("V207 fiscal classification tests passed");
  }
}
