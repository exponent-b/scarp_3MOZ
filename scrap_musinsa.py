# 무신사
import time
from playwright.sync_api import sync_playwright


def search_musinsa(keyword):
    start_count = time.time()

    products = []
    goods_set = set()

    url = f"https://www.musinsa.com/category/104/goods?keyword={keyword}&keywordType=keyword&gf=A"

    with sync_playwright() as p:

        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        api_data = []

        def get_api(response):
            if "api.musinsa.com/api2/dp/v2/plp/goods" in response.url:
                # print("API 발견")

                try:
                    api_data.append(response.json())
                except:
                    pass

        page.on("response", get_api)

        page.goto(url)

        page.wait_for_timeout(800)

        for i in range(5):
            page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            page.wait_for_timeout(500)
            
        
        # count = 0
        for data in api_data:
            

            for item in data["data"]["list"]:
                # print(item.keys())
                goods_no = item["goodsNo"]

                if goods_no not in goods_set:
                    goods_set.add(goods_no)

                    products.append({
                        "site": "무신사",
                        "brand": item["brandName"],
                        "name": item["goodsName"],
                        "price": int(item["price"]),
                        "image": item["thumbnail"],
                        "link": "https://www.musinsa.com/products/" + str(goods_no)
                    })
                    # print(products)
                    # count += 1
                
                # 안쪽 상품 반복문 종료
                if len(products) >= 150:
                    break
                
            # 바깥 API 데이터 반복문 종료
            if len(products) >= 150:
                break
                    
        
        browser.close()
    print(
        f"무신사 소요시간: {time.time()-start_count:.2f}초"
    )

    return products


def main():

    keyword = "기초"

    start_time = time.time()   # 시작 시간 측정

    products = search_musinsa(keyword)
    print("무신사:", len(products))

    end_time = time.time()   # 종료 시간 측정

    print(f"총 실행 시간: {end_time - start_time:.2f}초")

# python scrapper.py 할 때만 실행
if __name__ == "__main__":
    main()