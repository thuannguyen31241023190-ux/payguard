from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI(title="PayGuard")


@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <!doctype html>
    <html lang="vi">
      <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>PayGuard</title>
      </head>
      <body>
        <main>
          <h1>PayGuard</h1>
          <p>Công cụ kiểm tra logic xử lý thông báo thanh toán IPN.</p>
          <p>Bản đầu tiên đang được triển khai.</p>
          <p>Shop và giao dịch trong sản phẩm là mô phỏng do nhóm tạo.</p>
        </main>
      </body>
    </html>
    """


@app.get("/health")
def health():
    return {"status": "ok"}