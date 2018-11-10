from lxml import etree
from lxml.html import document_fromstring, tostring, Element

#<div class="t m1 xc8 h9 y3f ff5 fs8 fc0 sc0 ls6 ws0">x <span class="_ _5"> </span><span class="fs13">1 <span class="_ _8"> </span>3 </span></div>

#i'm the outer element tail
xml_str="""<d>i'm the <s>o<b>uter</b></s> element <i>tail</i></d>farts"""

root = document_fromstring(xml_str)

spans={}

def get_spans(element,offset=0):
    children = [c for c in element if c is not element]
    text_all=element.text_content()
    start=offset
    end=start+len(text_all)
    spans[element.tag]=start,end
    element.attrib['start'] = str(start)
    element.attrib['end'] = str(end)
    offset+=len(element.text or '')

    for child in children:
        offset=get_spans(child,offset=offset)
        offset+=len(child.tail or '')

    return offset

root.text_content()
get_spans(root)
start,end=8,11




def find_span(element, start, end):

    es,ee=spans[element.tag]
    inside=start>=es and end<=ee
    if not inside:
        return None

    for child in element:
        inside_child=find_span(child, start, end)
        if inside_child is not None:
            return inside_child

    return element

def add_hl_whole(element):
    hle = Element('hl', start=element.attrib['start'], end=element.attrib['end'])
    for child in element:
        hle.append(child)

    for child in element:
        element.remove(child)

    hle.text = element.text
    element.text = None

    element.append(hle)


def add_hl(element, start, end):

    if start==element.attrib['start']:
        start_element=element
    else:
        start_element = find_span(element, start, start)

    if end == element.attrib['end']:
        end_element = element
    else:
        end_element = find_span(element, end, end)

    if start_element is end_element:
        return add_hl_whole(element)

    if start_element is element:

        hl_children=[]
        for child in element.iter():
            if child is element:
                continue
            hl_children.append(child)
            if child is end_element:
                break

        for child in hl_children[::-1]:
            add_hl_whole(child)

        hle=Element(
            'hl',
            start=element.attrib['start'],
            end=str(int(element.attrib['start'])+len((element.text or '')))
        )
        hle.text=element.text

        element.insert(0,hle)
        element.text=None

    if end_element is element:

        hl_children = []
        for child in element.iter():
            if child is element:
                continue
            hl_children.append(child)
            if child is end_element:
                break

        for child in hl_children[::-1]:
            add_hl_whole(child)

        hle = Element(
            'hl',
            start=element.attrib['start'],
            end=str(int(element.attrib['start']) + len((element.text or '')))
        )
        hle.text = element.text

        element.insert(0, hle)
        element.text = None


smallest=find_span(root,start,end)
add_hl(smallest,start,end)

tostring(root)