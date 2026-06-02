# 🏭 BUPRG Proposal Dashboard – Tata Steel

A full-featured **Streamlit dashboard** for analysing the Tata Steel BUPRG FY27
Capital Expenditure Mastersheet, with **Groq AI** powered Q&A.

---

## 📁 Project Structure

```
tata_buprg_dashboard/
├── app.py                          ← Main Streamlit app
├── requirements.txt                ← Python dependencies
├── 2303_CEP_FY27-Mastersheet.xlsx  ← Source data (keep in same folder)
├── BUPRG_Metadata_list.xlsx        ← Metadata reference
└── README.md
```

---

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the app
```bash
streamlit run app.py
```

### 3. Open in browser
```
http://localhost:8501
```

---

## 🔑 Groq AI Setup (Free)

1. Go to **[console.groq.com](https://console.groq.com)**
2. Sign up for a free account
3. Create an API key under **API Keys**
4. Paste the key (`gsk_...`) in the sidebar of the dashboard

The AI Analyst uses **llama3-70b-8192** — Groq's fastest free model.

---

## 📊 Dashboard Pages

| Tab | Contents |
|-----|----------|
| **Executive Summary** | KPI cards, status donut, capex by BUPRG unit, FY-wise phasing, treemap |
| **Location Analysis** | Capex & proposal count by location, FY-wise phasing grouped bar, summary table |
| **Category Breakdown** | Investment category pie, count bar, status heatmap, execution agency chart |
| **Proposal Explorer** | Search, filter by capex range, sort, download CSV |
| **AI Analyst** | Groq-powered natural language Q&A over the dashboard data |

---

## 🎛️ Sidebar Filters

All charts respond to these filters in real time:
- Budget Year (CEP)
- BUPRG Unit
- Status
- Priority
- Business Location
- Investment Category

---

## 💡 Sample AI Questions

- *"Which BUPRG unit has the highest pending capex?"*
- *"Summarize top 5 Growth category proposals"*
- *"What is the FY28 capex risk if awaited proposals are delayed?"*
- *"List all Safety proposals above ₹10 Cr"*
- *"What % of total capex is still awaiting approval?"*

---

## 🛠 Tech Stack

| Layer | Tool |
|-------|------|
| UI Framework | Streamlit |
| Charts | Plotly Express |
| Data | Pandas + OpenPyXL |
| AI | Groq API (llama3-70b) |
| Language | Python 3.9+ |

