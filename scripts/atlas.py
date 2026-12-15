"""Build the standalone atlas and append it to the intact source if available."""
import hashlib
import json
from pathlib import Path

import pymupdf as pdf

chapters = [
    "Škoda Fabia", "Škoda Octavia", "Volvo и Toyota", "Toyota • универсалы",
    "Avensis и Avensis Verso", "Toyota Corolla Verso", "Toyota Verso",
    "Два варианта 1.9 TDI", "Впрыск Common Rail", "Схемы подвесок",
]
labels = """Fabia I Combi • 6Y|Универсал 2003 года. На фото бензиновая версия 1.4 MPi.
Fabia II Combi • 5J|У второго поколения фары заходят выше на крылья.
Octavia I Combi • 1U|Универсал GLXi 2.0, 2000 год. Вид со стороны багажника.
Octavia II Combi • 1Z|Версия Ambiente 2.0 TDI, 2005 год. Вид спереди.
Volvo V40 • первое поколение|Универсал начала 2000-х с узкой решёткой и низкой линией капота.
Toyota Corolla • E110|Универсал 2.0 D 1999 года. Обратите внимание на вертикальные фонари.
Corolla • E120|Универсал девятого поколения. Видны рейлинги и длинная крыша.
Avensis • T22|Универсал CDX 2.0 1998 года. Задние фонари разделены дверью багажника.
Avensis • T25|Универсал второго поколения с вытянутыми фарами.
Avensis Verso|Отдельная модель с высоким кузовом минивэна и коротким капотом.
Corolla Verso • E12|Ранняя европейская версия. Высокие фары заходят на крылья.
Corolla Verso • AR10|Версия TR 2.2 D-4D 2006 года с широким нижним воздухозаборником.
Verso • AR20|Первоначальное оформление передней части кузова.
Verso • AR20 после обновления|Версия Excel 1.6 D-4D 2014 года. Фары соединены узкой полосой решётки.
AFN • Volkswagen Passat B4|Распределительный ТНВД подаёт топливо к форсункам по отдельным трубкам.
ARL • Volkswagen Golf IV|У каждого цилиндра своя насос-форсунка с приводом от распределительного вала.
Форсунка Bosch|Пример с двигателя Deutz объёмом 7,2 л. Применяемость определяют по номеру детали.
Топливная система|Насос создаёт давление в общей рампе. Блок управления задаёт моменты впрыска.
Стойка Макферсон|Стойка соединяет кулак с кузовом. Нижний рычаг связан с кулаком шаровой опорой.
Скручиваемая балка|Поперечина связывает продольные рычаги и скручивается при разном ходе колёс.""".splitlines()

assets = json.loads(Path("sources/atlas.json").read_text())
assert len(assets) == len(labels) == 2 * len(chapters)
out = Path("build")
out.mkdir(exist_ok=True)
doc = pdf.open()
ink, teal = (0.06, 0.16, 0.24), (0, 0.39, 0.40)


def line(y, text, size, bold=False, color=ink, url=None):
    font = "Bold" if bold else "Regular"
    face = "/usr/share/fonts/truetype/dejavu/DejaVuSans" + ("-Bold" if bold else "") + ".ttf"
    width = pdf.Font(fontfile=face).text_length(text, fontsize=size)
    assert width <= 519, text
    page.insert_text((38, y), text, fontsize=size, fontname=font, fontfile=face, color=color)
    if url:
        page.insert_link(dict(kind=pdf.LINK_URI, uri=url,
                              **{"from": pdf.Rect(38, y-size, 38+width, y+3)}))


for n, chapter in enumerate(chapters):
    page = doc.new_page(width=595, height=842)
    line(34, f"ДИЗЕЛЬНЫЕ АВТОМОБИЛИ    /    АТЛАС                                     {n+1:02}   из   10", 10, True, teal)
    line(72, chapter, 26, True)
    for k in range(2):
        i = 2*n+k
        item = assets[i]
        data = Path(item["path"]).read_bytes()
        assert hashlib.sha256(data).hexdigest() == item["sha256"]
        y = 93 + 352*k
        title, note = labels[i].split("|")
        rect = pdf.Rect(38, y, 557, y+246)
        page.draw_rect(rect, color=None, fill=(0.94, 0.96, 0.97))
        page.insert_image(rect, stream=data)
        line(y+269, title, 15, True)
        line(y+288, note, 10.4)
        line(y+308, item["author"]+"   /   "+item["license"], 9, False, teal, item["terms"])
        line(y+324, "Wikimedia Commons   /   "+item["title"], 8.5, False, teal, item["source"])
    line(816, "Фото показывает кузов. Двигатель указан только при наличии данных об этой версии."
         if n < 7 else "Примеры устройства узлов. Комплектацию конкретного автомобиля проверяйте по VIN.", 10, False, teal)

doc.set_toc([[1, t, i+1] for i, t in enumerate(chapters)])
doc.subset_fonts()
doc.save(out/"Atlas.pdf", garbage=4, deflate=True)
source = Path("Diesel_Car_Book.pdf")
if source.exists():
    book = pdf.open(source)
    if len(book) != 46:
        raise ValueError("Ожидается исходная книга из 46 страниц")
    book.insert_pdf(doc)
    target = out/"Diesel_Car_Illustrated.pdf"
    book.save(target)
    with pdf.open(source) as original, pdf.open(target) as result:
        assert len(result) == 56
        for p in original:
            q = result[p.number]
            assert p.get_text() == q.get_text()
            assert p.get_pixmap().digest == q.get_pixmap().digest
