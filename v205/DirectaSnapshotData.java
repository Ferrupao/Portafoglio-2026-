package it.portafoglio2026.v3;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;

/** Reader for V204's already saved historical positions. It never writes portfolio balances. */
public final class DirectaSnapshotData {
    private DirectaSnapshotData() {}

    public static final class Position {
        public final String isin, name;
        public final double quantity, price, euroValue;
        Position(String isin, String name, double quantity, double price, double euroValue) {
            this.isin = isin; this.name = name;
            this.quantity = quantity; this.price = price; this.euroValue = euroValue;
        }
    }

    public static final class Snapshot {
        public final String date;
        public final List<Position> positions;
        public final double securities;
        public final Double cash;
        public final Double total;
        public final String note;
        Snapshot(String date, List<Position> positions, double securities, Double cash, Double total, String note) {
            this.date = date;
            this.positions = Collections.unmodifiableList(positions);
            this.securities = securities;
            this.cash = cash;
            this.total = total;
            this.note = note;
        }
    }

    public static String sortKey(String date) {
        if (date == null || !date.matches("\\d{2}/\\d{2}/\\d{4}")) return "";
        return date.substring(6, 10) + date.substring(3, 5) + date.substring(0, 2);
    }

    private static double parseNumber(String s) {
        double n = Double.parseDouble(s);
        if (!Double.isFinite(n)) throw new IllegalArgumentException("Valore non valido");
        return n;
    }

    private static Double parseItalian(String raw) {
        if (raw == null) return null;
        String s = raw.trim().replace("€", "").replace(" ", "");
        if (s.isEmpty()) return null;
        try {
            if (s.indexOf(',') >= 0) s = s.replace(".", "").replace(',', '.');
            double value = Double.parseDouble(s);
            return Double.isFinite(value) ? value : null;
        } catch (NumberFormatException ignored) {
            return null;
        }
    }

    /** meta is stored as cash|securities by V205 and later. V204 has no meta. */
    public static Snapshot read(String date, String saved, String meta, String lastSummary) {
        if (sortKey(date).isEmpty()) throw new IllegalArgumentException("Data fotografia non valida");
        if (saved == null || saved.trim().isEmpty()) throw new IllegalArgumentException("Fotografia senza posizioni");
        List<Position> holdings = new ArrayList<>();
        Set<String> seen = new HashSet<>();
        double securities = 0;
        for (String line : saved.split("\\r?\\n")) {
            if (line.trim().isEmpty()) continue;
            String[] parts = line.split("\\|", -1);
            if (parts.length != 5) throw new IllegalArgumentException("Riga posizione incompleta");
            String isin = parts[0].trim();
            if (!isin.matches("[A-Z]{2}[A-Z0-9]{10}")) throw new IllegalArgumentException("ISIN non valido");
            if (!seen.add(isin)) throw new IllegalArgumentException("ISIN duplicato: " + isin);
            double qty = parseNumber(parts[2]), price = parseNumber(parts[3]), value = parseNumber(parts[4]);
            if (qty < 0 || price < 0 || value < 0) throw new IllegalArgumentException("Valore negativo nella posizione " + isin);
            holdings.add(new Position(isin, parts[1], qty, price, value));
            securities += value;
        }
        if (holdings.isEmpty()) throw new IllegalArgumentException("Nessuna posizione nello storico");
        Double cash = null, total = null;
        String note = "Liquidità non disponibile: reimporta il PDF solo se necessario.";
        if (meta != null && !meta.isEmpty()) {
            String[] chunks = meta.split("\\|", -1);
            if (chunks.length != 2) throw new IllegalArgumentException("Metadati non validi");
            cash = parseNumber(chunks[0]);
            double reportedSecurities = parseNumber(chunks[1]);
            if (Math.abs(reportedSecurities - securities) > 0.05) {
                throw new IllegalArgumentException("Le posizioni non coincidono con il totale titoli del PDF");
            }
            total = cash + reportedSecurities;
            note = "";
        } else if (lastSummary != null && lastSummary.startsWith(date + " · ")) {
            // Recover V204's latest summary without falsely presenting it as a live valuation.
            String[] values = lastSummary.split(" · ");
            if (values.length == 3 && values[1].trim().equals(holdings.size() + " posizioni")) {
                Double oldTotal = parseItalian(values[2]);
                if (oldTotal != null && oldTotal >= securities - 0.05) {
                    total = oldTotal;
                    cash = oldTotal - securities;
                    if (Math.abs(cash) < 0.005) cash = 0.0;
                    note = "Liquidità ricavata dal totale della fotografia V204.";
                }
            }
        }
        return new Snapshot(date, holdings, securities, cash, total, note);
    }
}
