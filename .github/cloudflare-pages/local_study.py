"""Parent-facing worked examples and neighborhood shortcuts for existing HTML routes."""
import re
from collections import defaultdict
from html import escape, unescape
from pathlib import Path
from urllib.parse import unquote, urlsplit

# Keys identify the purpose of a page. Examples are home exercises, not course promises.
EXAMPLES = {
    '초등 수학': (
        '계산과 문장제는 어느 순서로 복습할까요?',
        '오늘 틀린 문장제를 그림으로 먼저 그려 보세요. 식은 맞고 계산만 틀렸다면 짧은 계산 연습을 하고, 식을 못 세웠다면 다음 날 같은 그림을 말로 다시 설명해 봅니다.'),
    '초등 영어': (
        '낱말을 외운 다음 날에는 무엇을 할까요?',
        '전날 연습한 낱말 세 개를 그림으로 보여 주고 이름을 말하게 해 보세요. 바로 떠오르지 않은 낱말 하나를 골라 짧은 문장에 넣고 저녁에 다시 읽습니다.'),
    '중등 수학': (
        '학교 진도와 오답 복습을 어떻게 나눌까요?',
        '오늘 배운 예제에서 사용한 개념을 지난주 오답에서 찾아보세요. 두 문제가 같은 방법으로 풀리면 한 쌍으로 묶어 다음 복습 시간에 나란히 풉니다.'),
    '중등 영어': (
        '본문 공부와 서술형 준비를 따로 해야 할까요?',
        '오늘 읽은 본문에서 한 문장을 골라 주어나 시제를 바꿔 쓰세요. 다음 날에는 바꾼 문장을 보지 않고 다시 쓴 뒤 두 답에서 달라진 부분을 표시합니다.'),
    '고등 수학': (
        '한 문제에 너무 오래 걸릴 때는 언제 다시 볼까요?',
        '첫 시도에서 막힌 줄과 필요한 조건을 적고 다른 문제로 넘어가세요. 뒤에 따로 잡은 시간에 그 줄부터 다시 풀고, 그래도 막히면 질문할 식을 하나 고릅니다.'),
    '고등 영어': (
        '긴 지문을 다시 읽을 시간이 부족하다면?',
        '처음 읽을 때 주장 한 문장과 정답의 근거 한 문장에 표시하세요. 다음 날 두 문장만 보고 답을 고른 이유를 설명하고 연결이 안 되는 부분만 다시 읽습니다.'),
    '초등': (
        '저녁 숙제를 시작할 때 무엇부터 고를까요?',
        '아이가 설명 없이 시작할 수 있는 과제를 하나 고르게 하세요. 끝낸 뒤 도움을 받아야 할 문제에 표시하고, 함께 볼 시간과 혼자 읽을 시간을 구분해 봅니다.'),
    '중등': (
        '수행평가와 평소 숙제가 같은 주에 몰렸다면?',
        '제출일에서 거꾸로 자료 찾기, 초안 작성, 검토 날짜를 정하세요. 분량이 큰 날의 다른 과제를 하루 앞당길 수 있는지 확인하고 빈칸 하나는 수정 시간으로 남깁니다.'),
    '고등': (
        '시험 주간에 복습 범위를 어떻게 좁힐까요?',
        '범위표에서 설명 없이 해결한 단원과 답을 보고 이해한 단원을 구분하세요. 후자부터 한 문제씩 다시 풀고 풀리지 않는 유형만 마지막 질문 목록에 남깁니다.'),
    '초등 영어·수학': (
        '짧은 저녁에 영어와 수학을 함께 하려면?',
        '낱말을 소리 내어 읽은 뒤 수학 한 문제를 풀고 처음 읽은 낱말을 가려 보세요. 두 과목이 끝난 뒤 바로 해낼 수 있던 일과 도움이 필요했던 일을 한 가지씩 기록합니다.'),
    '중등 영어·수학': (
        '영어 단어 시험과 수학 숙제가 겹쳤다면?',
        '수학 숙제에서 질문이 필요한 문제를 먼저 찾고, 질문할 때까지 남는 짧은 시간에 영어 단어를 확인하세요. 다음 날 두 과목에서 틀린 것만 따로 꺼내 봅니다.'),
    '고등 영어·수학': (
        '두 과목 중 긴 공부 시간은 어디에 배정할까요?',
        '최근 영어 지문 한 편과 수학 서술형 한 문제에 걸린 시간을 재 보세요. 도중에 끊기면 처음부터 다시 해야 하는 과제에 가장 긴 빈 시간을 배정합니다.'),
    '수학': (
        '예정한 시간 안에 수학 숙제를 못 끝내면?',
        '문제를 푸는 시간과 해설을 읽는 시간을 따로 적으세요. 해설에 시간이 많이 든 유형은 다음 일정에 새 문제를 줄이고 스스로 다시 풀 시간을 넣습니다.'),
    '영어': (
        '매일 할 일과 주말에 모아 할 일을 어떻게 나눌까요?',
        '짧은 낱말 확인은 평일에 나누고, 긴 글 읽기는 방해받지 않을 시간에 잡아 보세요. 주말에는 평일에 헷갈린 단어가 실제 문장에서 어떤 뜻인지 확인합니다.'),
    '영어·수학': (
        '이번 주 영어와 수학의 분량은 어떻게 맞출까요?',
        '두 과목에서 반드시 끝낼 과제와 더 해 볼 연습을 나누세요. 마감이 있는 과제를 먼저 배치하고 남은 시간은 지난주에 복습을 못 한 과목부터 채웁니다.'),
    '일정': (
        '두 과목 수업을 한날에 잡아도 될까요?',
        '학교가 끝나는 시각부터 귀가할 때까지 이동, 식사, 대기 시간을 먼저 표시해 보세요. 각 과목의 시작과 종료 시각을 지점에 확인한 뒤 집에서 숙제할 시간이 얼마나 남는지 비교합니다.'),
    '계획': (
        '세운 공부 계획이 매주 밀리면 무엇을 바꿀까요?',
        '지난주 일정표에 실제로 공부를 시작한 시각을 나란히 적어 보세요. 시작이 자주 늦어진 날은 첫 과제를 작게 나누고 다음 주 같은 날에 끝낸 양을 비교해 보세요.'),
}

TINT, INK = '#e8f5f2', '#155d52'
CARD = re.compile(r'<article class="bd-card" data-branch-card[^>]*>.*?</article>', re.S)
HOME = [
    ('/과목별학원/' + topic + '학원/', label)
    for topic, label in [('영어', '영어'), ('수학', '수학'), ('영수', '영어·수학'),
                         ('초등영수', '초등 영수'), ('중등영수', '중등 영수'), ('고등영수', '고등 영수')]
]


def _role(path, intent):
    if path.startswith('/전국센터/'):
        if path.endswith('/영어수학학원/'):
            return '일정'
        if path.endswith('/와와학습코칭학원/'):
            return '계획'
        return None
    return intent if intent in EXAMPLES else None


def _options(subjects):
    yield '계획', '주간 계획'
    if {'영어', '수학'} <= subjects:
        yield '일정', '영어·수학 시간 배분'


def _attach(raw, links):
    return raw[:-10] + links + '</article>'


def _home(page, links):
    marker = '<nav class="ha-topic-grid" aria-label="학원 알아보기">'
    assert page.count(marker) == 1
    end = page.index('</nav>', page.index(marker)) + len('</nav>')
    return page[:end] + links + page[end:]


def _path(tag):
    href = re.search(r'\bhref="([^"]+)"', tag)
    return unquote(urlsplit(unescape(href[1])).path) if href else None


def _links(pairs, label):
    items = ''.join(
        '<a data-study-route href="' + escape(path) + '" style="display:inline-flex;'
        'align-items:center;box-sizing:border-box;min-height:40px;padding:6px 10px;'
        'background:' + TINT + ';color:' + INK + ';border-radius:8px;font-size:14px;'
        'font-weight:600;line-height:1.45;word-break:keep-all;overflow-wrap:anywhere;'
        'text-underline-offset:3px;text-decoration:underline">' + escape(text) + '</a>'
        for path, text in pairs)
    if not items:
        return ''
    return ('<nav aria-label="' + escape(label) + '" data-study-routes '
            'style="display:flex;flex-wrap:wrap;align-items:center;gap:6px;'
            'margin:12px 0 0;padding:0;position:relative;min-width:0">' + items + '</nav>')


class LocalStudy:
    def __init__(self, info, grades):
        self.areas = info['areas']
        self.grades = grades
        self.questions = {}
        self.by_area = defaultdict(dict)
        self.centers = defaultdict(list)
        for key, (_, _, hub) in self.areas.items():
            self.centers[hub].append(key)
        for path, (key, index) in info['routes'].items():
            role = _role(path, info['topics'][index][-1])
            if role is None:  # Preserve an unfamiliar future route as authored.
                continue
            assert role not in self.by_area[key], (key, role)
            self.by_area[key][role] = path
            self.questions[path] = EXAMPLES[role]
        assert self.centers and self.questions

    def apply(self, path, page):
        if path not in self.questions:
            return page
        question, answer = self.questions[path]
        start = page.index('<h2 ', page.index('data-study-advice='))
        end = page.index('<section data-grade-source=', start)
        copy = page[start:end]
        for pattern, text in [(r'(<h2 [^>]+>)[^<]*(</h2>)', question),
                              (r'(<p itemprop="text"[^>]*>)[^<]*(</p>)', answer)]:
            copy, n = re.subn(pattern, lambda m: m[1] + escape(text) + m[2], copy)
            assert n == 1, path
        return page[:start] + copy + page[end:]

    def shortcuts(self, hub, urls):
        pairs = []
        for key in sorted(self.centers[hub]):
            area, branch, actual = self.areas[key]
            assert hub == actual
            subjects = {subject for subject, _, levels in self.grades.get(branch, []) if levels}
            for role, label in _options(subjects):
                target = self.by_area[key].get(role)
                if target:
                    assert target in urls and target in self.questions
                    pairs.append((target, area + ' ' + label))
        return _links(pairs, self.areas[self.centers[hub][0]][1] + ' 동네별 학습 자료')

    def region(self, page, region, urls):
        seen = set()
        def card(match):
            raw = match[0]
            hub = _path(raw)
            if hub not in self.centers:
                return raw
            assert hub.startswith(region) and hub not in seen, hub
            seen.add(hub)
            links = self.shortcuts(hub, urls)
            return _attach(raw, links) if links else raw
        assert 'data-study-routes' not in page
        result = CARD.sub(card, page)
        assert seen == {hub for hub in self.centers if hub.startswith(region)}, region
        return result

    def directories(self, output, urls):
        changed = set()
        regions = {hub.rstrip('/').rsplit('/', 1)[0] + '/' for hub in self.centers}
        for path in sorted(regions | ({'/'} if HOME else set())):
            assert path in urls and path.startswith('/') and '..' not in path.split('/')
            file = output / path.lstrip('/') / 'index.html'
            page = file.read_bytes().decode('utf8')
            if path == '/':
                assert all(dest in urls for dest, _ in HOME)
                updated = _home(page, _links(HOME, '학년·과목별 동네 찾기'))
            else:
                updated = self.region(page, path, urls)
            if updated != page:
                file.write_bytes(updated.encode('utf8'))
                changed.add(path)
        return changed
