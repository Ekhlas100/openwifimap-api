# سامانه رهنمای معاملات اخلاص

سامانهٔ RTL برای مدیریت املاک، مشتریان، معاملات و پرداخت‌ها در دفتر معاملات اخلاص کابل.

## اجرا روی کامپیوتر

```bash
cd ikhlas-real-estate-platform
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

آدرس معمول: `http://localhost:8501`

در نخستین اجرا، صفحهٔ ساخت حساب مدیر ظاهر می‌شود. نام کاربری دلخواه و رمز عبوری با حداقل ۱۲ نویسه انتخاب کنید. رمز در پایگاه داده به شکل هش‌شده ذخیره می‌شود.

## اجرای API مستقل

در ریشهٔ همین پوشه، وابستگی‌ها را نصب و API را اجرا کنید:

```bash
pip install -r requirements.txt
uvicorn src.main:app --reload
```

مستندات API در `http://127.0.0.1:8000/docs` در دسترس است. مسیرها:

- `GET /api/ip` مکان تقریبی IP اتصال را بررسی می‌کند؛ برای اجرای پشت پراکسی، `--forwarded-allow-ips` را فقط به IP پراکسی مورداعتماد محدود کنید. IP برای مکان‌یابی به سرویس بیرونی `ipwho.is` فرستاده می‌شود. در اجرای محلی با `curl`، IP برابر loopback است و پاسخ `not_found` طبیعی است.
- `GET /api/search?city=Kabul&property_type=فروش` فهرست نمونهٔ املاک را بر اساس شهر و نوع فیلتر می‌کند. این داده‌ها آزمایشی‌اند و هنوز از دیتابیس آگهی‌های اپ خوانده نمی‌شوند.

عنوان، نسخه، میزبان، پورت و مبدأهای CORS قابل تنظیم از طریق متغیرهای محیطی‌اند. برای نمونه، `CORS_ORIGINS` باید یک آرایهٔ JSON باشد؛ در CORS از wildcard همراه با credentials استفاده نمی‌شود. برای اجرای برنامه با مقادیر `API_HOST` و `API_PORT` از `python -m src.main` استفاده کنید.

## محل دیتابیس

داده‌ها در فایل `amlak.db` کنار برنامه ذخیره می‌شوند. برای استفاده در سرور، می‌توانید مسیر دیگری تعیین کنید:

```bash
IKHLAS_DB_PATH=/var/lib/ikhlas/amlak.db streamlit run app.py
```
