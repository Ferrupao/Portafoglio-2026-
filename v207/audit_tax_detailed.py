from pathlib import Path
src=Path('android-v187/app/src/main/java/it/portafoglio2026/v3')
for name,ranges in {
"MainActivity.java":[(1862,1899),(2745,2800),(2245,2280)],
"DbHelper.java":[(22,52),(320,350),(612,651)],
"MonthlyReportActivity.java":[(62,95)]
}.items():
    lines=(src/name).read_text().splitlines()
    print("\n### "+name)
    for begin,end in ranges:
        print("### LINES "+str(begin)+"-"+str(end))
        for i in range(begin-1,min(len(lines),end)):
            print(str(i+1)+": "+lines[i])
