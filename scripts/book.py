"""Typeset the Russian buyer's guide, including photo credits and navigation."""
from catalogs import verify_catalogs
from plates import append_plates
import json
from pathlib import Path
import pymupdf as pdf

assets = json.loads(Path("sources/atlas.json").read_text())
sections = []
for row in Path("sources/guide.txt").read_text().splitlines():
    fields = row.split("|")
    if len(fields) == 3:
        num, group, title = fields
        sections.append((int(num), group, title, []))
    else:
        sections[-1][3].append(fields)
assert sorted(n for n, *_ in sections if n) == list(range(1, len(assets)+1))
doc = pdf.open()
ink, sea, pale, white = (.05,.14,.21), (0,.38,.38), (.92,.96,.96), (1,1,1)
fonts = [pdf.Font(fontfile="/usr/share/fonts/truetype/dejavu/DejaVuSans"+s+".ttf")
         for s in ("", "-Bold")]
toc = []
links = []


def write(x, y, s, size=12, bold=False, color=ink, width=505, link=None):
    f = fonts[bold]
    name = "Strong" if bold else "Body"
    page.insert_font(fontname=name, fontbuffer=f.buffer)
    lines = [""]
    for word in s.split():
        trial = (lines[-1]+" "+word).strip()
        if f.text_length(trial, fontsize=size) > width:
            lines.append(word)
        else:
            lines[-1] = trial
    top = y-size
    for line in lines:
        assert f.text_length(line, fontsize=size) <= width and y < 832, (title,line,y)
        page.insert_text((x,y), line, fontname=name, fontsize=size, color=color)
        y += size*1.38
    if link:
        links.append((page.number,pdf.Rect(x,top,x+width,y-size),link))
    return y


def start(group, title):
    global page
    page = doc.new_page(width=595,height=842)
    toc.append([1,title,len(doc)])
    write(45,42,group.upper(),10,True,sea)
    write(45,90,title,25,True)
    page.draw_line((45,790),(550,790),color=sea)
    write(45,814,"К СОДЕРЖАНИЮ",9,True,sea,130,2)
    write(518,814,f"{len(doc):02}",11,True,sea,40)


def credit(n,y):
    a = assets[n-1]
    write(45,y,a['author']+"  /  "+a['license'],9,True,sea,390,a['terms'])
    write(440,y,"Снимок в Commons" if n not in (18,19,20) else "Схема в Commons",9,False,sea,111,a['source'])


page = doc.new_page(width=595,height=842)
page.draw_rect(page.rect,color=None,fill=ink)
write(45,66,"ŠKODA     /     VOLVO     /     TOYOTA",13,True,(.46,.86,.78))
write(45,156,"Дизель с пробегом",43,True,white)
write(45,211,"Как выбрать универсал или минивэн",21,False,white)
page.insert_image((0,259,595,655),filename=assets[3]['path'])
write(45,709,"Европейские модели   •   Проверка перед покупкой",15,True,white)
write(45,747,"Самостоятельное иллюстрированное издание",13,False,white)
write(45,800,"Обложка   /   Octavia II Combi   •   Vauxford   •   CC BY-SA 4.0",10,False,white,505,assets[3]['source'])
start("Как пользоваться книгой","Содержание")
write(45,126,"Выберите главу нажатием. Внизу каждой страницы есть ссылка для возврата. Фотографии показывают кузов, включая бензиновые версии. Код дизеля и комплектацию конкретной машины сверяйте по VIN.",12)
titles = [t for _,_,t,_ in sections]+["Лист осмотра","Документы и источники","Техническое приложение • фотографии и патенты"]
for i,t in enumerate(titles):
    y = 201+i*17.6
    write(45,y,f"{i+3:02}",10,True,sea,32)
    write(88,y,t,11,False,ink,455,i+3)

for n, group, title, parts in sections:
    start(group,title)
    y = 132
    if n:
        rect = pdf.Rect(45,110,550,357)
        page.draw_rect(rect,color=None,fill=pale)
        page.insert_image(rect,filename=assets[n-1]['path'])
        credit(n,374)
        y = 407
        if n <= 14:
            captions = [
                "Fabia 1.4 MPi, 2003 г. Бензиновая версия для сравнения кузова.",
                "Fabia II Combi до обновления. Вид спереди.",
                "Octavia GLXi 2.0, 2000 г. Бензиновая версия для сравнения кузова.",
                "Octavia Ambiente 2.0 TDI, 2005 г.",
                "Volvo V40 начала 2000-х годов. Вид спереди.",
                "Corolla 2.0 D, 1999 г. Вид со стороны багажника.",
                "Corolla E120. Отличительный признак универсала — длинная крыша.",
                "Avensis CDX 2.0, 1998 г. Снимок для сравнения кузова.",
                "Avensis второго поколения с кузовом универсал.",
                "Высокий кузов Avensis Verso и короткий капот.",
                "Европейская Corolla Verso первого поколения.",
                "Corolla Verso TR 2.2 D-4D, 2006 г.",
                "Toyota Verso с первоначальным оформлением передней части.",
                "Verso Excel 1.6 D-4D, 2014 г.",
            ]
            write(45,395,captions[n-1],10,False,ink)
            y = 431
    for heading, paragraph in parts:
        y = write(45,y,heading,13,True,sea)
        y = write(45,y+2,paragraph,12)+13
    assert y-26 < 784, (title,y)
start("Покупка   /   Для печати","Лист осмотра")
for i,label in enumerate(["Дата, продавец, VIN, рынок поставки","Модель, код двигателя, коробка, пробег","Холодный пуск, температура, лампы","Кузов, коррозия, следы ремонта","Рулевое управление, шины и тормоза","Ошибки, стоп-кадры, выхлоп и наддув","Поездка, горячий пуск, течи","Подтверждённые работы и ближайшее ТО","Цена, смета ремонта, резерв, итог","Решение и условия повторной проверки"]):
    y = 134+i*65
    write(45,y,label,12,True,sea)
    page.draw_line((45,y+35),(550,y+35),color=(.6,.7,.7))
start("Справка","Документы и источники")
y = write(45,135,"Это новое руководство по выбору подержанной машины. Здесь приведены примеры европейских комплектаций. Для точных значений давления, моментов затяжки, допусков масла и интервалов нужен регламент по коду двигателя и дате выпуска.",13)
for label,url,desc in [
    ("Škoda · руководства","https://manual.skoda-auto.com/","Выберите модель и период производства. Проверьте сигнальные лампы, требования к жидкостям и ограничения по нагрузке."),
    ("Toyota · техническая документация","https://www.toyota-tech.eu/","Для диагностики найдите руководство по ремонту для своего кода модели и двигателя. Часть материалов требует регистрации или оплаты."),
    ("Volvo · поддержка владельцев","https://www.volvocars.com/uk/support/","Для раннего V40 запросите архивное руководство по VIN у представителя марки. Проверьте, что найденный документ относится к универсалу."),
    ("Техосмотр · руководство DVSA","https://www.gov.uk/guidance/mot-inspection-manual-for-private-passenger-and-light-commercial-vehicles","Справочник по проверке тормозов, подвески, кузова и выбросов в Великобритании. Требования в вашей стране могут отличаться.")]:
    y = write(45,y+25,label,14,True,sea,505,url)
    y = write(45,y+3,desc,12)
write(45,y+32,"Под фотографиями есть ссылки на Wikimedia Commons, под патентными листами — на оригиналы. Для CC BY-SA и CC0 нажмите на строку авторства, чтобы открыть условия. Изображения масштабированы без обрезки. Обложка повторяет фотографию из главы об Octavia II.",12)
append_plates(doc, toc, back=True)
links.append((1, pdf.Rect(42,749,550,770), len(doc)-1))
page = doc[1]
write(45,763,f"{len(doc)-1:02}       Указатель схем и номеров деталей",11,True,sea)
for i,rect,target in links:
    action = dict(kind=pdf.LINK_GOTO,page=target-1,to=pdf.Point(0,0)) if isinstance(target,int) else dict(kind=pdf.LINK_URI,uri=target)
    doc[i].insert_link({"from":rect,**action})
doc.set_metadata({"title":"Дизель с пробегом. Как выбрать универсал или минивэн","subject":"Самостоятельное иллюстрированное издание"})
doc.subset_fonts()
Path("build").mkdir(exist_ok=True)
path = "build/Diesel_Car_Illustrated.pdf"
doc.save(path,garbage=4,deflate=True)
with pdf.open(path) as check:
    assert len(check[1].get_links()) == len(titles)+2
    for p in check:
        assert '�' not in p.get_text()
        assert all(p.rect.contains(pdf.Rect(b[:4])) for b in p.get_text("blocks"))
        p.get_pixmap()
    for i, (n,_,_,parts) in enumerate(sections,2):
        p = check[i]
        content = ' '.join(p.get_text().split())
        assert all(text in content for _,text in parts)
        if n:
            assert assets[n-1]['source'] in [l.get('uri') for l in p.get_links()]
    print(len(check), "pages verified")
verify_catalogs(path)
