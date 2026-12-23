# Power BI dashboard

## A. Use the ready dashboard
1. Install **Power BI Desktop** (free, from the Microsoft Store).
2. Double-click `Ikea_Dashboard.pbix`. It opens with data already inside.
3. In Desktop, hold **Ctrl** while clicking buttons.

## B. Connect it to the data you generated
1. Run `run.bat` first.
2. **Home > Transform data (small arrow) > Data source settings**.
3. **Change Source > Browse**, pick `output\EcommerceDashboardData.xlsx`, **OK**, **Close**.
4. **Home > Refresh** (click **Apply changes** first if a yellow bar appears).
5. **File > Save**.

## C. Rebuild it from scratch (only if asked to)
1. **File > Options > Data Load**: keep **Auto date/time** on.
2. **Get data > Excel workbook**, pick the generated file, tick **Sheet1**, **Load**.
3. In Table view check types: InvoiceDate = Date/time, InvoiceMonth = Date, IsChurned = True/False.
4. Create everything in `measures.dax`.
5. Add 3 pages: **Home**, **Business Overview**, **RFM Analysis**.
6. **Home:** title plus two buttons, each with Action = Page navigation.
7. **Both data pages:** six slicers (InvoiceDate Month, Quarter, Year; Country; Segment; IsChurned),
   a Back button and a "Clear all slicers" button (Insert > Buttons).

| Page | Visual | Fields |
|---|---|---|
| Business Overview | 4 cards | Total Customer, Total Revenue, Churned %, Avg Customer Value |
| Business Overview | Button slicer | View Toggle[View] |
| Business Overview | Column chart and pie chart | Segment, Dynamic Metric |
| Business Overview | 3 area/line charts | InvoiceDate Month / Quarter / Year, Dynamic Metric |
| RFM Analysis | Table | Segment, Total Customer, Total Revenue, Average of R_Score, F_Score, M_Score |
| RFM Analysis | Button slicer | Dimension Toggle |
| RFM Analysis | Column chart | Dimension Toggle, Avg Customer Value |
| RFM Analysis | 3 area/line charts | InvoiceDate Month / Quarter / Year, Churned % |

Colours: blue `#0058A3`, yellow `#FFDA1A`.
