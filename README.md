# RAG

מערכת שאלות ותשובות על מסמכים.

## התקנה (Windows, cmd)

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## הרצה

מעתיקים את חומרי הפרויקט לתיקייה `data` ומריצים:

```
python -m rag.ingest
```

התוצאה נשמרת ב-`output/chunks.json`. קובצי `data` אינם עולים ל-GitHub, ולכן כל אחת מעתיקה אותם אליה.

## בדיקות

```
python -m pytest
```

## מבנה

- `rag/config.py` – נתיבים וגודל הקטעים
- `rag/loader.py` – חילוץ טקסט מ-PDF, DOCX, TXT, MD
- `rag/chunker.py` – חלוקה לקטעים
- `rag/ingest.py` – הרצת השלב הראשון

## שלבים

- [x] חילוץ טקסט וחלוקה לקטעים
- [ ] יצירת embeddings
- [ ] שמירה במאגר וקטורי
- [ ] שליפת קטעים לפי שאלה
- [ ] יצירת תשובה בעזרת מודל שפה
- [ ] ממשק משתמש
