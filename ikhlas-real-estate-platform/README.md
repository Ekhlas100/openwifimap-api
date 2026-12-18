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

## محل دیتابیس

داده‌ها در فایل `amlak.db` کنار برنامه ذخیره می‌شوند. برای استفاده در سرور، می‌توانید مسیر دیگری تعیین کنید:

```bash
IKHLAS_DB_PATH=/var/lib/ikhlas/amlak.db streamlit run app.py
```
