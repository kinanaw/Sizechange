# 🖨️ Fit to Paper — Streamlit App

אפליקציה להתאמת PDF ותמונות לגדלי נייר — כמו "Print Fit to Paper".

## תכונות
- 📄 PDF (ריבוי עמודים) + תמונות PNG / JPG / WEBP / TIFF
- 📐 גדלי A0–A5 + גדלים מיוחדים + גודל מותאם אישית
- 📏 הזנה ב-מ"מ, ס"מ, או אינץ'
- 🔄 זיהוי כיוון אוטומטי
- ⬇️ הורדת PDF ישירה — ללא צורך בהתקנה

## הפעלה מקומית

```bash
git clone https://github.com/YOUR_USER/fit-to-paper
cd fit-to-paper
pip install -r requirements.txt
streamlit run app.py
```

## פריסה ב-Streamlit Cloud

1. Push ל-GitHub
2. היכנס ל-[share.streamlit.io](https://share.streamlit.io)
3. **New app** ← בחר Repo ← **Deploy**

זהו! האפליקציה תהיה זמינה ב-URL ציבורי תוך דקות.

## דוגמת שימוש

| קובץ מקור | גודל יעד | תוצאה |
|-----------|----------|--------|
| 10 × 50 ס"מ PDF | A0 | מוגדל ל-84.1×118.9 ס"מ תוך שמירת יחס |
| תמונה JPG | 100 × 70 ס"מ | מותאם לנייר פלוטר |
| A4 PDF | אינץ' 30×20 | מוקטן/מוגדל לגודל המדויק |
