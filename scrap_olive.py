import urllib.parse
from playwright.sync_api import sync_playwright
import time
import os


# 7p/1000t -> 25
# 7p/500t -> 23
def search_olive(keyword, page_count = 7): 
    total_start = time.time()
    # 1. 환경 변수를 통해 Playwright가 브라우저를 찾을 경로를 지정
    os.environ["PLAYWRIGHT_BROWSERS_PATH"] = "ms-playwright"

    keyword = urllib.parse.quote(keyword)

    products = []

    with sync_playwright() as p:

        # browser = p.chromium.launch(
        #     headless=True,
        #     args=[
        #         "--disable-blink-features=AutomationControlled"
        #     ]
        # )


        browser = p.chromium.launch(
           headless=True,
           args=[
               "--no-sandbox",
               "--disable-dev-shm-usage",
               "--disable-gpu",
               "--single-process",        # 메모리 절감을 위해 필수
               "--no-zygote"
           ]
        )       
        
    
        browser_page = browser.new_page(
            viewport={"width":1280, "height":1000
            },
            user_agent=(
                "Mozilla/5.0 "
                "(Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 "
                "Chrome/120 Safari/537.36"
            )
        )

        api_data = []

        def get_api(response):

            if "NewMainSearchApi.do" in response.url:
            
                print("olive_API 발견:", response.url)

                try:
                    api_data.append(
                        response.json()
                    )

                except Exception as e:
                    print("olive_JSON 변환 실패:", e)


        browser_page.on("response", get_api)

        for i in range(page_count):
            if len(products) >= 150:
                break

            page_start = time.time()
            start_count = i * 24
            api_data.clear()

            url = (
                "https://www.oliveyoung.co.kr/store/search/getSearchMain.do"
                f"?query={keyword}"
                f"&startCount={start_count}"
            )

            goto_start = time.time()
            browser_page.goto(url)
            # print(f"olive_[{i+1}페이지] goto: {time.time()-goto_start:.3f}초")

            wait_start = time.time()

            browser_page.wait_for_timeout(500)

            # 추가 -> 23s
            for _ in range(20):
                if api_data:
                    break
                time.sleep(0.1)

            # print(f"olive_[{i+1}페이지] wait: {time.time()-wait_start:.3f}초")

            # print("olive_API 개수:", len(api_data))
            if api_data:

                for data in api_data[0]["Data"]:
                
                    if data["CollName"] == "OLIVE_GOODS":
                    
                        for item in data["Result"]:

                            for key, value in item.items():
                                if "IMG" in key:
                                    print(key, ":", value)

                                break
                        
                            products.append({
                                "site": "올리브영",
                                "brand": item["ONL_BRND_NM"],
                                "name": item["GOODS_NM"],
                                "price": item["SALE_PRC"],
                                "image": (
                                    "https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/"
                                    + item["IMG_PATH_NM"]
                                ),
                                "link": (
                                    "https://www.oliveyoung.co.kr/store/goods/getGoodsDetail.do?"
                                    "goodsNo="
                                    + item["GOODS_NO"]
                                )
                            })


                print("olive_상품 개수:", len(products))
                # print(products[:2])
            print(f"olive_[{i+1}페이지] 전체: {time.time()-page_start:.3f}초")
        
        browser.close()
        print(f"올리브영 전체 시간: {time.time()-total_start:.3f}초")

        return products
    
if __name__ == "__main__":
    result = search_olive("선크림")
    print(result[:3])