# Дизель с пробегом

[Скачать книгу](edition/Diesel_Car_Illustrated.pdf) · [Отчёт](edition/Report.md) · [Источники иллюстраций](sources/atlas.json)

Самостоятельное русскоязычное руководство для покупателей подержанных универсалов и минивэнов Škoda, Volvo и Toyota. Текст находится в sources/guide.txt. Цифра в начале главы соответствует номеру иллюстрации, ноль обозначает главу без рисунка.

Для сборки в Ubuntu нужны Python 3.12 и fonts-dejavu-core. Выполните в корне проекта

```sh
python -m pip install PyMuPDF==1.26.6 fonttools==4.60.1
python scripts/atlas.py
python scripts/book.py
```

GitHub Actions собирает оба PDF в build и публикует артефакт illustrated-pdf при отправке изменений в illustrated-edition. В edition хранится снимок выпуска. После редактирования обновите его из build.
