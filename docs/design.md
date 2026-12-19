# مستند طراحی و معماری سامانه (Design Document)

## ۱. معماری کلی (Modular Monolith)
سامانه به‌صورت یک **مونولیت ماژولار (Modular Monolith)** با الگوی MVT در `Django 6.1` و پایگاه داده رابطه‌ای `PostgreSQL 16` طراحی شده است. ماژول‌های منطقی (`accounts`, `food`, `travel`, `shop`, `taxi`, `common`) درون یک فرایند قابل اجرای واحد قرار دارند و این ساختار به هیچ وجه به معنی میکروسرویس نیست (بند ۱۳.۴).

## ۲. تصمیم‌های کلیدی طراحی و گزینه‌های جایگزین (بند ۱۲.۳)
| موضوع طراحی | تصمیم انتخاب‌شده | گزینه جایگزین | دلیل انتخاب |
| :--- | :--- | :--- | :--- |
| **پرداخت و سوابق مشترک (`PAY-01`, `HIS-01`)** | جدول مشترک `PaymentAttempt` با `tracking_key` و `idempotency_key` متصل (`1 -> 0..1`) به عملیات تأییدشده + سرویس تجمیع `HistoryAggregator` | ذخیره همه ۶ خدمت در یک جدول بسیار بزرگ چندریختی با ستون‌های Null فراوان | حفظ پاکی مدل‌های هر دامنه، جلوگیری از ابهام در کلیدهای خارجی و تفکیک روشن وضعیت پرداخت از وضعیت خدمت |
| **جلوگیری از فروش بیش از ظرفیت و تداخل (`DAT-01`)** | تراکنش اتمی `transaction.atomic()` در `PostgreSQL 16` به‌همراه قفل سطح ردیف `select_for_update()` روی رکورد ثابت منبع (`Product`, `HotelRoom`, `TravelService`, `Driver`) | استفاده از `SQLite` با قفل کل پایگاه داده (`BEGIN IMMEDIATE`) یا کنترل خوش‌بینانه بدون قفل | قفل سطح ردیف واقعی، جلوگیری از تداخل رزرو اتاق و تخصیص هم‌زمان راننده بدون مسدود کردن سایر خدمات |
| **مرز منطق مشترک قطار و پرواز (`TRAIN/FLIGHT`)** | مدل و منطق مشترک `TravelService(service_type='train'|'flight')` و `TravelTicket` همراه با اعتبارسنجی یکسان زمان و ظرفیت | ایجاد دو اپلیکیشن و مدل کاملاً تکراری برای قطار و هواپیما | حذف تکرار کد در جست‌وجو و صدور بلیط ضمن تفکیک کامل نوع سرویس در داده، جست‌وجو، بلیط و سوابق |
| **واحد پول، دقت و زمان (`QUAL-01`)** | عدد صحیح تومان (`BigIntegerField`) بدون `float`، منطقه زمانی `Asia/Tehran` و تاریخ یکسان `YYYY-MM-DD` | استفاده از `float` یا تقویم‌های متفاوت در ماژول‌ها | جلوگیری از خطای ممیز شناور در محاسبات مالی و یکنواختی اعتبارسنجی تاریخ |

## ۳. نگاشت کلاس‌های مدل به ماژول‌های پیاده‌سازی (بند ۱۳.۲)
- `UserAccount` -> `app/accounts/models.py` و `views.py`
- `PaymentAttempt`, `HistoryAggregator` -> `app/common/models.py`, `services/payment.py`, `services/history.py`
- `FoodOrder (+MenuItem)` -> `app/food/models.py` و `services.py`
- `ShopOrder (+Product)` -> `app/shop/models.py` و `services.py`
- `HotelBooking (+Room)`, `TravelTicket (+Service)` -> `app/travel/models.py` و `services.py`
- `TaxiRequest`, `Driver`, `ZoneTariff` -> `app/taxi/models.py` و `services.py`

## ۴. قواعد تکمیلی مدل داده (بند ۱۳.۳)
- **منع هم‌پوشانی بازه رزرو هتل:** دو رزرو تأییدشده برای یک `room_id` نباید هم‌پوشان باشند: `NOT (existing.check_in < new.check_out AND new.check_in < existing.check_out)`؛ کنترل در تراکنش با قفل `travel_room`.
- **تداوم قیمت تاریخی:** نام و قیمت اقلام غذا و کالا در لحظه تأیید در `OrderItem` کپی می‌شوند تا ویرایش منو/کالا بر سوابق اثر نگذارد.
- **مقادیر معتبر:** تعداد و قیمت‌ها مثبت (`> 0`)، موجودی و صندلی غیرمنفی (`>= 0`)، راننده حداکثر یک سفر فعال دارد.

## ۵. فهرست وایرفریم‌ها و نمودارهای فاز ۱ (`docs/diagrams/`)
- وایرفریم‌ها: `wf_01_home_nav`, `wf_02_services_flow`, `wf_03_payment_history`, `wf_04_admin_panel` (PNG + SVG)
- نمودارهای ساختاری اولیه: `diag_01_usecase`, `diag_02_class`, `diag_03_erd`, `diag_04_architecture` (PNG + SVG)
