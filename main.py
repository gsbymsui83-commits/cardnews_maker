import re
import os
from jinja2 import Environment, FileSystemLoader
from playwright.sync_api import sync_playwright

# 1. 입력 데이터 (마크다운 텍스트)
MARKDOWN_TEXT = """
### 🏷️ 오늘의 AI 키워드 : 슈퍼샘플 <br>(Super Sample)

**1. 개념 정리**
* 기존 의미: 표면의 계단 현상을 제거하기 위해 대상 디스플레이보다 훨씬 높은 해상도로 렌더링을 수행하여 풍부한 화소 정보를 확보하는 행위
* 현재 의미: 단순한 요약본이나 미끼 상품이 아닌, 핵심 프레임워크와 무삭제 레시피 전체를 시장에 완전히 공개하는 초고화질 지식 공유 행위

**2. 패러다임 쉬프트**
* 사고방식(과거): 정보의 비대칭성으로 지식을 독점하여 폐쇄적인 방식으로 수익을 올린다
* 사고방식(현재): 인공지능의 등장으로 정보의 비대칭성이 사라지고 지식을 전달하는 것으로는 수익을 올릴수 없다.
* 가치변화(과거): 내가 먼저 알았다면 내가 선두자다
* 가치변화(현재): 내가 알고 있는건 누구나 알수 있는 것이다. 그러나 그 지식을 실제로 적용해본 사람은 누구나가 아니다.

**3. 왜 지금 알아야 할까?**
* 인생이 누구보다 앞서 나가야 한다거나 이겨야하는건 아니다. 그렇지만 나의 인생 관점에서 생각해보면 어제보다 오늘이, 오늘보다 내일이 더 발전해 나갈 수 있다면 의미가 있는 게 아닐까? 그리고 그 과정에 내가 먼저 가고 있는 길이 있다면 뒤에 오는 사람이 시행착오가 적도록 이정표를 남겨주는 건 의미가 있는 것 같다.

**4. 마이 뉴러닝**
* 이정표를 남기려면 실전노하우, 시행착오, 실사례예시를 남겨야 한다. 그러려면 내가 접하고 궁금하고 하고 싶은 것들을 부지런히 직접해보며 깨닫는 게 최우선인듯!!
"""

def parse_markdown(md_text):
    """
    마크다운 텍스트를 분석하여 템플릿에 주입할 딕셔너리 형태로 변환합니다.
    """
    data = {
        "keyword": "",
        "concept": [],
        "paradigm_past": [],
        "paradigm_present": [],
        "why_now": "",
        "insight": []
    }

    # 1. 키워드 추출
    keyword_match = re.search(r'### 🏷️ 오늘의 AI 키워드 : (.*)', md_text)
    if keyword_match:
        data["keyword"] = keyword_match.group(1).strip()

    # 2. 섹션별 텍스트 분리
    sections = re.split(r'\*\*[1-4]\. .*\*\*', md_text)
    # sections[0]은 타이틀 부분, [1]개념, [2]패러다임, [3]왜지금, [4]뉴러닝
    
    if len(sections) >= 5:
        # 개념 정리 파싱 (* 로 시작하는 줄 추출)
        data["concept"] = [line.replace('* ', '').strip() for line in sections[1].strip().split('\n') if line.startswith('*')]
        
        # 패러다임 파싱 (과거/현재 분류)
        paradigm_lines = [line.replace('* ', '').strip() for line in sections[2].strip().split('\n') if line.startswith('*')]
        for line in paradigm_lines:
            if '(과거)' in line:
                data["paradigm_past"].append(line)
            elif '(현재)' in line:
                data["paradigm_present"].append(line)

        # 왜 지금 알아야 할까 파싱
        data["why_now"] = sections[3].replace('* ', '').strip()

        # 마이 뉴러닝 파싱 (문장 단위나 불릿 단위)
        # 예시 데이터는 하나의 '*' 안에 두 문장이 있으므로 불릿 기준으로 가져옵니다.
        data["insight"] = [line.replace('* ', '').strip() for line in sections[4].strip().split('\n') if line.startswith('*')]

    return data

def generate_images():
    print("1. 마크다운 데이터를 분석합니다...")
    parsed_data = parse_markdown(MARKDOWN_TEXT)
    
    print("2. HTML 템플릿에 데이터를 주입합니다...")
    # Jinja2 환경 설정 (현재 폴더에서 템플릿을 찾음)
    env = FileSystemLoader('.')
    template = Environment(loader=env).get_template('template.html')
    
    # 렌더링된 HTML 텍스트 생성
    html_content = template.render(data=parsed_data)
    
    # 렌더링된 HTML을 임시 파일로 저장 (Playwright가 읽을 용도)
    with open('temp_render.html', 'w', encoding='utf-8') as f:
        f.write(html_content)

    print("3. 브라우저 엔진(Playwright)을 실행하여 이미지를 캡처합니다...")
    # 출력 폴더 생성
    os.makedirs("output", exist_ok=True)

    with sync_playwright() as p:
        # headless=True: 브라우저 창을 띄우지 않고 백그라운드에서 실행
        browser = p.chromium.launch(headless=True)
        # 인스타그램 해상도보다 조금 넉넉하게 뷰포트 설정
        page = browser.new_page(viewport={'width': 1200, 'height': 5000})
        
        # 로컬 html 파일 로드 (웹폰트가 로딩될 때까지 대기하기 위해 networkidle 옵션 사용)
        file_path = f"file://{os.path.abspath('temp_render.html')}"
        page.goto(file_path, wait_until="networkidle")

        # 4개의 슬라이드를 각각 캡처
        for i in range(1, 5):
            slide_element = page.locator(f"#slide{i}")
            output_filename = f"output/slide_{i}.png"
            # 해당 요소(div)의 영역만 정확하게 스크린샷 캡처
            slide_element.screenshot(path=output_filename)
            print(f"  - {output_filename} 생성 완료!")

        browser.close()
    
    # 임시 HTML 파일 삭제
    os.remove('temp_render.html')
    print("✨ 모든 카드뉴스 이미지 생성이 완료되었습니다! 'output' 폴더를 확인하세요.")

if __name__ == "__main__":
    generate_images()