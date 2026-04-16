# SPN-MPN Streamlit App

這是一個可直接放到 GitHub 並部署到 Streamlit 的小工具，用來把系統匯出的 CPN / MPN Excel 自動整理成：

- `Summary`
- `SPN-MPN Mapping`
- `Duplicate MPNs`

## 功能

### 1) Summary
顯示：
- 總 SPN-MPN 記錄數
- 唯一 SPN 數
- 唯一 MPN 數
- 一個 SPN 對應多個 MPN 的數量
- 重複 MPN 數（同一 MPN 對應多個 SPN）
- 受重複 MPN 影響的筆數
- 完全重複列數（SPN + MPN 完全相同）
- 被忽略的不完整列數

### 2) SPN-MPN Mapping
主對應表，並用顏色標示：
- 黃色：`Multi-MPN SPN`
- 淡紅：`Duplicate MPN`
- 深紅：`Exact Duplicate`

### 3) Duplicate MPNs
列出每個重複 MPN 底下對應的 SPN / Manufacturer，方便逐筆確認。

---

## 來源檔要求

Excel 中需包含以下欄位（可不在第 1 列，程式會自動找 header）：

- `Material NO` → SPN
- `MFR. Name` → Manufacturer
- `MFR. P/N` → MPN

---

## 本機執行

```bash
pip install -r requirements.txt
streamlit run app.py
```

---

## 部署到 Streamlit Cloud

1. 把整個專案上傳到 GitHub repository
2. 到 Streamlit Cloud 建立新 app
3. Repository 指向這個 repo
4. Main file path 設定為 `app.py`
5. Deploy

---

## 專案結構

```text
spn_mpn_streamlit_app/
├─ app.py
├─ processor.py
├─ requirements.txt
└─ .streamlit/
   └─ config.toml
```

---

## 備註

- 程式會忽略 `SPN` 或 `MPN` 為空白的列
- `Duplicate MPNs` 以「同一 MPN 對應多個不同 SPN」為判定標準
- `Exact Duplicate` 以「同一 SPN + 同一 MPN 重複出現」為判定標準
