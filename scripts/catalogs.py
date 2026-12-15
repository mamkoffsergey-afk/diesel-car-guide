"""Linked parts references in the book and companion atlas."""
import json
from pathlib import Path
import pymupdf as pdf


def append_catalogs(doc, toc, back):
    refs = json.loads(Path("sources/catalogs.json").read_text())
    for i, title in enumerate(["Подвески и впрыск Škoda", "Выпуск, рычаги и стойки"]):
        page = doc.new_page(width=595, height=842)
        toc.append([1, title, len(doc)])

        def block(y, text, size, height, bold=False, link=None):
            font = "DejaVuSans" + ("-Bold" if bold else "")
            box = pdf.Rect(42, y, 553, y+height)
            spare = page.insert_textbox(box, text, fontsize=size, fontname=font,
                fontfile="/usr/share/fonts/truetype/dejavu/"+font+".ttf",
                color=(0,.37,.38) if link or size==10 else (.05,.14,.21))
            assert spare >= 0, text
            if link:
                page.insert_link(dict(kind=pdf.LINK_URI, uri=link, **{"from":box}))

        block(28, "УКАЗАТЕЛЬ СХЕМ    /    "+str(i+1)+" ИЗ 2", 10, 20, True)
        block(55, title, 23, 38, True)
        block(101, "Нажмите на название узла, чтобы открыть внешний каталог. Номера позиций относятся только к выбранной схеме. Перед заказом сверяйте артикул по VIN.", 11, 55)
        for k, item in enumerate(refs[i*4:i*4+4]):
            y = 163+155*k
            page.draw_line((42,y),(553,y),color=(.65,.8,.8))
            block(y+14,item["title"],13,29,True,item["url"])
            block(y+47,item["note"],12,104)
        block(798, "К СОДЕРЖАНИЮ      /      " + str(len(doc)) if back else "АТЛАС      /      "+str(len(doc)),10,22,True)
        if back:
            page.insert_link(dict(kind=pdf.LINK_GOTO,page=1,to=pdf.Point(0,0),
                                  **{"from":pdf.Rect(40,790,220,820)}))


def verify_catalogs(path):
    refs = json.loads(Path("sources/catalogs.json").read_text())
    with pdf.open(path) as doc:
        for i in range(8):
            links = doc[-2+i//4].get_links()
            assert links[i%4]["uri"] == refs[i]["url"]
