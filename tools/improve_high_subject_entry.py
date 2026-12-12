"""Narrow, repeatable update to reviewed pages; never regenerate manuscripts."""
from pathlib import Path
import html, json, re
from urllib.parse import unquote, quote

ROOT = Path(__file__).resolve().parents[1]
HUB = '과목별학원/고등영수학원/index.html'
LOCAL = '과목별학원/고등영수학원/가정동/index.html'
areas = {a['slug']: a for a in json.loads((ROOT/'area-reference.json').read_text('utf-8'))['areas']}
mapping = {a['area']: a for a in json.loads((ROOT/'neighborhood-directory-data.json').read_text('utf-8'))['mapping']}
branches = {b['route']: b for b in json.loads((ROOT/'branch-directory-data.json').read_text('utf-8'))['branches']}
e = lambda s: html.escape(str(s), quote=True)
url = lambda s: quote(s, safe='/#')

def section_end(text, start):
    depth = 0
    for tag in re.finditer(r'</?section\b[^>]*>', text[start:]):
        depth += -1 if tag[0].startswith('</') else 1
        if depth == 0: return start + tag.end()
    raise ValueError('Unclosed section')

def grade_text(values):
    return '·'.join(g for g in values if g.startswith('고')) or '안내 학년 확인 필요'

def improve(name, text):
    if name == HUB and 'data-high-directory="reviewed"' not in text:
        start = re.search(r'<section\b[^>]*id="hub-directory"[^>]*>', text).start()
        end = section_end(text, start)
        directory = text[start:end]
        def card(match):
            block = match[0]
            slug = unquote(re.search(r'href="([^"]+)"', block)[1]).strip('/')
            a = areas[slug]; b = branches[mapping[slug]['branch']]
            summary = b['name'] + ' · 영어 ' + grade_text(a['grades']['영어']) + ' · 수학 ' + grade_text(a['grades']['수학'])
            return block.replace('</a>', '<small class="hc-branch" data-high-connection="'+e(slug)+'">'+e(summary)+'</small></a>')
        directory = re.sub(r'<a\b[^>]*class="subject-locality-link"[^>]*>[\s\S]*?</a>', card, directory)
        assert directory.count('data-high-connection=') == 371
        directory = directory.replace('id="hub-directory"', 'id="hub-directory" data-high-directory="reviewed"')
        directory = directory.replace('광역지역을 펼쳐 시군구와 동네를 차례로 확인하거나, 검색창에서 바로 찾아보세요.', '지역을 펼쳐 동네와 연결 지점을 함께 확인하세요. 영어·수학의 안내 학년을 비교한 뒤 관심 동네의 상세 안내로 이동할 수 있습니다.')
        directory = directory.replace('처음에는 한 지역만 열어 두어 목록을 간결하게 정리했습니다.', '동네 안내 수는 실제 지점 수와 다릅니다. 같은 지점에 연결된 동네가 있으며, 학년 표시는 제공 자료 기준입니다. 현재 모집·시간표·고3 수업은 해당 지점에서 확인하세요.')
        text = text[:start] + text[end:]
        hero_start = text.index('<section class="page-hero subject-hub-hero">')
        hero_end = section_end(text, hero_start)
        text = text[:hero_end] + directory + text[hero_end:]
        text = text.replace('<span>개별 원고</span>', '<span>연결 지점·과목별 학년</span>')
    if name == LOCAL and 'data-gajeong-consultation="reviewed"' not in text:
        a = areas['가정동']; b = branches[mapping['가정동']['branch']]
        assert a['address'] == b['address']
        assert [g for g in a['grades']['영어'] if g.startswith('고')] == ['고1','고2']
        assert [g for g in a['grades']['수학'] if g.startswith('고')] == ['고1','고2']
        start = re.search(r'<section\b[^>]*class="section area-facts-section"[^>]*>', text).start()
        end = section_end(text, start)
        block = text[start:end]
        note = ('<div class="hc-consult" data-gajeong-consultation="reviewed">'
            '<h3>가정동에서 루원시티점 상담을 준비한다면</h3><div class="hc-consult-grid">'
            '<article><h4>고1·고2는 과목별로, 고3은 먼저 확인</h4>'
            '<p>자료에는 영어와 수학 모두 고1·고2가 기재돼 있습니다. 두 과목을 함께 신청할 계획이라면 과목별 현재 개설 여부와 시간표가 맞는지 각각 확인하세요. 고3 수업 가능 여부는 이 자료에서 확인되지 않습니다.</p></article>'
            '<article><h4>방문할 건물과 이동 일정을 함께 확인</h4>'
            '<p>실제 방문지는 '+e(b['address'])+'입니다. 아래 지도에서 건물 위치를 보고 학교 수업 종료 시각, 이동과 귀가 시간을 정리해 주세요. 가정역이 주변 교통 자료에 기재돼 있으며, 역에서의 이동 경로와 소요 시간은 직접 확인해야 합니다.</p>'
            '</article>'
            '<article><h4>영어·수학에서 막힌 자료 한 가지씩 준비</h4>'
            '<p>영어는 답의 근거를 찾지 못한 지문, 수학은 풀이가 멈춘 문제를 준비해 보세요. 교과서·평가 범위와 본인이 풀어 본 흔적을 함께 보면 상담에서 물어볼 내용을 구체화할 수 있습니다. 학교별 전용반이나 재원 사례를 뜻하지 않습니다.</p></article>'
            '<article><h4>교육비와 상담 연락처 구분</h4>'
            '<p>이 페이지의 전화는 상담 대표번호입니다. 문의할 때 가정동·루원시티점·학생 학년·희망 과목과 가능한 시간을 알려 주세요. 교습비 자료의 적용 과정, 수업 횟수·시간과 교재비 등 별도 항목을 확인한 뒤 실제 금액을 안내받으세요.</p>'
            '<div class="hc-actions"><a href="tel:01068398283">대표번호 010-6839-8283</a>'
            '<a href="'+url(b['route'])+'#fees">루원시티점 교육비·확인 항목</a>'
            '<a href="'+url(b['route']+'가정동고등학생학원/')+'">가정동 고등학생 과목별 안내</a></div></article>'
            '</div></div>')
        block = block[:-len('</section>')] + note + '</section>'
        text = text[:start] + block + text[end:]
    if name == LOCAL:
        text = text.replace('<a href="#directions">루원시티점 지도·주변 교통 확인</a>', '')
    if name in (HUB, LOCAL):
        styles = '<link rel="stylesheet" href="/assets/high-subject-entry.css">'
        text = text.replace(styles, '')
        text = text.replace('<link rel="stylesheet" href="/assets/site-shell.css">', styles+'<link rel="stylesheet" href="/assets/site-shell.css">', 1)
    return text

if __name__ == '__main__':
    changed = []
    for name in (HUB, LOCAL):
        path = ROOT/name; before = path.read_bytes().decode('utf-8'); after = improve(name, before)
        if after != before: path.write_bytes(after.encode('utf-8')); changed.append(name)
    # The road name was used as a municipal heading in this shared directory.
    # The reviewed source address explicitly identifies these two areas as Sejong.
    assert all('세종' in areas[s]['address'] for s in ('다정동','새롬동'))
    for path in (ROOT/'과목별학원').glob('*/index.html'):
        before = path.read_bytes().decode('utf-8')
        after = before.replace('<h3>새롬중앙로</h3>', '<h3>세종시</h3>').replace('data-search="충청 새롬중앙로 ', 'data-search="충청 세종시 ')
        if after != before:
            path.write_bytes(after.encode('utf-8'))
            if str(path.relative_to(ROOT)).replace('\\','/') not in changed: changed.append(str(path.relative_to(ROOT)).replace('\\','/'))
    print(json.dumps({'changed': changed}, ensure_ascii=False))
