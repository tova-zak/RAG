# RAG – קרן עולם התורה

מערכת שאלות ותשובות לעובדי המשרד של קרן עולם התורה. המערכת תענה מתוך מסמכי הקרן: תרומות, קבלות, מלגות ויצירת קשר.

## התקנה (Windows, cmd)

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## הרצה

מעתיקים את מסמכי הקרן לתיקייה `data/docs` ומריצים:

```
python -m rag.ingest
```

התוצאה נשמרת ב-`output/chunks.json`, ועותק נוח לקריאה ב-`output/chunks.md`. קובצי `data/docs` אינם עולים ל-GitHub, ולכן כל אחת מעתיקה אותם אליה.

## בדיקות

```
python -m pytest
```

## מבנה

- `rag/` – קוד המערכת
  - `config.py` – נתיבים
  - `loader.py` – חילוץ טקסט מ-PDF, DOCX, TXT, MD
  - `chunker.py` – חלוקה לקטעים לפי כותרות
  - `ingest.py` – הרצת השלב הראשון
- `tests/` – בדיקות אוטומטיות
- `planning/` – החלטות תכנון ושאלות בדיקה
- `data/docs/` – מסמכי הקרן (לא עולה ל-GitHub)
- `course-materials/` – חומרי הקורס (לא עולה ל-GitHub)
- `output/` – תוצרים שהקוד יוצר (לא עולה ל-GitHub)

## שלבים

- [x] חילוץ טקסט
- [x] חלוקה לקטעים לפי כותרות
- [ ] יצירת embeddings
- [ ] שמירה במאגר וקטורי
- [ ] שליפת קטעים לפי שאלה
- [ ] יצירת תשובה בעזרת מודל שפה
- [ ] ממשק משתמש
