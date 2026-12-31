package it.portafoglio2026.v3;

import java.util.*;
import java.util.regex.*;

/** Directa historical holdings snapshot: never represents a live balance. */
public final class DirectaPatrimonioParser {
  private DirectaPatrimonioParser() {}
  public static final class Position {
    public final String name, isin;
    public final double quantity, price, euroValue;
    Position(String name,String isin,double quantity,double price,double euroValue) {
      this.name=name;this.isin=isin;this.quantity=quantity;this.price=price;this.euroValue=euroValue;
    }
  }
  public static final class Snapshot {
    public final String date;
    public final double cash, securities;
    public final List<Position> positions;
    Snapshot(String date,double cash,double securities,List<Position> positions) {
      this.date=date;this.cash=cash;this.securities=securities;
      this.positions=Collections.unmodifiableList(positions);
    }
    public double total(){return cash+securities;}
  }
  private static final Pattern DATE=Pattern.compile("Situazione\\s+Patrimoniale\\s+alla\\s+data\\s+Valuta\\s+(\\d{2}/\\d{2}/\\d{4})",Pattern.CASE_INSENSITIVE);
  private static final Pattern ITEM=Pattern.compile("^(.+?)\\s*\\(([A-Z]{2}[A-Z0-9]{10})\\)\\s+([0-9.,]+)\\s+([0-9.,]+)\\s+([0-9.,]+)\\s*$");
  private static final Pattern CASH=Pattern.compile("TOTALE\\s+LIQUIDITA'\\s*:\\s*([0-9.,]+)",Pattern.CASE_INSENSITIVE);
  private static final Pattern TOTAL=Pattern.compile("TOTALE\\s+TITOLI\\s+EURO\\s*_+\\s*([0-9.,]+)",Pattern.CASE_INSENSITIVE|Pattern.DOTALL);
  private static double number(String value) {
    return Double.parseDouble(value.replace(".","").replace(",","."));
  }
  public static Snapshot parse(String text) {
    if(text==null||text.trim().isEmpty())throw new IllegalArgumentException("Documento vuoto");
    Matcher d=DATE.matcher(text),c=CASH.matcher(text),t=TOTAL.matcher(text);
    if(!d.find())throw new IllegalArgumentException("Data patrimoniale assente");
    if(!c.find())throw new IllegalArgumentException("Liquidita assente");
    if(!t.find())throw new IllegalArgumentException("Totale titoli assente");
    LinkedHashMap<String,Position> positions=new LinkedHashMap<>();
    for(String line:text.split("\\R")){
      Matcher m=ITEM.matcher(line.trim());
      if(!m.matches())continue;
      Position p=new Position(m.group(1).trim(),m.group(2),number(m.group(3)),number(m.group(4)),number(m.group(5)));
      if(positions.putIfAbsent(p.isin,p)!=null)throw new IllegalArgumentException("ISIN duplicato: "+p.isin);
    }
    if(positions.isEmpty())throw new IllegalArgumentException("Nessuna posizione rilevata");
    double total=0;
    for(Position p:positions.values())total+=p.euroValue;
    double securities=number(t.group(1));
    if(Math.abs(total-securities)>Math.max(0.05,positions.size()*0.02))
      throw new IllegalArgumentException("Somma posizioni non coincide con totale titoli: "+total+" / "+securities);
    return new Snapshot(d.group(1),number(c.group(1)),securities,new ArrayList<>(positions.values()));
  }
}
