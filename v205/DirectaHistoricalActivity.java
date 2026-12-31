package it.portafoglio2026.v3;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.view.View;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Locale;
import java.util.Set;

/** Read-only historical portfolio viewer. Does NOT update holdings, cash or P/L. */
public class DirectaHistoricalActivity extends Activity {
    private static final String STORE = "directa_historical_snapshots";
    private static final int BG = 0xff17191b, PANEL = 0xff252a2d, TEAL = 0xff68d8c8;
    private SharedPreferences prefs;
    private String selectedDate;

    private int dp(int value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }

    private GradientDrawable background(int color, int radius, int stroke) {
        GradientDrawable g = new GradientDrawable();
        g.setColor(color);
        g.setCornerRadius(dp(radius));
        if (stroke != 0) g.setStroke(dp(1), stroke);
        return g;
    }

    private TextView label(String content, int size, int color, boolean bold) {
        TextView t = new TextView(this);
        t.setText(content);
        t.setTextSize(size);
        t.setTextColor(color);
        if (bold) t.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        return t;
    }

    private LinearLayout.LayoutParams margin(int top) {
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(-1, -2);
        p.topMargin = dp(top);
        return p;
    }

    private Button button(String text) {
        Button b = new Button(this);
        b.setText(text);
        b.setAllCaps(false);
        b.setTextSize(15);
        b.setTextColor(0xff123c36);
        b.setBackground(background(TEAL, 11, 0));
        b.setMinHeight(dp(50));
        return b;
    }

    private String euro(double value) {
        return String.format(Locale.ITALY, "%,.2f €", value);
    }

    private void line(LinearLayout parent, String content, int size, int color, boolean bold, int top) {
        parent.addView(label(content, size, color, bold), margin(top));
    }

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        prefs = getSharedPreferences(STORE, MODE_PRIVATE);
        getWindow().setStatusBarColor(BG);
        getWindow().setNavigationBarColor(BG);
        getWindow().getDecorView().setSystemUiVisibility(0);
        render();
    }

    @Override protected void onResume() {
        super.onResume();
        if (prefs != null) render();
    }

    private List<String> snapshotDates() {
        List<String> dates = new ArrayList<>();
        Set<String> keys = prefs.getAll().keySet();
        for (String key : keys) {
            if (key.startsWith("snapshot_") && !key.startsWith("snapshot_meta_")) {
                String date = key.substring("snapshot_".length());
                if (!DirectaSnapshotData.sortKey(date).isEmpty()) dates.add(date);
            }
        }
        Collections.sort(dates, (a, b) ->
            DirectaSnapshotData.sortKey(b).compareTo(DirectaSnapshotData.sortKey(a)));
        return dates;
    }

    private LinearLayout section(LinearLayout root) {
        LinearLayout panel = new LinearLayout(this);
        panel.setOrientation(LinearLayout.VERTICAL);
        panel.setPadding(dp(16), dp(15), dp(16), dp(16));
        panel.setBackground(background(PANEL, 16, 0xff455052));
        root.addView(panel, margin(12));
        return panel;
    }

    private void chooseDate(List<String> dates) {
        new AlertDialog.Builder(this).setTitle("Scegli fotografia storica")
            .setItems(dates.toArray(new String[0]), (dialog, index) -> {
                selectedDate = dates.get(index);
                render();
            }).setNegativeButton("Annulla", null).show();
    }

    private void render() {
        ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(true);
        scroll.setBackgroundColor(BG);
        LinearLayout body = new LinearLayout(this);
        body.setPadding(dp(18), dp(25), dp(18), dp(35));
        body.setOrientation(LinearLayout.VERTICAL);
        scroll.addView(body);

        line(body, "Patrimonio storico Directa", 23, Color.WHITE, true, 4);
        line(body, "Fotografie archiviate. Non sono quotazioni correnti e non modificano il portafoglio attuale.",
            14, 0xffb6c3c4, false, 9);
        List<String> dates = snapshotDates();
        if (dates.isEmpty()) {
            line(body, "Nessuna situazione patrimoniale salvata.", 17, Color.WHITE, true, 20);
            setContentView(scroll);
            return;
        }
        if (selectedDate == null || !dates.contains(selectedDate)) selectedDate = dates.get(0);
        Button select = button("Data fotografia: " + selectedDate + "  ▾");
        body.addView(select, margin(19));
        select.setOnClickListener(v -> chooseDate(dates));

        DirectaSnapshotData.Snapshot snapshot;
        try {
            snapshot = DirectaSnapshotData.read(
                selectedDate,
                prefs.getString("snapshot_" + selectedDate, ""),
                prefs.getString("snapshot_meta_" + selectedDate, ""),
                prefs.getString("last_summary", "")
            );
        } catch (Exception ex) {
            line(body, "Dati storici non leggibili: " + ex.getMessage(), 16, 0xffff9696, true, 20);
            line(body, "Nessun dato attuale è stato modificato.", 14, 0xffb6c3c4, false, 10);
            setContentView(scroll);
            return;
        }
        LinearLayout totals = section(body);
        line(totals, "Situazione al " + snapshot.date + " · STORICO", 16, TEAL, true, 0);
        line(totals, "Patrimonio complessivo", 14, 0xffc7d2d2, false, 14);
        line(totals, snapshot.total == null ? "Non disponibile" : euro(snapshot.total),
            27, Color.WHITE, true, 3);
        line(totals, "Valore titoli: " + euro(snapshot.securities), 16, Color.WHITE, true, 12);
        line(totals, "Liquidità: " + (snapshot.cash == null ? "non disponibile" : euro(snapshot.cash)),
            16, Color.WHITE, false, 8);
        line(totals, "Posizioni: " + snapshot.positions.size(), 15, Color.WHITE, false, 8);
        if (!snapshot.note.isEmpty()) line(totals, snapshot.note, 12, 0xffc9bbbb, false, 12);
        line(body, "Elenco titoli · " + snapshot.positions.size(), 20, Color.WHITE, true, 24);

        int n = 0;
        for (DirectaSnapshotData.Position holding : snapshot.positions) {
            LinearLayout panel = section(body);
            n++;
            line(panel, n + ". " + holding.name, 16, Color.WHITE, true, 0);
            line(panel, "ISIN " + holding.isin, 13, 0xffb4c5c6, false, 6);
            line(panel, "Quantità " + String.format(Locale.ITALY, "%,.4f", holding.quantity)
                + "   ·   Prezzo " + euro(holding.price), 13, 0xffd5e0e0, false, 7);
            line(panel, "Controvalore " + euro(holding.euroValue), 16, TEAL, true, 8);
        }
        line(body, "Valori riferiti esclusivamente alla data della fotografia. Il patrimonio corrente rimane separato.",
            12, 0xffafbdbe, false, 18);
        setContentView(scroll);
    }
}
