
from __future__ import annotations

from io import BytesIO

import pandas as pd
import streamlit as st

from processor import create_excel_report, process_excel


st.set_page_config(page_title="SPN-MPN Mapping Analyzer", page_icon="📦", layout="wide")


def _row_style(row: pd.Series):
    if row.get("exact_duplicate", False):
        color = "#EA9999"
    elif row.get("duplicate_mpn", False):
        color = "#F4CCCC"
    elif row.get("multi_mpn_spn", False):
        color = "#FFF2CC"
    else:
        color = ""
    return [f"background-color: {color}" if color else "" for _ in row]


def render_summary(summary: dict):
    st.subheader("📋 Summary（摘要）")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("總 SPN-MPN 記錄", f'{summary["total_records"]:,}')
    c2.metric("唯一 SPN 數", f'{summary["unique_spns"]:,}')
    c3.metric("唯一 MPN 數", f'{summary["unique_mpns"]:,}')
    c4.metric("一個 SPN 對應多個 MPN", f'{summary["spns_with_multiple_mpns"]:,}')

    c5, c6, c7, c8 = st.columns(4)
    c5.metric("重複 MPN 數", f'{summary["duplicate_mpns"]:,}')
    c6.metric("受重複 MPN 影響筆數", f'{summary["rows_affected_by_duplicate_mpn"]:,}')
    c7.metric("完全重複列", f'{summary["exact_duplicate_rows"]:,}')
    c8.metric("忽略不完整列", f'{summary["ignored_incomplete_rows"]:,}')

    st.markdown(
        """
        **顏色說明**
        - 🟡 黃色：Multi-MPN SPN（一個 SPN 對應多個 MPN，通常是 approved vendor list）
        - 🔴 淡紅：Duplicate MPN（同一 MPN 被多個不同 SPN 使用）
        - 🔴 深紅：Exact Duplicate（SPN + MPN 完全相同且重複出現）
        """
    )


def main():
    st.title("📦 SPN / MPN Mapping Analyzer")
    st.caption("上傳系統 CPN / MPN Excel，系統會自動整理成 Summary、SPN-MPN Mapping、Duplicate MPNs 三個頁面。")

    uploaded_file = st.file_uploader(
        "請上傳 Excel 檔（需包含 Material NO / MFR. Name / MFR. P/N）",
        type=["xlsx", "xlsm", "xls"],
    )

    if not uploaded_file:
        st.info("請先上傳檔案。")
        return

    try:
        result = process_excel(uploaded_file)
    except Exception as exc:
        st.error(f"處理失敗：{exc}")
        return

    report_bytes = create_excel_report(result)
    base_name = uploaded_file.name.rsplit(".", 1)[0]

    st.download_button(
        "⬇️ 下載整理後 Excel",
        data=report_bytes,
        file_name=f"{base_name}_organized.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

    tab1, tab2, tab3 = st.tabs(["📋 Summary", "📊 SPN-MPN Mapping", "⚠️ Duplicate MPNs"])

    with tab1:
        render_summary(result.summary)

    with tab2:
        st.subheader("📊 SPN-MPN Mapping（主要對應表）")

        filter_col1, filter_col2 = st.columns([2, 1])
        keyword = filter_col1.text_input("搜尋 SPN / MPN / Manufacturer", "")
        show_only_flagged = filter_col2.checkbox("只顯示有標記資料", value=False)

        display_df = result.mapping_df.copy()
        if keyword:
            mask = (
                display_df["SPN"].str.contains(keyword, case=False, na=False)
                | display_df["MPN"].str.contains(keyword, case=False, na=False)
                | display_df["Manufacturer"].str.contains(keyword, case=False, na=False)
            )
            display_df = display_df[mask]

        if show_only_flagged:
            display_df = display_df[
                display_df["exact_duplicate"] | display_df["duplicate_mpn"] | display_df["multi_mpn_spn"]
            ]

        styled = (
            display_df.style
            .apply(_row_style, axis=1)
            .format(na_rep="")
        )

        st.dataframe(
            styled,
            use_container_width=True,
            hide_index=True,
            column_config={
                "SPN": st.column_config.TextColumn("SPN"),
                "Manufacturer": st.column_config.TextColumn("Manufacturer"),
                "MPN": st.column_config.TextColumn("MPN"),
                "Remarks": st.column_config.TextColumn("Remarks", width="large"),
                "exact_duplicate": None,
                "duplicate_mpn": None,
                "multi_mpn_spn": None,
            },
        )

        csv_bytes = display_df[["SPN", "Manufacturer", "MPN", "Remarks"]].to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "⬇️ 下載目前篩選結果 CSV",
            data=csv_bytes,
            file_name=f"{base_name}_mapping_filtered.csv",
            mime="text/csv",
        )

    with tab3:
        st.subheader("⚠️ Duplicate MPNs（重複清單）")
        st.caption("列出所有同一 MPN 對應多個 SPN 的情況，方便逐一確認是否需要合併或修正。")

        st.dataframe(result.duplicate_df, use_container_width=True, hide_index=True)

        dup_csv = result.duplicate_df.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "⬇️ 下載 Duplicate MPNs CSV",
            data=dup_csv,
            file_name=f"{base_name}_duplicate_mpns.csv",
            mime="text/csv",
        )


if __name__ == "__main__":
    main()
