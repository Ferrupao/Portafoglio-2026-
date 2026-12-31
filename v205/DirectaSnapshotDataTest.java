package it.portafoglio2026.v3;

public final class DirectaSnapshotDataTest {
    private static void check(boolean ok, String message) {
        if (!ok) throw new AssertionError(message);
    }

    private static String sample() {
        StringBuilder b = new StringBuilder();
        for (int i = 0; i < 47; i++) {
            // Distinct valid test ISIN, synthetic figures: no user account information.
            b.append(String.format("IT%010d|Titolo %d|2.0|10.0|20.0\n", i, i));
        }
        return b.toString();
    }

    public static void main(String[] args) {
        check("20260930".equals(DirectaSnapshotData.sortKey("30/09/2026")), "date key");
        DirectaSnapshotData.Snapshot old = DirectaSnapshotData.read(
            "30/09/2026", sample(), null, "30/09/2026 · 47 posizioni · € 1.036,57");
        check(old.positions.size() == 47, "legacy holdings count");
        check(Math.abs(old.securities - 940.0) < .001, "legacy securities");
        check(Math.abs(old.cash - 96.57) < .001, "legacy cash recovered");
        check(Math.abs(old.total - 1036.57) < .001, "legacy total recovered");
        check(old.note.contains("V204"), "legacy mode visibly indicated");
        DirectaSnapshotData.Snapshot recent = DirectaSnapshotData.read(
            "31/12/2026", sample(), "96.57|940.0", "30/09/2026 · 47 posizioni · € 1.036,57");
        check(recent.positions.size() == 47, "new holdings count");
        check(Math.abs(recent.total - 1036.57) < .001, "new total");
        boolean failed = false;
        try {
            DirectaSnapshotData.read("31/12/2026", sample(), "96.57|941.0", "");
        } catch (IllegalArgumentException ex) { failed = true; }
        check(failed, "reject inaccurate securities total");
        failed = false;
        try {
            String dup = "IT0000000000|A|1|1|1\nIT0000000000|B|1|1|1\n";
            DirectaSnapshotData.read("31/12/2026", dup, "", "");
        } catch (IllegalArgumentException ex) { failed = true; }
        check(failed, "reject duplicated ISIN");
        DirectaSnapshotData.Snapshot unknown = DirectaSnapshotData.read(
            "30/09/2026", sample(), "", "");
        check(unknown.cash == null && unknown.total == null, "do not invent missing historic cash");
        System.out.println("V205 historical tests passed");
    }
}
