import os
from flask import Flask, render_template, request, jsonify
import requests
from bs4 import BeautifulSoup
import urllib.parse
import google.generativeai as genai
from dotenv import load_dotenv

# 환경 변수 로드
load_dotenv()

app = Flask(__name__)

# Gemini API 설정
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel('gemini-2.0-flash')
else:
    model = None

def get_google_news_rss(keyword, num_results=10):
    """구글 뉴스 RSS에서 키워드 관련 뉴스를 검색합니다."""
    encoded_keyword = urllib.parse.quote(keyword)
    rss_url = f"https://news.google.com/rss/search?q={encoded_keyword}&hl=ko&gl=KR&ceid=KR:ko"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    try:
        response = requests.get(rss_url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'xml')
        items = soup.find_all('item')[:num_results]
        
        articles = []
        for item in items:
            title = item.find('title').text if item.find('title') else ''
            link = item.find('link').text if item.find('link') else ''
            pub_date = item.find('pubDate').text if item.find('pubDate') else ''
            source = item.find('source').text if item.find('source') else '알 수 없음'
            description = item.find('description').text if item.find('description') else ''
            
            # HTML 태그 제거
            if description:
                desc_soup = BeautifulSoup(description, 'html.parser')
                description = desc_soup.get_text()[:200]
            
            articles.append({
                'title': title,
                'link': link,
                'source': source,
                'time': pub_date,
                'description': description
            })
        
        return articles
    except Exception as e:
        print(f"뉴스 검색 오류: {e}")
        return []

def summarize_with_gemini(keyword, articles):
    """Gemini API를 사용하여 뉴스를 요약합니다."""
    if not model or not articles:
        # Gemini 없이 기본 요약 반환
        for article in articles:
            article['summary'] = article.get('description', '')[:150]
            if len(article.get('description', '')) > 150:
                article['summary'] += '...'
        return articles, None
    
    # 뉴스 정보를 텍스트로 변환
    news_text = ""
    for i, article in enumerate(articles, 1):
        news_text += f"{i}. 제목: {article['title']}\n"
        news_text += f"   출처: {article['source']}\n"
        news_text += f"   내용: {article.get('description', '')}\n\n"
    
    prompt = f"""다음은 "{keyword}" 관련 뉴스 기사들입니다. 각 기사를 2-3문장으로 요약해주세요.

{news_text}

다음 형식으로 응답해주세요:
1. [첫 번째 기사 요약]
2. [두 번째 기사 요약]
...

마지막에 전체 뉴스의 주요 트렌드를 2-3문장으로 정리해주세요.
"""

    try:
        response = model.generate_content(prompt)
        summary_text = response.text
        
        # 개별 요약 파싱
        lines = summary_text.strip().split('\n')
        current_idx = 0
        
        for line in lines:
            line = line.strip()
            if line and line[0].isdigit() and '.' in line:
                # 번호가 있는 줄은 개별 기사 요약
                try:
                    idx = int(line.split('.')[0]) - 1
                    if 0 <= idx < len(articles):
                        summary = line.split('.', 1)[1].strip() if '.' in line else line
                        articles[idx]['summary'] = summary
                except:
                    pass
        
        # 요약이 없는 기사에 기본 설명 추가
        for article in articles:
            if 'summary' not in article or not article['summary']:
                article['summary'] = article.get('description', '')[:150]
        
        # 전체 트렌드 추출 (마지막 부분)
        trend_lines = []
        capture = False
        for line in lines:
            if '트렌드' in line or '정리' in line or '요약' in line:
                capture = True
            if capture and line.strip():
                trend_lines.append(line)
        
        overall_summary = ' '.join(trend_lines[-3:]) if trend_lines else None
        
        return articles, overall_summary
        
    except Exception as e:
        print(f"Gemini 요약 오류: {e}")
        # 오류 시 기본 요약 사용
        for article in articles:
            article['summary'] = article.get('description', '')[:150]
        return articles, None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/search', methods=['POST'])
def search_news():
    data = request.get_json()
    keyword = data.get('keyword', '').strip()
    
    if not keyword:
        return jsonify({'error': '검색어를 입력해주세요.'}), 400
    
    # 뉴스 검색
    articles = get_google_news_rss(keyword, 10)
    
    if not articles:
        return jsonify({
            'keyword': keyword,
            'articles': [],
            'message': f"'{keyword}'에 대한 뉴스를 찾을 수 없습니다."
        })
    
    # Gemini로 요약
    articles, overall_summary = summarize_with_gemini(keyword, articles)
    
    return jsonify({
        'keyword': keyword,
        'articles': articles,
        'count': len(articles),
        'overall_summary': overall_summary
    })

@app.route('/api/chat', methods=['POST'])
def chat():
    """일반 대화 기능"""
    if not model:
        return jsonify({'error': 'Gemini API가 설정되지 않았습니다.'}), 500
    
    data = request.get_json()
    message = data.get('message', '').strip()
    
    if not message:
        return jsonify({'error': '메시지를 입력해주세요.'}), 400
    
    try:
        response = model.generate_content(message)
        return jsonify({'response': response.text})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
