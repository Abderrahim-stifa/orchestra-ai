# ORCHESTRA AI MVP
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
