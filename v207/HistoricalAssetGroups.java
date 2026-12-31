package it.portafoglio2026.v3;

import java.util.LinkedHashMap;
import java.util.Locale;
import java.util.Map;

/**
 * Display-only categorisation inferred from a historical security label.
 * No tax calculation or live position mutation is performed.
 * Unknown instruments deliberately remain "Da verificare".
 */
public final class HistoricalAssetGroups {
    private HistoricalAssetGroups() {}
    public static final String STOCKS = "Azioni";
    public static final String ETFS = "ETF";
    public static final String ETPS = "ETP / ETC";
    public static final String CERTS = "Certificati";
    public static final String UNKNOWN = "Da verificare";
    public static final String CASH = "Liquidità";

    public static String classify(String name, String isin) {
        String n = name == null ? "" : name.trim().toUpperCase(Locale.ROOT);
        if(n.startsWith("LQ EXP ") || n.startsWith("LQ CR LINK ")
           || n.startsWith("CIT EXP ") || n.startsWith("MRX EXP ")
           || n.startsWith("VON EXP ")) return CERTS;
        if(n.startsWith("INCOMESHARES ") || n.contains("PHYSICAL GOLD ETC")) return ETPS;
        String[] shares = {"BANCO BPM","ENEL","INTESA SANPAOLO","LEONARDO",
          "NEXI","POSTE ITALIANE","JOBY AVIATION","LUCID GROUP","SPACE EXPLORATION TECHNOLOGIES"};
        for(String s:shares)if(n.equals(s)||n.startsWith(s+" "))return STOCKS;
        String[] funds = {"ISHARES ","VANECK ","AMUNDI ","SPDR ","INVESCO ",
          "VANGUARD ","WISDOMTREE ","FIDELITY ","DRONE UCITS ",
          "REX TECH INNOVATION","FUTURE OF DEFENCE "};
        for(String s:funds)if(n.startsWith(s))return ETFS;
        if(n.contains(" UCITS ETF") || n.contains(" UCITS ET"))return ETFS;
        return UNKNOWN;
    }
    public static Map<String,Double> values(DirectaSnapshotData.Snapshot snapshot) {
        Map<String,Double> map = new LinkedHashMap<>();
        for(String name:new String[]{CERTS,ETFS,ETPS,STOCKS,UNKNOWN,CASH})map.put(name,0.0);
        for(DirectaSnapshotData.Position holding:snapshot.positions) {
            String type=classify(holding.name,holding.isin);
            map.put(type,map.get(type)+holding.euroValue);
        }
        if(snapshot.cash!=null)map.put(CASH,snapshot.cash);
        return map;
    }
}
