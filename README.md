# ORCHESTRA AI MVP

**Copyright © 2026 Abderrahim Stifa (@Abderrahim-stifa). All rights reserved.**  
تفاصيل الملكية وحقوق الاستخدام: [COPYRIGHT.md](COPYRIGHT.md) · [LICENSE](LICENSE).

هذا المشروع وواجهته وكوده من حقوق صاحب المشروع المذكور أعلاه. لا يُمنح أي ترخيص لإعادة الاستخدام أو التوزيع أو التعديل إلا بموافقة كتابية من صاحب الحقوق.
منصة عربية لتنسيق موارد الذكاء الاصطناعي وفق مبدأ المجاني أولاً.

## التشغيل
Backend:
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Frontend:
```bash
cd frontend
npm install
npm run dev
```
ثم افتح http://localhost:3000، وواجهة API على http://localhost:8000/docs.

## ملاحظات
- لا تُعتبر الحصة متاحة إلا إذا وردت من مصدر رسمي أو أدخلها المستخدم.
- لا ينشئ النظام حسابات آلية ولا يتجاوز قيود المزوّدين.
- يلزم تفعيل موافقة المستخدم قبل إرسال أي بيانات إلى مزوّد خارجي.
- هذا MVP تجريبي: قبل الإنتاج يجب تشفير الأسرار، استخدام PostgreSQL، إضافة مصادقة، وإدارة مهام خلفية ومراقبة.


## لقطات الواجهة الحقيقية

تُلتقط صور فعلية من التطبيق عند كل تحديث للكود على الفرع `main` بواسطة GitHub Actions (نسخة سطح المكتب والهاتف)، ثم تُحدّث الملفات داخل مجلد `screenshots/`.

![واجهة سطح المكتب](screenshots/dashboard-desktop.png)

![واجهة الهاتف](screenshots/dashboard-mobile.png)

الصور ناتجة عن تشغيل التطبيق واختبار الواجهة في Chromium، وليست تصاميم تخيلية.
