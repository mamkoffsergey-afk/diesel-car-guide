"""Append the same photographic and patent plates to both publications."""
from catalogs import append_catalogs
import hashlib
import json
from pathlib import Path
import pymupdf as pdf

PLATES = [
    (0, "Передняя подвеска", "Fiat Panda • 2003",
     "В центре виден гофрированный чехол наружного шарнира привода. Выше находится стойка, снизу к кулаку подходит рычаг. Проследите, где проходит тормозной шланг и как он закреплён.",
     "Škoda Fabia I  /  Передняя стойка в сборе"),
    (4, "Подвеска Макферсона", "1953  /  Общая компоновка",
     "На листе видны оси и положение колёс относительно кузова. Сопоставьте левую и правую стороны. На следующем листе тот же автор показывает внутреннее устройство стойки.", ""),
    (5, "Стойка в разрезе", "1953  /  Продольный и поперечные разрезы",
     "Слева найдите витки пружины, верхнюю опору и центральный шток. Справа показаны сечения узла. Это историческое исполнение. Размеры и крепления современных стоек отличаются.", ""),
    (1, "Задняя балка", "Volkswagen Golf III Variant 1.6 Joker",
     "Вид снизу. Между колёсами проходит широкая поперечина. Выше неё видна более тонкая изогнутая труба выпуска. Сравните места присоединения поперечины к рычагам с чертежом на следующей странице.",
     "Škoda Fabia I  /  Задняя ось с дисковыми тормозами"),
    (6, "Балка и опоры пружин", "1995  /  A. O. Smith Corporation",
     "На рисунке 1 показана ось целиком, на рисунке 3 — узел у колеса. Найдите чашку пружины и крепление амортизатора. Это самостоятельная патентная конструкция, её детали могут отличаться от узлов Golf.", ""),
    (2, "Насос-форсунка Bosch", "Scania R164  /  V8, 15,6 л",
     "Под крышкой головки видны коромысла и проводка. Красный провод подходит к электрическому разъёму. Механический привод создаёт давление, а электрический сигнал задаёт работу клапана. На фото грузовой дизель.",
     "Škoda Octavia II  /  Насос-форсунки 2.0 TDI PD, 125 кВт"),
    (7, "Плунжерный насос", "1985  /  Ford Motor Company",
     "Штриховка показывает материал деталей в разрезе. На верхнем рисунке сопоставьте положения плунжеров и каналы в корпусе. Это отдельное изобретение Ford. Для обслуживания насоса Bosch требуется документация по его номеру.", ""),
    (3, "Сажевый фильтр", "Nissan M9R  /  Демонстрационный разрез",
     "Часть оболочки удалена, чтобы показать блок фильтра. Газы проходят через пористые стенки каналов, частицы остаются внутри. Перепад давления зависит и от количества отложений, и от расхода газов.",
     "Škoda Octavia II  /  Выпуск с DPF, 1.9 TDI PD, 77 кВт"),
]


def append_plates(doc, toc, back=False):
    records = json.loads(Path("sources/plates.json").read_text())
    for idx, title, caption, body, manual in PLATES:
        record = records[idx]
        data = Path(record["path"]).read_bytes()
        assert hashlib.sha256(data).hexdigest() == record["sha256"]
        page = doc.new_page(width=595, height=842)
        toc.append([1, title, len(doc)])
        def label(y, text, size, bold=False, url=None, height=28):
            font = "DejaVuSans" + ("-Bold" if bold else "")
            box = pdf.Rect(42, y, 405 if y == 791 else 553, y+height)
            spare = page.insert_textbox(box, text, fontsize=size, fontname=font,
                fontfile="/usr/share/fonts/truetype/dejavu/"+font+".ttf",
                color=(0,.37,.38) if url or size==10 else (.05,.14,.21))
            assert spare >= 0, (title, text, spare)
            if url:
                page.insert_link({"kind":pdf.LINK_URI,"from":box,"uri":url})
        label(27, "ТЕХНИЧЕСКОЕ ПРИЛОЖЕНИЕ     /     "+("ФОТОГРАФИЯ" if manual else "ПАТЕНТНЫЙ ЧЕРТЁЖ"),10,True)
        label(49,title,23,True,height=39)
        label(87,caption,12)
        page.insert_image((42,117,553,574),stream=data)
        label(586,record["author"]+"   /   "+record["license"],10,True,record["terms"])
        label(615,body,12,height=102)
        if manual:
            label(719,"Для сравнения   •   схема в Workshop Manuals",10,True)
            label(748,manual,12,True,record["manual"])
        else:
            label(735,"Патентный лист иллюстрирует принцип конструкции.",11)
        label(791,("Источник   /   Wikimedia Commons" if manual else "Оригинал   /   "+record["title"])+"     •     стр. "+str(len(doc)),11,True,record["source"])
        if back:
            page.insert_text((415,802),"К СОДЕРЖАНИЮ",fontname="DejaVuSans-Bold",fontsize=10,color=(0,.37,.38))
            page.insert_link({"kind":pdf.LINK_GOTO,"from":pdf.Rect(408,785,552,815),"page":1,"to":pdf.Point(0,0)})
    append_catalogs(doc, toc, back)
    doc.set_toc(toc)
