package it.portafoglio2026.v3;

import java.util.Map;

public final class HistoricalAssetGroupsTest {
  private static void ok(boolean b,String message){if(!b)throw new AssertionError(message);}
  public static void main(String[] args) {
    String data = "IT0000000000|BANCO BPM|200.0|15.92|3184.00\n"
      +"IE0000000000|iShares World ETF|10|10|100\n"
      +"XS0000000000|INCOMESHARES AMD OPTIONS ETP|1|50|50\n"
      +"DE0000000000|VON EXP BPM/ISP|2|100|200\n"
      +"US0000000000|UNRECOGNISED PRODUCT|1|10|10\n";
    DirectaSnapshotData.Snapshot snapshot=DirectaSnapshotData.read(
      "30/09/2026",data,"96.57|3544", "");
    Map<String,Double> groups=HistoricalAssetGroups.values(snapshot);
    ok(Math.abs(groups.get(HistoricalAssetGroups.STOCKS)-3184)<.001,"stocks");
    ok(Math.abs(groups.get(HistoricalAssetGroups.ETFS)-100)<.001,"ETF");
    ok(Math.abs(groups.get(HistoricalAssetGroups.ETPS)-50)<.001,"ETP");
    ok(Math.abs(groups.get(HistoricalAssetGroups.CERTS)-200)<.001,"certificates");
    ok(Math.abs(groups.get(HistoricalAssetGroups.UNKNOWN)-10)<.001,"unknown not guessed");
    ok(Math.abs(groups.get(HistoricalAssetGroups.CASH)-96.57)<.001,"cash");
    double total=0;for(double v:groups.values())total+=v;
    ok(Math.abs(total-snapshot.total)<.01,"categorized totals reconcile to original");
    System.out.println("V207 historical composition tests passed");
  }
}
